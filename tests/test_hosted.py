import json
import random
import tempfile
import unittest
from pathlib import Path

from app.build_hosted import build
from exam import whatif


class HostedTests(unittest.TestCase):
    """The hosted page looks answers up. Each must be exactly what the live code would say."""
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        build(cls.folder)
        cls.saved, cls.data = json.loads((cls.folder / "saved.json").read_text()), whatif.load()

    def look_up(self, preset, models, budget, within, against):  # the same steps as lookUp in app.js
        exam, found = self.saved["/api/exam"], self.saved["whatif"][preset]
        chosen = found["answers"][str(sum(2 ** i for i, m in enumerate(exam["models"]) if m in models))]
        yard = exam["models"].index(against)
        column = 0 if within is None else 1 + yard * (len(exam["drops"]) - 1) + exam["drops"].index(within)
        yardstick = found["against"][yard]
        return chosen["bodies"][chosen["index"][exam["budgets"].index(budget)][column]] | {"against": yardstick, "floor": None if within is None else yardstick["quality"] - within / 100}

    def test_saved_answers_match_the_live_ones(self):
        rng, everything = random.Random(1), list(self.data["scores"])
        for _ in range(250):
            ask = (rng.choice([p for p, v in self.data["presets"].items() if v["ready"]]), rng.sample(everything, rng.randint(1, 4)),
                   rng.choice(whatif.BUDGETS), rng.choice(whatif.DROPS), rng.choice(everything))
            self.assertEqual(self.look_up(*ask), json.loads(json.dumps(whatif.what_if(self.data, *ask))), ask)

    def test_page_has_nothing_that_needs_the_server(self):
        page = (self.folder / "index.html").read_text()
        self.assertIn("data-hosted", page)
        for gone in ('href="#try"', 'href="#rules"', '"/app.js"', "Runs on this computer only"):
            self.assertNotIn(gone, page)


if __name__ == "__main__":
    unittest.main()
