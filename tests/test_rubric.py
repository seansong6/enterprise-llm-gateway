import json, unittest
from pathlib import Path
from benchmark.rubric import rubric_score

CONFIG = Path(__file__).resolve().parents[1] / "config"

class RubricTests(unittest.TestCase):
    W = {"downside": 3, "actionable": 1}
    def test_important_items_count_more(self):
        self.assertGreater(rubric_score(self.W, {"downside": "good", "actionable": "fail"}),
                           rubric_score(self.W, {"downside": "fail", "actionable": "good"}))
    def test_fail_costs_three_times_mediocre(self):
        lost = {m: 1 - rubric_score(self.W, {"downside": "good", "actionable": m}) for m in ("mediocre", "fail")}
        self.assertAlmostEqual(lost["fail"], 3 * lost["mediocre"])
    def test_never_below_zero(self):
        self.assertEqual(rubric_score(self.W, {"downside": "fail", "actionable": "fail"}), 0)
    def test_missing_or_unknown_mark_is_an_error(self):
        with self.assertRaises(ValueError): rubric_score(self.W, {"downside": "good"})
        with self.assertRaises(ValueError): rubric_score({"a": 1}, {"a": "great"})
    def test_every_prompt_has_complete_weights(self):
        items = {q["id"] for q in json.loads((CONFIG/"checklists.json").read_text())["advice"]["questions"]}
        for p in json.loads((CONFIG/"advice_prompts.json").read_text())["prompts"]:
            self.assertEqual(set(p["weights"]), items | {"specific"})
            self.assertTrue(p["specific_check"])
            self.assertEqual(rubric_score(p["weights"], dict.fromkeys(p["weights"], "good")), 1)

if __name__ == "__main__":
    unittest.main()
