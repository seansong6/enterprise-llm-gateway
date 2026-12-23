"""Send one prompt to one model through OpenRouter, within a spending cap."""
import json
import os
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "https://openrouter.ai/api/v1/chat/completions"


class BudgetExceeded(Exception):
    pass


class BadKey(Exception):
    pass


def read_key():
    key = os.environ.get("OPENROUTER_API_KEY", "")
    env = ROOT / ".env"
    if not key and env.exists():
        for line in env.read_text().splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "OPENROUTER_API_KEY":
                key = value.strip().strip("\"'")
    if not key:
        raise BadKey("No key found. Copy .env.example to .env and put your OpenRouter key in it.")
    return key


def worst_cost(spec, prompt, max_output):
    """The most one call could cost. A token is at least one byte, so bytes is a safe upper limit."""
    tokens_in = len(prompt.encode()) + 100
    return (tokens_in * spec["max_price_in"] + max_output * spec["max_price_out"]) / 1e6


class Budget:
    """Sets aside the worst case BEFORE each call, then records the real cost.

    Saved to a file, so the cap also holds after a crash or a second run.
    If the real cost is never learned, the worst case stays counted.
    """
    def __init__(self, path, cap):
        self.path, self.cap = Path(path), cap
        self.calls = []
        self.lock = threading.Lock()
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                entry = json.loads(line)
                if "reserved" in entry:
                    self.calls.append(entry["reserved"])
                else:
                    self.calls[entry["call"]] = entry["actual"]

    @property
    def spent(self):
        return sum(self.calls)

    def _save(self, entry):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as f:
            f.write(json.dumps(entry) + "\n")

    def reserve(self, amount):
        with self.lock:
            if self.spent + amount > self.cap:
                raise BudgetExceeded(f"Stopped: ${self.spent:.4f} used, and the next call could pass the ${self.cap:.2f} cap.")
            self._save({"reserved": amount})
            self.calls.append(amount)
            return len(self.calls) - 1

    def settle(self, call, actual):
        with self.lock:
            self._save({"call": call, "actual": actual})
            self.calls[call] = actual


def post(body, key, timeout=120):
    request = urllib.request.Request(URL, json.dumps(body).encode(), {
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code in (401, 402, 403):
            raise BadKey(f"OpenRouter refused the key or credits (HTTP {error.code}).") from None
        return {"error": {"code": error.code}, "not_run": True}


def call_model(spec, prompt, max_output, budget, key, send=post):
    """Returns status, text, tokens, cost and time. Never raises for an ordinary failed call."""
    body = {
        "model": spec["api_name"],
        "messages": [{"role": "user", "content": prompt}],
        spec["length_setting"]: max_output,
        "provider": {"data_collection": "deny",
                     "max_price": {"prompt": spec["max_price_in"], "completion": spec["max_price_out"]}},
    }
    if "reasoning_effort" in spec:
        body["reasoning"] = {"effort": spec["reasoning_effort"]}
    call = budget.reserve(worst_cost(spec, prompt, max_output))
    start = time.monotonic()
    try:
        reply = send(body, key)
    except BadKey:
        budget.settle(call, 0.0)
        raise
    except (OSError, ValueError) as error:  # timeout or broken reply: it may still have been charged
        return {"status": "failed", "error": type(error).__name__, "seconds": round(time.monotonic() - start, 2)}
    result = {"seconds": round(time.monotonic() - start, 2)}
    if reply.get("not_run"):
        budget.settle(call, 0.0)
    usage = reply.get("usage") or {}
    cost = usage.get("cost")
    if isinstance(cost, (int, float)) and not isinstance(cost, bool) and cost >= 0:
        budget.settle(call, cost)
        result["cost"] = cost
    choice = (reply.get("choices") or [{}])[0]
    error = reply.get("error") or choice.get("error")
    text = (choice.get("message") or {}).get("content") or ""
    result |= {"tokens_in": usage.get("prompt_tokens"), "tokens_out": usage.get("completion_tokens"),
               "provider": reply.get("provider"), "text": text}
    if error or choice.get("finish_reason") == "error":
        return result | {"status": "failed", "error": str((error or {}).get("code", "unknown"))}
    if choice.get("finish_reason") == "length":
        return result | {"status": "cut_off"}
    return result | {"status": "answered" if text.strip() else "failed"}
