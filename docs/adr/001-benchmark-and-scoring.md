# 001: Benchmark data and scoring

**Status:** accepted by the author. The winning rule was used for the final test on 2026-12-23. **Date:** 2026-12-22

**Context.** We need to compare routing strategies without paying for model calls.

**Decision**
- Data: LLMRouterBench. Models: GPT-5, DeepSeek-R1, Qwen3-235B. Tasks: code, knowledge, factual. All complete questions are used.
- Quality, cost and speed stay separate. Tasks are averaged equally.
- Cost = tokens x list price, because some recorded costs are wrong.
- Failed calls score 0 and their cost is unknown, never zero.
- Questions split 60/20/20 into practice, tuning and hidden, by question text.
- Each category has a short yes/no checklist in config/checklists.json (draft).
- Advice is its own line, outside the main average.

**Alternatives.** 100-300 questions (too noisy to see a 3-point change); adding general open-ended prompts (the author preferred advice specifically).

**Evidence and limits**
- The benchmark has almost no advice prompts, so advice needs our own prompts and live model calls.
- No per-question timing exists, so speed is not measured.
- Models are from 2025 and the tasks are academic stand-ins for office work.
- The factual judge was spot-checked on practice questions: 79-85% of answers it marked correct contain the known answer word for word, against 1-11% of those marked incorrect.
- Averages over all questions were seen while choosing the setup, so the hidden group is not perfectly unseen.

**Winning rule (written 2026-12-22, before any hidden run).** Compared with always using GPT-5: average quality at most 3 points lower, and no task more than 5 points lower. The hidden group is run once.

**Route change (2026-12-23, before any hidden run).** Knowledge now goes to DeepSeek R1 first instead of Qwen3. Qwen3 was 4.3 points behind GPT-5 on practice but 5.8 behind on tuning, over the 5-point limit. R1 was about 3.5 behind on both. The change costs more: about $8 against $0.60 per 1,000 knowledge questions.

**Revisit when** live results from our own prompts disagree with the benchmark.
