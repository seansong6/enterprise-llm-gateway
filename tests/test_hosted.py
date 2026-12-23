import html
import json
import re
import tempfile
import unittest
from pathlib import Path

from app.build_hosted import build
from exam import whatif
from exam.preset import Preset


class HostedTests(unittest.TestCase):
    """The hosted copy has no server, so everything its pages need must be in the folder."""
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        build(cls.folder)
        cls.saved, cls.data = json.loads((cls.folder / "saved.json").read_text()), whatif.load()

    def test_the_planner_has_what_it_needs(self):
        self.assertTrue((self.folder / "planner.js").exists())
        bench = self.saved["/api/benchmark"]
        self.assertEqual(bench, json.loads(json.dumps(whatif.planner_data(self.data))))
        self.assertNotIn("deepseek-v4.1-flash", bench["scores"])
        self.assertTrue(any(set(s["tasks"]) == set(bench["tasks"]) for s in bench["label_sets"]))
        for rows in bench["scores"].values():
            self.assertTrue(all(cost is not None for _, cost in rows.values()))

    def test_page_has_nothing_that_needs_the_server(self):
        page = (self.folder / "index.html").read_text()
        self.assertIn("data-hosted", page)
        for gone in ('href="#try"', 'href="#rules"', '"/app.js"', "Runs on this computer only"):
            self.assertNotIn(gone, page)

    def test_benchmark_page_quotes_real_questions_and_scores(self):
        """docs/benchmark.md and the page made from it must match the exam."""
        text = Path("docs/benchmark.md").read_text()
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
