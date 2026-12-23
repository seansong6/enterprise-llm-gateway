import unittest

from exam import whatif

FLASH, GEMMA, QWEN = "deepseek-v4.1-flash", "gemma-4-31b", "qwen3-235b-a22b-2507"


class WhatIfTests(unittest.TestCase):
    """Uses the real saved exam scores."""
    @classmethod
    def setUpClass(cls):
        cls.data = whatif.load()

    def ask(self, *models, budget=None):
        return whatif.what_if(self.data, list(models), budget)

    def test_flash_alone_wins_when_everything_is_allowed(self):
        r = self.ask(*self.data["models"])
        self.assertEqual((r["recommended"]["name"], set(r["use"].values()), r["labels"]), (f"Always {FLASH}", {FLASH}, None))

    def test_routing_returns_without_flash(self):
        r = self.ask("gpt-5", GEMMA, QWEN)
        self.assertGreater(len(set(r["use"].values())), 1)
        always = next(s for s in r["strategies"] if s["name"] == "Always gpt-5")
        self.assertLess(r["recommended"]["cost_per_1000"], always["cost_per_1000"])

    def test_more_money_never_makes_it_worse_and_the_budget_is_kept(self):
        for models in (["gpt-5", GEMMA, QWEN], ["gpt-5", QWEN], list(self.data["models"])):
            last = 0
            for budget in (0.2, 0.5, 1, 2, 5, 8, 10, 20, 50):
                best = self.ask(*models, budget=budget)["recommended"]
                if best:
                    self.assertLessEqual(best["cost_per_1000"], budget + 1e-6)
                    self.assertGreaterEqual(best["quality"], last - 1e-9)
                    last = best["quality"]

    def test_no_budget_is_never_beaten_by_a_budget_on_both_counts(self):
        import itertools
        everything = list(self.data["models"])
        for size in range(1, 5):
            for models in itertools.combinations(everything, size):
                free = self.ask(*models)["recommended"]
                if free["name"].startswith("Always "):
                    continue  # one simple model is preferred to a slightly better mix
                for budget in (5, 10, 20, 50):
                    other = self.ask(*models, budget=budget)["recommended"]
                    if other:
                        self.assertFalse(other["quality"] > free["quality"] + 1e-9 and other["cost_per_1000"] < free["cost_per_1000"] - 1e-9, (models, budget))

    def test_shares_show_where_prompts_really_go(self):
        r = self.ask("gpt-5", GEMMA)  # only keywords can label here, and they miss most messy prompts
        self.assertAlmostEqual(sum(r["sent"].values()), 1)
        self.assertGreater(r["sent"]["gpt-5"], 0.5)
        self.assertEqual(r["unsure_goes_to"], "gpt-5")

    def test_nothing_fits(self):
        r = self.ask("gpt-5", budget=0.01)
        self.assertEqual((r["recommended"], r["use"]), (None, None))

    def test_labeller_must_be_allowed(self):
        self.assertFalse([s for s in self.ask("gpt-5", GEMMA)["strategies"] if s["name"].startswith(QWEN)])

    def test_saved_table_has_no_unseen_prompts(self):
        self.assertEqual({t: len(n) for t, n in self.data["tasks"].items()}, {"write": 20, "debug": 20, "explain": 20})

    def test_nonsense_is_refused(self):
        for models, budget in (([], None), (None, None), (["other"], None), (["gpt-5"], 0), (["gpt-5"], "5"), (["gpt-5"], True), (["gpt-5"], float("nan"))):
            with self.assertRaises(ValueError):
                whatif.what_if(self.data, models, budget)


if __name__ == "__main__":
    unittest.main()
