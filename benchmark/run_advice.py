"""Ask every model every advice question.

Usage: python -m benchmark.run_advice          show the plan, spend nothing
       python -m benchmark.run_advice --go     make the calls (never over the cap)
"""
import argparse
import hashlib
import json
from pathlib import Path

from gateway.openrouter import BadKey, Budget, BudgetExceeded, call_model, read_key, worst_cost

ROOT = Path(__file__).resolve().parents[1]
PROMPTS = ROOT / "config" / "advice_prompts.json"
OUT = ROOT / "results" / "advice"
CAP = 2.00  # US dollars, for all runs together


def load_answers(out=OUT):
    """Latest result for each question and model."""
    path = out / "answers.jsonl"
    rows = [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []
    return {(r["question"], r["model"]): r for r in rows}


def freeze(out, prompts_file):
    """Questions and weights may not change once answers exist."""
    now = hashlib.sha256(prompts_file.read_bytes()).hexdigest()
    lock = out / "frozen.json"
    if lock.exists():
        if json.loads(lock.read_text())["prompts_sha256"] != now:
            raise SystemExit("advice_prompts.json changed after answers were collected. Undo the change, or move results/advice away to start again.")
    else:
        out.mkdir(parents=True, exist_ok=True)
        lock.write_text(json.dumps({"prompts_sha256": now}) + "\n")


def run(prompts, live, budget, key, out=OUT, send=None):
    done = {k for k, r in load_answers(out).items() if r["status"] in ("answered", "cut_off")}
    extra = {"send": send} if send else {}
    for p in prompts:
        for model, spec in live["models"].items():
            if (p["id"], model) in done:
                continue
            print(f"{p['id']}  {model:<22} waiting...", end="\r", flush=True)
            result = call_model(spec, p["prompt"], live["max_output_tokens"], budget, key, **extra)
            out.mkdir(parents=True, exist_ok=True)
            with (out / "answers.jsonl").open("a") as f:
                f.write(json.dumps({"question": p["id"], "model": model} | result) + "\n")
            print(f"{p['id']}  {model:<22} {result['status']:<9} {result['seconds']:>6.1f}s   used so far ${budget.spent:.4f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", action="store_true", help="make the paid calls")
    args = parser.parse_args()
    prompts = json.loads(PROMPTS.read_text())["prompts"]
    live = json.loads((ROOT / "config" / "live_models.json").read_text())
    budget = Budget(OUT / "spending.jsonl", CAP)
    done = sum(r["status"] in ("answered", "cut_off") for r in load_answers().values())
    worst = sum(worst_cost(s, p["prompt"], live["max_output_tokens"]) for p in prompts for s in live["models"].values())
    print(f"{len(prompts)} questions x {len(live['models'])} models = {len(prompts) * len(live['models'])} answers, {done} already done")
    print(f"Most a full run could cost: ${worst:.2f}.  Used: ${budget.spent:.4f}.  Hard cap: ${CAP:.2f}")
    if not args.go:
        print("Nothing was sent. Add --go to make the calls.")
        return
    try:
        key = read_key()
        freeze(OUT, PROMPTS)
        run(prompts, live, budget, key)
    except (BadKey, BudgetExceeded) as stop:
        raise SystemExit(str(stop))


if __name__ == "__main__":
    main()
