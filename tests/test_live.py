import io, json, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
from benchmark import grade_advice as grade, run_advice as run
from gateway.openrouter import BadKey, Budget, BudgetExceeded, call_model, worst_cost

SPEC = {"api_name": "x/y", "length_setting": "max_tokens", "max_price_in": 1.0, "max_price_out": 10.0}
def reply(text="hello", cost=0.001, finish="stop"):
    return {"choices": [{"message": {"content": text}, "finish_reason": finish}],
            "usage": {"cost": cost, "prompt_tokens": 5, "completion_tokens": 7}}

class LiveTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(); self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name); self.sent = []
    def budget(self, cap=1.0): return Budget(self.dir / "spending.jsonl", cap)
    def call(self, budget, answer):
        def send(body, key):
            self.sent.append(body)
            if isinstance(answer, Exception): raise answer
            return answer
        return call_model(SPEC, "hi", 1000, budget, "fake", send)
    def test_answer_records_real_cost(self):
        b = self.budget(); r = self.call(b, reply())
        self.assertEqual((r["status"], r["cost"], b.spent), ("answered", 0.001, 0.001))
    def test_cap_stops_before_sending(self):
        with self.assertRaises(BudgetExceeded): self.call(self.budget(cap=0.005), reply())
        self.assertEqual(self.sent, [])
    def test_cap_survives_restart(self):
        self.call(self.budget(), reply(cost=0.4))
        self.assertAlmostEqual(self.budget().spent, 0.4)
    def test_timeout_keeps_worst_case(self):
        b = self.budget(); r = self.call(b, TimeoutError())
        self.assertEqual(r["status"], "failed")
        self.assertAlmostEqual(b.spent, worst_cost(SPEC, "hi", 1000))
        self.assertAlmostEqual(self.budget().spent, b.spent)
    def test_missing_cost_is_not_free(self):
        b = self.budget(); self.call(b, reply(cost=None)); self.assertGreater(b.spent, 0)
    def test_error_inside_ok_reply(self):
        self.assertEqual(self.call(self.budget(), {"error": {"code": 502}})["status"], "failed")
    def test_cut_off_and_empty(self):
        self.assertEqual(self.call(self.budget(), reply("", finish="length"))["status"], "cut_off")
        self.assertEqual(self.call(self.budget(), reply(""))["status"], "failed")
    def test_bad_key_stops_the_run(self):
        with self.assertRaises(BadKey): self.call(self.budget(), BadKey("no"))
    def test_providers_may_not_keep_data(self):
        self.call(self.budget(), reply()); self.assertEqual(self.sent[0]["provider"]["data_collection"], "deny")
    def test_rerun_only_fills_gaps(self):
        live = {"max_output_tokens": 1000, "models": {"a": SPEC, "b": SPEC}}
        prompts = [{"id": "q1", "prompt": "hi"}]
        replies = [reply(), {"error": {"code": 502}}, reply("later")]
        with redirect_stdout(io.StringIO()):
            for _ in range(2): run.run(prompts, live, self.budget(), "fake", self.dir, lambda b, k: replies.pop(0))
        self.assertEqual(replies, [])
        self.assertEqual({r["status"] for r in run.load_answers(self.dir).values()}, {"answered"})
    def test_questions_freeze(self):
        f = self.dir / "p.json"; f.write_text("1"); run.freeze(self.dir, f); run.freeze(self.dir, f)
        f.write_text("2")
        with self.assertRaises(SystemExit): run.freeze(self.dir, f)

class BlindTests(unittest.TestCase):
    def test_order_is_stable_and_varies(self):
        orders = [tuple(grade.blind_order(f"q{i}", "abc").values()) for i in range(20)]
        self.assertEqual(orders[0], tuple(grade.blind_order("q0", "cab").values()))
        self.assertGreater(len(set(orders)), 1)
    def test_only_complete_questions(self):
        a = {("q1", "a"): {"status": "answered"}, ("q1", "b"): {"status": "cut_off"},
             ("q2", "a"): {"status": "answered"}, ("q2", "b"): {"status": "answered"}}
        self.assertEqual([p["id"] for p in grade.pick_questions([{"id": "q1"}, {"id": "q2"}], a)[0]], ["q2"])
    def test_graded_question_stays_when_gaps_fill(self):
        ids = [f"q{i}" for i in range(8)]
        a = {(q, m): {"status": "answered"} for q in ids for m in "ab"}
        for q in ids:
            self.assertIn(q, [p["id"] for p in grade.pick_questions([{"id": i} for i in ids], a, {q})[0]])
    def test_items_match_weights(self):
        for p in json.loads(run.PROMPTS.read_text())["prompts"]:
            self.assertEqual(set(grade.items_for(p)), set(p["weights"]))

class ThinkingTests(unittest.TestCase):
    def test_thinking_level_is_sent_only_when_set(self):
        from gateway.openrouter import Budget, call_model
        import tempfile
        from pathlib import Path
        sent = []
        spec = {"api_name": "x/y", "length_setting": "max_tokens", "max_price_in": 1, "max_price_out": 1}
        with tempfile.TemporaryDirectory() as folder:
            for s in (spec, spec | {"reasoning_effort": "low"}):
                call_model(s, "hi", 10, Budget(Path(folder) / "s", 1), "k", send=lambda body, key: sent.append(body) or {})
        self.assertNotIn("reasoning", sent[0])
        self.assertEqual(sent[1]["reasoning"], {"effort": "low"})


if __name__ == "__main__":
    unittest.main()
