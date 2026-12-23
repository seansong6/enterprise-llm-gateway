"""Score strategies by replaying recorded results.

Usage: python -m benchmark.scoreboard            practice questions
       python -m benchmark.scoreboard tuning     tuning questions
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from .strategies import PLAYERS

DATA = Path(__file__).resolve().parents[1] / "data"


def load(group="practice", final_test=False):
    """Return {question id: {model: row}}."""
    if group == "hidden" and not final_test:
        raise PermissionError("Hidden questions are only for benchmark.final_test.")
    table = defaultdict(dict)
    for line in (DATA / f"{group}.jsonl").read_text().splitlines():
        row = json.loads(line)
        table[row["question"]][row["model"]] = row
    return dict(table)


def oracle_pick(results):
    """Cheats: sees the scores. Best score first, then lowest cost. Unknown cost ranks last."""
    def cost(model):
        known = results[model]["cost"]
        return float("inf") if known is None else known
    return min(results, key=lambda m: (-results[m]["score"], cost(m)))


def summarize(chosen):
    """Average within each task, then across tasks, so big tasks don't dominate."""
    by_task = defaultdict(list)
    for row in chosen:
        by_task[row["task"]].append(row)
    tasks = {}
    for task, rows in by_task.items():
        costs = [r["cost"] for r in rows if r["cost"] is not None]
        tasks[task] = {
            "quality": sum(r["score"] for r in rows) / len(rows),
            "cost_per_1000": 1000 * sum(costs) / len(costs) if costs else None,
            "failed_calls": len(rows) - len(costs),
        }
    known = [t["cost_per_1000"] for t in tasks.values() if t["cost_per_1000"] is not None]
    return {
        "quality": sum(t["quality"] for t in tasks.values()) / len(tasks),
        "cost_per_1000": sum(known) / len(tasks) if len(known) == len(tasks) else None,
        "failed_calls": sum(t["failed_calls"] for t in tasks.values()),
        "tasks": tasks,
    }


def play(strategy, table):
    chosen = []
    for question_id, results in table.items():
        task = next(iter(results.values()))["task"]
        model = strategy({"id": question_id, "task": task})  # no scores passed in
        chosen.append(results[model])
    return summarize(chosen)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("group", nargs="?", default="practice", choices=["practice", "tuning"])
    group = parser.parse_args().group
    table = load(group)
    board = {}
    for name, strategy in PLAYERS.items():
        try:
            board[name] = play(strategy, table)
        except NotImplementedError:
            board[name] = None
    board["Oracle (cheats)"] = summarize([r[oracle_pick(r)] for r in table.values()])
    tasks = ["code", "knowledge", "factual"]
    print(f"{group.capitalize()} questions: {len(table)}\n")
    print(f"{'Player':<17}{'Quality':>9}{'$/1000':>9}{'Failed':>8}   " + "".join(f"{t:>11}" for t in tasks))
    for name, s in board.items():
        if s is None:
            print(f"{name:<17}   not written yet")
            continue
        print(f"{name:<17}{s['quality']:>9.1%}{s['cost_per_1000']:>9.2f}{s['failed_calls']:>8}   "
              + "".join(f"{s['tasks'][t]['quality']:>11.1%}" for t in tasks))
    print("\nSpeed: not measured (the benchmark has no per-question timing).")
    print("Advice: no data yet (see config/advice_prompts.json).")


if __name__ == "__main__":
    main()
