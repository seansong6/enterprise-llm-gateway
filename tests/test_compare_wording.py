import unittest

from benchmark.compare_wording import NEW, passes, questions
from benchmark.compare_labellers import sample
from benchmark.compare_wording import read

OLD = {"code": (98, 100), "knowledge": (76, 100), "factual": (100, 100), "advice": (10, 10)}


class WordingTests(unittest.TestCase):
    def test_rule(self):
        self.assertTrue(passes(OLD, OLD | {"knowledge": (81, 100)}))
        self.assertFalse(passes(OLD, OLD | {"knowledge": (80, 100)}))
        self.assertTrue(passes(OLD, OLD | {"knowledge": (90, 100), "factual": (98, 100)}))
        self.assertFalse(passes(OLD, OLD | {"knowledge": (90, 100), "factual": (97, 100)}))
        self.assertFalse(passes(OLD, OLD | {"knowledge": (90, 100), "advice": (8, 10)}))

    def test_wording_does_not_name_the_benchmark(self):
        for name in ("mmlu", "simpleqa", "livecodebench", "leetcode", "benchmark", "multiple choice"):
            self.assertNotIn(name, NEW.lower())


@unittest.skipUnless(__import__("pathlib").Path("data/prompts/practice.jsonl").exists(), "prompt text not downloaded")
class FreshQuestionTests(unittest.TestCase):
    def test_no_question_from_the_first_test(self):
        first = {p["question"] for p in sample(read("practice"))}
        fresh = questions("practice")
        self.assertEqual(len(fresh), 310)
        self.assertFalse(first & {p["question"] for p in fresh})


if __name__ == "__main__":
    unittest.main()
