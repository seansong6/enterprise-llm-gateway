"""Does the LLM labeller beat keywords on practice prompts?

Usage: python -m benchmark.compare_labellers         keywords only, free
       python -m benchmark.compare_labellers --go    also run the LLM labeller (a few cents, capped)
"""
import argparse
import json
import random
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from gateway.labeller import label
from gateway.llm_labeller import MODEL, llm_label
from gateway.openrouter import BadKey, Budget, BudgetExceeded, read_key

from .scoreboard import load, summarize
from .strategies import ROUTES

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "labels"
CAP = 0.50
PER_TASK = 100
AT_ONCE = 3
WAITS = (2, 5, 15, 30)  # seconds before each retry
TRY_AGAIN = {"429", "500", "502", "503", "504"}  # refused or overloaded, so worth asking again


def sample(prompts, per_task=PER_TASK):
    by_task = defaultdict(list)
    for p in prompts:
        by_task[p["task"]].append(p)
    chosen = []
    for task in sorted(by_task):
        rows = sorted(by_task[task], key=lambda p: p["question"])
        chosen += random.Random("labels-v1" + task).sample(rows, min(per_task, len(rows)))
    return chosen


def label_patiently(prompt, spec, budget, key, sleep=time.sleep, **extra):
    """Label one prompt, waiting longer each time the provider says it is too busy."""
    for wait in (*WAITS, None):
        name, result = llm_label(prompt, spec, budget, key, **extra)
        if wait is None or result["status"] != "failed" or result.get("error") not in TRY_AGAIN:
            return name, result
        sleep(wait)


def load_labels(path):
    """Labels already paid for. In the first run every 'unsure' was a failed call, so rows without a status are redone."""
    rows = [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []
    return {r["question"]: r for r in rows if r.get("status", "failed" if r["llm"] == "unsure" else "answered") != "failed"}


def collect(prompts, path, spec, budget, **extra):
    """Label every prompt, saving as we go. A second run redoes only the failures."""
    done = load_labels(path)
    todo = [p for p in prompts if p["question"] not in done]
    print(f"\n{path.stem}: {len(prompts) - len(todo)} already labelled, {len(todo)} to do", flush=True)

    def save():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(done[p["question"]]) + "\n" for p in prompts if p["question"] in done))

    def one(p):
        name, result = label_patiently(p["prompt"], spec, budget, key, **extra)
        return {"question": p["question"], "true": p["task"], "llm": name, "status": result["status"],
                "error": result.get("error"), "seconds": result["seconds"]}

    try:
        if todo:
            key = read_key()
            with ThreadPoolExecutor(AT_ONCE) as pool:
                for count, row in enumerate(pool.map(one, todo), 1):
                    done[row["question"]] = row
                    if count % 50 == 0 or count == len(todo):
                        print(f"  {count} of {len(todo)}", flush=True)
                        save()
    except (BadKey, BudgetExceeded) as stop:
        save()
        raise SystemExit(str(stop))
    return done


def report(name, prompts, labels, table):
    """Wrong label = wrong name. Wrong model = the mistake actually changed the route."""
    print(f"\n{name}")
    for task in sorted({p["task"] for p in prompts}):
        mine = [labels[p["question"]] for p in prompts if p["task"] == task]
        right = sum(l == task for l in mine) / len(mine)
        moved = sum(ROUTES[l][0] != ROUTES[task][0] for l in mine) / len(mine)
        print(f"  {task:<10} right label {right:>4.0%}   sent to wrong model {moved:>4.0%}   ({len(mine)} prompts)")
    rows = [table[p["question"]][ROUTES[labels[p["question"]]][0]] for p in prompts if p["question"] in table]
    s = summarize(rows)
    print(f"  result: quality {s['quality']:.1%}, ${s['cost_per_1000']:.2f} per 1,000")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", action="store_true", help="make the paid calls")
    args = parser.parse_args()
    prompts = sample([json.loads(l) for l in (ROOT / "data/prompts/practice.jsonl").read_text().splitlines()])
    prompts += [{"question": p["id"], "task": "advice", "prompt": p["prompt"]}
                for p in json.loads((ROOT / "config/advice_prompts.json").read_text())["prompts"]]
    table = load("practice")
    report("Perfect labels", prompts, {p["question"]: p["task"] for p in prompts}, table)
    report("Keywords", prompts, {p["question"]: label(p["prompt"])[0] for p in prompts}, table)
    if not args.go:
        print(f"\nLLM labeller not run. --go would label {len(prompts)} prompts, capped at ${CAP:.2f}.")
        return
    spec = json.loads((ROOT / "config/live_models.json").read_text())["models"][MODEL]
    budget = Budget(OUT / "spending.jsonl", CAP)
    done = collect(prompts, OUT / "practice.jsonl", spec, budget)
    failed = Counter(r["error"] for r in done.values() if r.get("status") == "failed")
    report("LLM labeller", prompts, {q: r["llm"] for q, r in done.items()}, table)
    print(f"  spent ${budget.spent:.4f} in total")
    if failed:
        print(f"  NOT A FAIR RESULT YET: {sum(failed.values())} calls failed {dict(failed)}. Run the same command to retry them.")


if __name__ == "__main__":
    main()
