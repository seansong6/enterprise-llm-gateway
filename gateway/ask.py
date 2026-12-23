"""Send a prompt to the best allowed model, or just see where it would go.

Usage: python -m gateway.ask "your prompt"          dry run: nothing is sent
       python -m gateway.ask --live "your prompt"   get a real answer (paid, capped)
       python -m gateway.ask                        keeps asking until you press Enter on an empty line

Prompts and answers are never saved.
"""
import argparse
import json
from pathlib import Path

from .labeller import label, private_signs
from .llm_labeller import MODEL as LABEL_MODEL, llm_label
from .openrouter import BadKey, Budget, BudgetExceeded, call_model, read_key
from .router import compile_settings

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"
LIVE_CAP = 1.00   # US dollars, for all live prompts together
MIN_OUTPUT = 1000  # skip a model if the limit leaves less room than this to answer


def read(name):
    return json.loads((CONFIG / name).read_text())


def estimate_cost(model, task, tokens_in):
    """Typical cost from practice results, or None where we have no data."""
    profile = model["tasks"].get(task)
    if profile is None:
        return None
    return (tokens_in * model["usd_per_million_in"] + profile["average_tokens_out"] * model["usd_per_million_out"]) / 1e6


def decide(prompt, data_class=None, max_cost=None, policy_file="dry_run_policy.json", smart_label=None,
           rules=None, known_label=None):
    """rules: {"enabled": [models], "routes": {label: [models]}} from the app. They can only narrow who is allowed."""
    if not prompt.strip():
        raise ValueError("Empty prompt")
    policy, routes = read(policy_file), read("routes.json")
    models = read("model_profiles.json")["models"]
    if rules:
        policy["project"]["allowed_models"] = [m for m in policy["project"]["allowed_models"] if m in rules["enabled"]]
        for name, order in rules["routes"].items():
            if order != routes["routes"][name]:
                routes["routes"][name] = order
                routes["why"][name] = "you changed this order on the Rules page"
    if known_label is not None and known_label not in routes["routes"]:
        raise ValueError("Unknown label")
    # Step 1, on this machine: how private is it, and who may see it?
    signs = private_signs(prompt)
    tokens_in = max(1, len(prompt) // 4)  # rough guess; live mode will use reported usage

    request = {"task": "unsure", "input_tokens": tokens_in, "max_output_tokens": 1}
    if max_cost is not None:
        request["max_cost"] = max_cost
    if data_class:
        request["data_class"] = data_class
    settings = compile_settings(policy["organization"], policy["project"], request)
    if signs:  # can only tighten: restricted is the highest class
        settings = compile_settings(policy["organization"], policy["project"], request | {"data_class": "restricted"})

    # Step 2: what kind of prompt is it? The labelling model must be allowed to see it too.
    if known_label is not None:
        task, clue = known_label, "already labelled"
    elif smart_label and LABEL_MODEL in settings.allowed_models:
        task, clue = smart_label(prompt), "the LLM labeller"
    else:
        task, clue = label(prompt)

    # Step 3: first model on the list that passes the rules.
    chosen, steps = None, []
    for name in routes["routes"][task]:
        cost = estimate_cost(models[name], task, tokens_in)
        if name not in settings.allowed_models:
            off = rules and name not in rules["enabled"]
            result = "blocked: turned off" if off else f"blocked: not allowed for {settings.data_class} data"
        elif cost is not None and cost > settings.max_cost:
            result = f"blocked: typical cost is over the ${settings.max_cost:g} limit"
        elif chosen is None:
            chosen = name
            result = "CHOSEN" if cost is not None else "CHOSEN (cost limit not checked: no data)"
        else:
            result = "allowed, but lower on the list"
        profile = models[name]["tasks"].get(task)
        steps.append({"model": name, "result": result, "typical_cost": cost,
                      "quality": profile["quality"] if profile else None})
    return {"label": task, "clue": clue, "private_signs": signs, "data_class": settings.data_class,
            "chosen": chosen, "max_cost": settings.max_cost, "why": routes["why"][task], "models": steps}


def show(d, live=False):
    clue = f'because of "{d["clue"]}"' if d["clue"] else "no keywords matched"
    print(f"\nLabel:   {d['label']}  ({clue})")
    signs = f"  (raised: found {', '.join(d['private_signs'])})" if d["private_signs"] else ""
    print(f"Data:    {d['data_class']}{signs}")
    print(f"Model:   {d['chosen'] or 'NONE ALLOWED - request would be refused'}")
    if d["chosen"] == d["models"][0]["model"]:
        print(f"Why:     {d['why']}")
    elif d["chosen"]:
        print("Why:     the first choice was blocked or failed, so this is the next one allowed")
    print(f"\n  {'Model':<24}{'Practice score':>15}{'Typical cost':>14}   Result")
    for m in d["models"]:
        quality = f"{m['quality']:.0%}" if m["quality"] is not None else "no data"
        cost = f"${m['typical_cost']:.5f}" if m["typical_cost"] is not None else "unknown"
        print(f"  {m['model']:<24}{quality:>15}{cost:>14}   {m['result']}")
    if not live:
        print("\nDry run: nothing was sent to any model.")


def room_to_answer(spec, prompt, limit, ceiling):
    """How many output tokens fit under the cost limit."""
    tokens_in = len(prompt.encode()) + 100
    left = limit - tokens_in * spec["max_price_in"] / 1e6
    return min(ceiling, int(left * 1e6 / spec["max_price_out"]))


def ask_live(prompt, budget, key, data_class=None, max_cost=None, rules=None, known_label=None, **extra):
    """Label, choose and call. If a call fails, try the next allowed model."""
    live = read("live_models.json")
    spec = live["models"][LABEL_MODEL]
    d = decide(prompt, data_class, max_cost, "live_policy.json",
               lambda p: llm_label(p, spec, budget, key, **extra)[0], rules, known_label)
    result = None
    for step in d["models"]:
        if step["result"].startswith("blocked"):
            continue
        model = live["models"][step["model"]]
        room = room_to_answer(model, prompt, d["max_cost"], live["max_output_tokens"])
        if room < MIN_OUTPUT:
            step["result"] = "skipped: the cost limit leaves too little room to answer"
            continue
        result = call_model(model, prompt, room, budget, key, **extra)
        if result["status"] != "failed":
            step["result"] = "ANSWERED"
            d["chosen"] = step["model"]
            return d, result
        step["result"] = f"call failed ({result.get('error', 'empty answer')})"
    d["chosen"] = None
    return d, result


def show_live(d, result, budget):
    show(d, live=True)
    if d["chosen"]:
        print(f"\n{'-' * 70}\n{result['text']}\n{'-' * 70}")
        if result["status"] == "cut_off":
            print("This answer was cut off at the length limit.")
        cost = f"${result['cost']:.5f}" if "cost" in result else "cost not reported"
        print(f"{result['seconds']}s, {cost}.  Live total ${budget.spent:.4f} of ${budget.cap:.2f}")
    elif all(m["result"].startswith("blocked: not allowed") for m in d["models"]):
        print("\nRefused by the company rules. Nothing was sent to any model.")
    else:
        print("\nNo answer: every allowed model was skipped or failed.")


def main():
    parser = argparse.ArgumentParser(description="Route a prompt to a model.")
    parser.add_argument("prompt", nargs="*")
    parser.add_argument("--data", choices=["public", "internal", "restricted"], help="how sensitive the prompt is")
    parser.add_argument("--max-cost", type=float, help="limit for this prompt, in US dollars")
    parser.add_argument("--live", action="store_true", help="send it and get a real answer (paid)")
    args = parser.parse_args()
    try:
        key = read_key() if args.live else None
        budget = Budget(ROOT / "results" / "ask" / "spending.jsonl", LIVE_CAP) if args.live else None

        def handle(prompt):
            if args.live:
                show_live(*ask_live(prompt, budget, key, args.data, args.max_cost), budget)
            else:
                show(decide(prompt, args.data, args.max_cost))

        run(args.prompt, handle)
    except (BadKey, BudgetExceeded) as stop:
        raise SystemExit(str(stop))


def run(words, handle):
    if words:
        return handle(" ".join(words))
    while True:
        try:
            prompt = input("\nYour prompt (Enter to quit): ")
        except EOFError:
            return
        if not prompt.strip():
            return
        handle(prompt)


if __name__ == "__main__":
    main()
