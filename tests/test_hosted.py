import html
import json
import random
import re
import tempfile
import unittest
from pathlib import Path

from app.build_hosted import build
from exam import whatif
from exam.preset import Preset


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
            ask = (rng.choice([p for p, v in self.data["presets"].items() if v["ready"]]), rng.sample(everything, rng.randint(1, len(everything))),
                   rng.choice(whatif.BUDGETS), rng.choice(whatif.DROPS), rng.choice(everything))
            self.assertEqual(self.look_up(*ask), json.loads(json.dumps(whatif.what_if(self.data, *ask))), ask)

    def test_page_has_nothing_that_needs_the_server(self):
        page = (self.folder / "index.html").read_text()
        self.assertIn("data-hosted", page)
        for gone in ('href="#try"', 'href="#rules"', '"/app.js"', "Runs on this computer only"):
            self.assertNotIn(gone, page)

    def test_exam_page_quotes_real_questions_and_scores(self):
        """docs/exam.md and the page made from it must match the exam."""
        text = Path("docs/exam.md").read_text()
        page = html.unescape(re.sub(r"<[^>]+>", "", (self.folder / "index.html").read_text())).replace("\u201c", '"').replace("\u201d", '"').replace("\u2019", "'")
        asked = [p["messy"] for name in ("tech", "engineering") for tasks in Preset(name).prompts.values() for p in tasks.values()]
        rows = [[c.strip() for c in line.strip("|").split("|")] for line in text.splitlines() if line.startswith("|")]
        starts = [i for i, r in enumerate(rows) if "Example question" in r]
        quoted = [r[rows[i].index("Example question")] for i in starts for r in rows[i + 2:i + 8]]
        self.assertEqual(len(quoted), 12)
        for q in quoted:
            self.assertTrue(any(a.startswith(q) for a in asked), q)
            self.assertIn(q, page)
        names = {"GPT-5": "gpt-5", "Gemma 4": "gemma-4-31b", "Qwen3": "qwen3-235b-a22b-2507"}
        at = rows.index(["Task", *names])
        for task, *shown in rows[at + 2:at + 8]:
            for model, score in zip(names.values(), shown):
                marks = [self.data["scores"][model][n][0] for n in self.data["tasks"][task.lower()]]
                self.assertLessEqual(abs(100 * sum(marks) / len(marks) - float(score.strip("%"))), 0.51)


if __name__ == "__main__":
    unittest.main()
