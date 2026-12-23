import json
import tempfile
import unittest
from pathlib import Path

from benchmark.compare_labellers import WAITS, label_patiently, load_labels
from gateway.openrouter import Budget

SPEC = {"api_name": "x/y", "length_setting": "max_tokens", "max_price_in": 1, "max_price_out": 1}
BUSY = {"error": {"code": 429}, "not_run": True}
GOOD = {"choices": [{"message": {"content": "code"}, "finish_reason": "stop"}], "usage": {"cost": 0.00001}}


class CompareLabellersTests(unittest.TestCase):
    def label(self, replies):
        replies, waits = iter(replies), []
        with tempfile.TemporaryDirectory() as folder:
            budget = Budget(Path(folder) / "s.jsonl", 1)
            name, result = label_patiently("hi", SPEC, budget, "k", sleep=waits.append, send=lambda *_: next(replies))
        return name, result["status"], waits, budget.spent

    def test_busy_provider_is_retried(self):
        self.assertEqual(self.label([BUSY, BUSY, GOOD]), ("code", "answered", [2, 5], 0.00001))

    def test_gives_up_and_says_failed(self):
        self.assertEqual(self.label([BUSY] * 5), ("unsure", "failed", list(WAITS), 0))

    def test_bad_request_is_not_retried(self):
        self.assertEqual(self.label([{"error": {"code": 400}, "not_run": True}])[1:3], ("failed", []))

    def test_only_failures_are_redone(self):
        rows = [{"question": "old", "llm": "code"}, {"question": "old-fail", "llm": "unsure"},
                {"question": "really-unsure", "llm": "unsure", "status": "answered"},
                {"question": "new-fail", "llm": "unsure", "status": "failed"}]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "p.jsonl"
            path.write_text("".join(json.dumps(r) + "\n" for r in rows))
            self.assertEqual(set(load_labels(path)), {"old", "really-unsure"})


if __name__ == "__main__":
    unittest.main()
