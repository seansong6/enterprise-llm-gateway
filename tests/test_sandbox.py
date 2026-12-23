import os
import time
import unittest

from exam import sandbox


@unittest.skipUnless(os.path.exists(sandbox.TOOL), "needs macOS")
class SandboxTests(unittest.TestCase):
    def test_nothing_gets_out(self):
        self.assertEqual(len(sandbox.prove()), 8)

    def test_a_broken_sandbox_is_noticed(self):
        real = sandbox.PROFILE
        self.addCleanup(setattr, sandbox, "PROFILE", real)
        for rule in ("(deny network*)", "(deny file-write*)", "(deny process-fork)", '(subpath "/Users")', "(deny signal (target others))"):
            sandbox.PROFILE = real.replace(rule, "")
            with self.subTest(rule), self.assertRaises(sandbox.SandboxProblem):
                sandbox.prove()

    def test_grading(self):
        good = "def double(n): return n * 2"
        self.assertEqual(sandbox.passes_tests(good, "assert double(2) == 4"), (True, ""))
        self.assertIn("AssertionError", sandbox.passes_tests(good, "assert double(2) == 5")[1])
        self.assertIn("SyntaxError", sandbox.passes_tests("def double(n) return", "assert True")[1])

    def test_ordinary_answers_run_normally(self):
        code = "from __future__ import annotations\nfrom dataclasses import dataclass\n@dataclass\nclass P:\n    x: int\nif __name__ == '__main__':\n    input()"
        self.assertEqual(sandbox.passes_tests(code, "assert P(1).x == 1"), (True, ""))

    def test_quitting_early_is_not_a_pass(self):
        self.assertFalse(sandbox.passes_tests("import sys; sys.exit(0)", "assert False")[0])
        self.assertFalse(sandbox.passes_tests("print('passed')\nimport os; os._exit(0)", "assert False")[0])

    def test_loops_memory_and_output_are_limited(self):
        start = time.monotonic()
        self.assertEqual(sandbox.run("while True: pass", 1)[0], "too slow")
        self.assertEqual(sandbox.run("x = []\nwhile True: x.append(bytearray(50_000_000))")[0], "too much memory")
        self.assertLessEqual(len(sandbox.run("while True: print('x' * 1000)")[1]), sandbox.OUTPUT_BYTES)
        self.assertLess(time.monotonic() - start, 15)


if __name__ == "__main__":
    unittest.main()
