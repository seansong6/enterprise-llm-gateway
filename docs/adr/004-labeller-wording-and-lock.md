# 004: Labeller wording, and locking the setup

**Date:** 2026-12-23, before any hidden run.

**How the question groups are used.** Labeller wording is written and compared on practice questions only (plus our 10 advice prompts). Routes are chosen on practice and adjusted on tuning. The hidden group is scored once.

**Wording test.** We tried cleaner definitions: knowledge = must be worked out, factual = can be looked up, and no mention of programming puzzles. The rule for switching was written first. On 300 practice questions not used in the first labeller test:

| Right labels | Current | New |
|---|---|---|
| Code | 97% | 28% |
| Knowledge | 68% | 47% |
| Factual | 100% | 100% |

The new wording failed, so the test stopped before using tuning questions. The current wording stays.

**Limits**
- The code definition mentions "programming puzzles that describe inputs and outputs", which fits this benchmark. Without that hint most puzzles were labelled knowledge. The code label score may not carry over to everyday requests.
- Knowledge and factual overlap (see 003).

**Locked.** `config/locked.json` holds fingerprints of the labeller, routes, scoring code and hidden data. The final test refuses to run if any of them change.
