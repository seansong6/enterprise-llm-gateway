# 003: Knowledge and factual overlap

Status: finding recorded 2026-12-23. Whether to keep both labels is still the author's decision.

## What we saw
- The "right" label is the dataset a question came from: MMLU-Pro = knowledge, SimpleQA = factual, LiveCodeBench = code. This mapping is ours, not the benchmark authors'.
- On 100 practice knowledge prompts, the LLM labeller chose knowledge 76 times and factual 18 times. All 100 factual prompts were labelled factual.
- Some of the 18 are plain lookups, such as asking who held an office in a given year. Others need calculation and are real labelling mistakes.
- So a dataset name is an imperfect answer key for the type of a question.

## Why the difference still matters
| Correct answers | GPT-5 | Qwen3 |
|---|---|---|
| Knowledge, practice / tuning | 87.1% / 89.0% | 82.8% / 83.2% |
| Factual, practice / tuning | 46.9% / 47.7% | 54.2% / 51.2% |

The better model is different for each, so merging them would hide a useful routing signal.

## Limits
- SimpleQA is deliberately hard, so these factual scores may not match everyday lookups.
- The three datasets used here have no advice questions. Advice is tested separately, on 10 prompts we wrote, with 6 answers graded by hand.
