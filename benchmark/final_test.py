"""The one-time final test on the hidden questions.

Usage: python -m benchmark.final_test         show the plan, spend nothing, score nothing
       python -m benchmark.final_test --go    label every hidden prompt, then score once

The rule (docs/adr/001): compared with always using GPT-5, average quality at most
3 points lower, and no task more than 5 points lower.
"""
import argparse
import hashlib
import json
import random
from pathlib import Path

from gateway.labeller import label
from gateway.llm_labeller import MODEL
from gateway.openrouter import Budget

from .compare_labellers import collect
from .scoreboard import load, summarize
from .strategies import CHEAP, ROUTES, STRONG

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "final"
LOCK = ROOT / "config" / "locked.json"
CAP = 0.25
LOCKED_FILES = ["gateway/llm_labeller.py", "gateway/labeller.py", "config/routes.json", "config/live_models.json",
                "benchmark/scoreboard.py", "benchmark/final_test.py", "data/hidden.jsonl", "data/prompts/hidden.jsonl"]
MAX_AVERAGE_DROP = 0.03
MAX_TASK_DROP = 0.05


def fingerprints():
    return {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in LOCKED_FILES}


def check_lock():
    changed = [f for f, value in json.loads(LOCK.read_text())["sha256"].items() if fingerprints().get(f) != value]
    if changed:
        raise SystemExit(f"Changed since the setup was locked: {', '.join(changed)}. The final test will not run.")


def verdict(router, strong):
    """List every way the router broke the rule. Empty means it passed."""
    drops = {"average": (strong["quality"] - router["quality"], MAX_AVERAGE_DROP)}
    for task, s in strong["tasks"].items():
        drops[task] = (s["quality"] - router["tasks"][task]["quality"], MAX_TASK_DROP)
    return [f"{name} is {100 * drop:.1f} points lower (limit {100 * limit:.0f})"
            for name, (drop, limit) in drops.items() if drop > limit + 1e-9]


def likely_range(table, picks, times=1000):
    """Redraw the questions many times to see how much luck could move the quality difference."""
    by_task = {}
    for q, results in table.items():
        by_task.setdefault(results[STRONG]["task"], []).append(results[picks[q]]["score"] - results[STRONG]["score"])
    rng = random.Random("final-v1")
    draws = sorted(sum(sum(rng.choices(d, k=len(d))) / len(d) for d in by_task.values()) / len(by_task) for _ in range(times))
    return [draws[int(0.025 * times)], draws[int(0.975 * times) - 1]]


def evaluate(prompts, llm_labels, table, labelling_cost):
    """labelling_cost: dollars spent labelling all the prompts. It is added to the router's own cost."""
    task = {p["question"]: p["task"] for p in prompts}
    picks = {
        "Our gateway": {q: ROUTES[llm_labels[q]][0] for q in task},
        "Always GPT-5": {q: STRONG for q in task},
        "Always Qwen3": {q: CHEAP for q in task},
        "Keyword labels": {p["question"]: ROUTES[label(p["prompt"])[0]][0] for p in prompts},
        "Perfect labels": {q: ROUTES[t][0] for q, t in task.items()},
    }
    if set(task) != set(table):
        raise SystemExit("The prompts and the recorded results do not cover the same questions.")
    players = {name: summarize([table[q][m] for q, m in chosen.items()]) for name, chosen in picks.items()}
    players["Our gateway"]["cost_per_1000"] += 1000 * labelling_cost / len(task)
    broken = verdict(players["Our gateway"], players["Always GPT-5"])
    return {
        "questions": len(task), "passed": not broken, "broken_rules": broken,
        "quality_difference_95_range": likely_range(table, picks["Our gateway"]),
        "right_labels": {t: sum(llm_labels[q] == t for q in task if task[q] == t) / sum(v == t for v in task.values())
                         for t in sorted(set(task.values()))},
        "labelling_cost": labelling_cost, "players": players,
    }


def show(result):
    print(f"\nFINAL TEST, {result['questions']} hidden questions\n")
    tasks = ["code", "knowledge", "factual"]
    print(f"{'':<16}{'Quality':>9}{'$/1000':>9}" + "".join(f"{t:>11}" for t in tasks))
    for name, s in result["players"].items():
        print(f"{name:<16}{s['quality']:>9.1%}{s['cost_per_1000']:>9.2f}"
              + "".join(f"{s['tasks'][t]['quality']:>11.1%}" for t in tasks))
    print("Right labels:   " + " " * 18 + "".join(f"{result['right_labels'][t]:>11.1%}" for t in tasks))
    low, high = result["quality_difference_95_range"]
    print(f"\nQuality against always GPT-5: likely between {100 * low:+.1f} and {100 * high:+.1f} points")
    print("RESULT: PASSED" if result["passed"] else "RESULT: DID NOT PASS: " + "; ".join(result["broken_rules"]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", action="store_true", help="label the hidden prompts and score once")
    args = parser.parse_args()
    saved = OUT / "result.json"
    if saved.exists():
        print("Already run. This is the saved result; it is never scored again.")
        return show(json.loads(saved.read_text()))
    check_lock()
    prompts = [json.loads(l) for l in (ROOT / "data/prompts/hidden.jsonl").read_text().splitlines()]
    if not args.go:
        print(f"Setup matches the lock. Would label {len(prompts)} hidden prompts, capped at ${CAP:.2f}, then score once.")
        print("Nothing was sent or scored. Add --go to run.")
        return
    spec = json.loads((ROOT / "config/live_models.json").read_text())["models"][MODEL]
    budget = Budget(OUT / "spending.jsonl", CAP)
    done = collect(prompts, OUT / "labels.jsonl", spec, budget)
    failed = sum(r["status"] == "failed" for r in done.values())
    if failed:
        raise SystemExit(f"{failed} calls failed, so nothing has been scored. Run the same command to retry them.")
    result = evaluate(prompts, {q: r["llm"] for q, r in done.items()}, load("hidden", final_test=True), budget.spent)
    saved.write_text(json.dumps(result, indent=2) + "\n")
    show(result)


if __name__ == "__main__":
    main()
