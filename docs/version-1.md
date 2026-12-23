# Version 1: does routing beat always using the best model?

The first study behind this project, finished on 2026-12-23 and tagged `v1.0`. It used a public benchmark. The model exam in the main README came later and replaced it as the way to choose models.

**Version 1 result:** on 1,655 questions kept aside until the end, the gateway matched GPT-5's average quality at 23% lower cost.

| | Quality | Cost per 1,000 | Code | Knowledge | Factual |
|---|---|---|---|---|---|
| **This gateway** | **76.1%** | **$20.00** | 88.5% | 84.6% | 55.2% |
| Always GPT-5 | 75.4% | $25.81 | 88.5% | 86.5% | 51.1% |
| Keyword labels, same routes | 75.3% | $13.63 | 84.4% | 84.4% | 56.9% |
| Always Qwen3 | 69.2% | $0.53 | 70.2% | 82.2% | 55.2% |

The likely range for the quality difference against GPT-5 is -0.7 to +2.5 points, so this is a match, not a win. Costs are replayed from recorded token counts at list price, plus the real cost of labelling. Full numbers are in [results-v1](results-v1/final-result.json).

## How it works

1. **What kind of prompt is it?** A cheap model (Qwen3) labels it code, knowledge, factual, advice or unsure.
2. **Which models are allowed?** Company rules remove models that can't be used for this data. The label can't override them.
3. **Which allowed model is best?** Each label has an ordered list in [config/routes.json](../config/routes.json). If a model fails, the next allowed one is tried.

| Label | First choice | Why |
|---|---|---|
| Code | GPT-5 | Highest score |
| Knowledge | DeepSeek R1 | Cheapest within 5 points of GPT-5 |
| Factual | Qwen3 | Highest score and cheapest |
| Advice, unsure | GPT-5 | Cautious default, not proven |

## How it was tested

The data is [LLMRouterBench](https://huggingface.co/datasets/NPULH/LLMRouterBench) (Li et al., 2026, [arXiv:2601.07206](https://arxiv.org/abs/2601.07206)), which recorded how each model answered each question. Strategies are replayed against those records, so testing one needs no new model answers. The 8,381 questions come from LiveCodeBench (code), MMLU-Pro (knowledge) and SimpleQA (factual).

- **Practice (4,980):** write the labeller's instructions and choose routes.
- **Tuning (1,746):** adjust the routes.
- **Hidden (1,655):** scored once, after everything was locked.

The pass rule was written before the hidden run: average quality at most 3 points below GPT-5, and no type more than 5 points below.

## What went wrong, and what it taught us

- **The simple version nearly won.** Free keyword labels also passed the final test, at a lower cost. We rejected keywords early, when mislabelled code often went to the weakest model. Sending knowledge to R1 made those mistakes less harmful, and we didn't properly redo the comparison. We kept the LLM labeller as the official result, because switching after seeing the hidden scores would defeat the point of hiding them.
- **Clearer instructions made the labeller worse.** A tidier rewrite cut correct code labels from 97% to 28%. The test caught it, so it was never used.
- **A connection problem looked like a bad labeller.** 96 of 310 calls were refused and counted as "unsure". Failures are now retried and reported separately.
- **Two live calls hung for ten minutes.** There is now a two-minute timeout and a fallback model.
- **Our grading checklist was ambiguous.** Grading by hand showed that "names the main downside" could be read two ways.

## Limits

- These are academic questions, not real office prompts.
- The "right" label is the dataset a question came from. That was our choice, and knowledge and factual overlap: 70% of knowledge questions got the matching label.
- The code instruction mentions programming puzzles with inputs and outputs, which fits this benchmark. It may do worse on everyday requests.
- Averages over all questions were seen while choosing the setup, so the hidden group is not perfectly unseen. It is now used up.
- Advice is only a pilot: 10 prompts, and 6 answers graded by one person. It can't rank models.
- Speed isn't compared, because the benchmark has no timing for each question.
- This is a study with a command-line tool. It has no login, and its privacy check is a simple pattern match, not real data protection.

## Run it again

```sh
python -m benchmark.scoreboard               # compare strategies on practice questions
python -m benchmark.scoreboard tuning
python -m gateway.ask "Should we split our app into microservices?"      # shows the route, sends nothing
```

For real answers, copy `.env.example` to `.env`, add an OpenRouter key, then add `--live`. Live use is capped at $1 in total, and prompts and answers are not saved.

To rebuild `data/`, download `bench-release.tar.gz` (1.28 GB) at revision b95870f9e60c589e82f7972c91ffa8de9ca89f85, then run `python -m benchmark.import_data path/to/bench-release.tar.gz`. Question text is not included in this repository. The labeller comparisons and the final test need it; the import script recreates it.

The decisions are written up in [001](adr/001-benchmark-and-scoring.md) to [004](adr/004-labeller-wording-and-lock.md).
