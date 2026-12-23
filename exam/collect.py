"""Make many paid calls safely: capped, retried, saved as we go, and never repeated."""
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from gateway.openrouter import Budget, BudgetExceeded, call_model, post

AT_ONCE = 4
WAITS = (2, 5, 15, 30)  # seconds before each retry
BUSY = {"429", "500", "502", "503", "504"}
MAX_FAILURES = 3  # after this many real failures, no answer counts as a wrong answer


def load(path):
    """Latest row for each (prompt, model)."""
    rows = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    return {(r["prompt"], r["model"]): r for r in rows}


def finished(row, give_up=True):
    return row["status"] != "failed" or (give_up and row.get("failures", 0) >= MAX_FAILURES)


def call(spec, text, max_output, budget, key, send, sleep=time.sleep):
    for wait in (*WAITS, None):
        result = call_model(spec, text, max_output, budget, key, send=send)
        if wait is None or result["status"] != "failed" or result.get("error") not in BUSY:
            return result
        sleep(wait)


def sender(preset):
    return lambda body, key: post(body, key, timeout=preset.settings["timeout_seconds"])


def budget_for(preset):
    """One ledger and one cap for the whole exam: answers and judging together."""
    return Budget(preset.ledger, preset.settings["spending_cap"])


def collect(jobs, path, budget, key, max_output, send, check=None, give_up=True, sleep=time.sleep):
    """jobs: [(prompt name, model name, spec, text)]. check(result) may add fields or mark a reply as failed.

    give_up: stop retrying a model that keeps failing. Never used for the judge: its failures aren't the model's fault.
    """
    done = load(path)
    todo = [j for j in jobs if (j[0], j[1]) not in done or not finished(done[j[0], j[1]], give_up)]
    print(f"{path.stem}: {len(jobs) - len(todo)} already done, {len(todo)} to do", flush=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    lock, stop, count = threading.Lock(), threading.Event(), [0]

    def one(job):
        name, model, spec, text = job
        if stop.is_set():
            return
        try:
            result = call(spec, text, max_output, budget, key, send, sleep)
        except Exception:
            stop.set()  # out of money or a bad key: don't start the rest
            raise
        if check and result["status"] != "failed":
            result = check(result)
        before = done.get((name, model), {}).get("failures", 0)
        failures = before + (result["status"] == "failed" and result.get("error") not in BUSY)
        with lock:
            with path.open("a") as f:
                f.write(json.dumps({"prompt": name, "model": model, "failures": failures} | result) + "\n")
            count[0] += 1
            if count[0] % 10 == 0 or count[0] == len(todo):
                print(f"  {count[0]} of {len(todo)}   used so far ${budget.spent:.4f}", flush=True)

    with ThreadPoolExecutor(AT_ONCE) as pool:
        for _ in pool.map(one, todo):
            pass
    rows = load(path)
    waiting = [j for j in jobs if (j[0], j[1]) not in rows or not finished(rows[j[0], j[1]], give_up)]
    if waiting:
        raise SystemExit(f"{len(waiting)} calls failed and are not graded yet. Run the same command to retry them.")
