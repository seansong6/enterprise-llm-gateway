# 007: Leave DeepSeek out of the comparison

**Date:** 2026-12-23. Decided after seeing the results.

**Decision.** The app, report and README compare GPT-5, Gemma 4 and Qwen3. DeepSeek V4.1 Flash is left out through `LEFT_OUT` in `exam/whatif.py`.

**Why.** Some companies restrict DeepSeek models. With Flash included it was recommended for every team, so the tool said little to anyone who can't use it.

**What this changes.** With Flash, no team needed a router. Without it, routing is the cheapest way to stay within 2 points of GPT-5. Because the choice was made after seeing scores and it changes the conclusion, the report and README both state Flash's result.

**What stays.** Its answers and scores remain in `docs/results-exam/`. Study 1 used DeepSeek R1 for knowledge questions, and that locked result is unchanged.

**Not done.** The three-model plans come from the choosing prompts only. The check on unseen prompts was run with Flash included.
