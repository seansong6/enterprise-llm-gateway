import tempfile, unittest
from pathlib import Path
from benchmark.compare_labellers import sample
from gateway.ask import ask_live, room_to_answer
from gateway.openrouter import Budget

def reply(text, cost=0.001, finish="stop"):
    return {"choices": [{"message": {"content": text}, "finish_reason": finish}], "usage": {"cost": cost}}

class AskLiveTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(); self.addCleanup(folder.cleanup)
        self.budget = Budget(Path(folder.name) / "s.jsonl", 1.0); self.sent = []
    def ask(self, prompt, replies, **options):
        def send(body, key):
            self.sent.append(body); return replies.pop(0)
        return ask_live(prompt, self.budget, "fake", send=send, **options)
    def models(self): return [b["model"] for b in self.sent]
    def test_label_then_answer(self):
        d, r = self.ask("Find the smallest k", [reply("code"), reply("the answer")])
        self.assertEqual((d["label"], d["chosen"], r["text"]), ("code", "gpt-5", "the answer"))
        self.assertEqual(self.models(), ["qwen/qwen3-235b-a22b-2507", "openai/gpt-5"])
        self.assertEqual(self.sent[1]["messages"][0]["content"], "Find the smallest k")
    def test_private_prompt_is_never_sent(self):
        for prompt, options in (("Should I email jo@example.com?", {}), ("What is our plan?", {"data_class": "restricted"})):
            d, r = self.ask(prompt, [], **options)
            self.assertEqual((d["chosen"], r, self.sent), (None, None, []))
    def test_strange_label_becomes_unsure(self):
        d, _ = self.ask("hello", [reply("banana split"), reply("hi")])
        self.assertEqual((d["label"], d["chosen"]), ("unsure", "gpt-5"))
    def test_failed_model_falls_back_to_next(self):
        d, _ = self.ask("x", [reply("code"), {"error": {"code": 502}}, reply("ok")])
        self.assertEqual(d["chosen"], "deepseek-r1-0528")
    def test_all_fail(self):
        d, _ = self.ask("x", [reply("code")] + [{"error": {"code": 502}}] * 3)
        self.assertIsNone(d["chosen"])
    def test_cost_limit_shrinks_or_skips(self):
        d, _ = self.ask("What should I do?", [reply("advice"), reply("ok")], max_cost=0.005)
        self.assertEqual(d["chosen"], "deepseek-r1-0528")
        self.assertLess(self.sent[1]["max_tokens"], 8000)
    def test_room_to_answer(self):
        self.assertEqual(room_to_answer({"max_price_in": 0, "max_price_out": 10}, "", 0.02, 8000), 2000)
    def test_sample_is_repeatable(self):
        p = [{"question": f"q{i}", "task": "code"} for i in range(50)]
        self.assertEqual(sample(p, 5), sample(p[::-1], 5))

if __name__ == "__main__":
    unittest.main()
