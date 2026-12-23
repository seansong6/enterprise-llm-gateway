import json, unittest
from pathlib import Path
from benchmark import scoreboard as sb
from benchmark.import_data import group_for, make_row

ROOT = Path(__file__).resolve().parents[1]

def row(task, score, cost):
    return {"task": task, "score": score, "cost": cost}

TOY = {
    "code-1": {"a": row("code", 1.0, 0.10), "b": row("code", 0.0, 0.01)},
    "factual-1": {"a": row("factual", 1.0, 0.10), "b": row("factual", 1.0, 0.01)},
    "factual-2": {"a": row("factual", 0.0, 0.10), "b": row("factual", 0.0, 0.01)},
    "factual-3": {"a": row("factual", 0.0, 0.10), "b": row("factual", 1.0, None)},
}

class ScoreboardTests(unittest.TestCase):
    def test_strategy_never_sees_results(self):
        seen = []
        sb.play(lambda q: seen.append(q) or "a", TOY)
        self.assertTrue(all(set(q) == {"id", "task"} for q in seen))
    def test_tasks_count_equally(self):
        # code 1/1, factual 1/3 -> average 2/3, not 2/4
        self.assertAlmostEqual(sb.play(lambda q: "a", TOY)["quality"], 2/3)
    def test_cost_per_thousand(self):
        self.assertAlmostEqual(sb.play(lambda q: "a", TOY)["cost_per_1000"], 100)
    def test_unknown_cost_is_not_zero(self):
        s = sb.play(lambda q: "b", TOY)
        self.assertEqual(s["failed_calls"], 1)
        self.assertAlmostEqual(s["tasks"]["factual"]["cost_per_1000"], 10)
    def test_oracle_takes_cheapest_correct(self):
        self.assertEqual([sb.oracle_pick(r) for r in TOY.values()][:3], ["a", "b", "b"])
    def test_oracle_does_not_treat_unknown_cost_as_free(self):
        r = {"a": row("code", 0.0, 0.10), "b": row("code", 0.0, None)}
        self.assertEqual(sb.oracle_pick(r), "a")
    def test_hidden_is_locked(self):
        with self.assertRaises(PermissionError): sb.load("hidden")

class ImportTests(unittest.TestCase):
    def test_failed_call_scores_zero_with_unknown_cost(self):
        r = make_row("code", "gpt-5", {"index": 1, "score": 0, "prompt_tokens": 0, "completion_tokens": 0})
        self.assertEqual((r["status"], r["score"], r["cost"]), ("failed_call", 0.0, None))
    def test_cost_from_tokens(self):
        r = make_row("code", "gpt-5", {"index": 1, "score": 1, "prompt_tokens": 596, "completion_tokens": 4973})
        self.assertAlmostEqual(r["cost"], 0.050475)
    def test_grouping_is_stable(self):
        self.assertEqual(group_for("same"), group_for("same"))
    @unittest.skipUnless((ROOT/"data/practice.jsonl").exists(), "data not imported")
    def test_groups_do_not_share_questions(self):
        ids = [{json.loads(l)["question"] for l in (ROOT/f"data/{g}.jsonl").read_text().splitlines()}
               for g in ("practice", "tuning", "hidden")]
        self.assertFalse(ids[0] & ids[1] or ids[0] & ids[2] or ids[1] & ids[2])
        self.assertTrue(all(len(v) == 3 for v in sb.load("practice").values()))

if __name__ == "__main__":
    unittest.main()
