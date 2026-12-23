# LLM Gateway

Sends each prompt to a model that suits it, instead of sending everything to the most expensive one.

**Version 1 result:** on 1,655 questions kept aside until the end, the gateway matched GPT-5's average quality at 23% lower cost.

| | Quality | Cost per 1,000 | Code | Knowledge | Factual |
|---|---|---|---|---|---|
| **This gateway** | **76.1%** | **$20.00** | 88.5% | 84.6% | 55.2% |
| Always GPT-5 | 75.4% | $25.81 | 88.5% | 86.5% | 51.1% |
| Keyword labels, same routes | 75.3% | $13.63 | 84.4% | 84.4% | 56.9% |
| Always Qwen3 | 69.2% | $0.53 | 70.2% | 82.2% | 55.2% |

The likely range for the quality difference against GPT-5 is -0.7 to +2.5 points, so this is a match, not a win. Costs are replayed from recorded token counts at list price, plus the real cost of labelling. Full numbers are in [docs/results-v1](docs/results-v1/final-result.json).

## How it works

1. **What kind of prompt is it?** A cheap model (Qwen3) labels it code, knowledge, factual, advice or unsure.
2. **Which models are allowed?** Company rules remove models that can't be used for this data. The label can't override them.
3. **Which allowed model is best?** Each label has an ordered list in [config/routes.json](config/routes.json). If a model fails, the next allowed one is tried.

| Label | First choice | Why |
|---|---|---|
| Code | GPT-5 | Highest score |
| Knowledge | DeepSeek R1 | Cheapest within 5 points of GPT-5 |
| Factual | Qwen3 | Highest score and cheapest |
| Advice, unsure | GPT-5 | Cautious default, not proven |

## How it was tested

The data is [LLMRouterBench](https://huggingface.co/datasets/NPULH/LLMRouterBench), which recorded how each model answered each question. Strategies are replayed against those records, so testing one needs no new model answers. The 8,381 questions come from LiveCodeBench (code), MMLU-Pro (knowledge) and SimpleQA (factual).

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

## Try it

Python 3.10 or newer. Nothing to install.

```sh
python -m unittest discover -s tests         # run the tests
python -m benchmark.scoreboard               # compare strategies on practice questions
python -m benchmark.scoreboard tuning
python -m gateway.ask "Should we split our app into microservices?"      # shows the route, sends nothing
```

For real answers, copy `.env.example` to `.env`, add an OpenRouter key, then add `--live`. Live use is capped at $1 in total, and prompts and answers are not saved. Each paid script shows its plan first and spends nothing without `--go`.

To rebuild `data/`, download `bench-release.tar.gz` (1.28 GB) at revision b95870f9e60c589e82f7972c91ffa8de9ca89f85, then run `python -m benchmark.import_data path/to/bench-release.tar.gz`. Question text is not included in this repository. The labeller comparisons and the final test need it; the import script recreates it.

## The model exam

Benchmarks go out of date and don't match every company's work. The exam gives any set of models your own tasks, then compares whole routing strategies on the results: one model for everything, keyword labels, model labels, or routes built from the scores.

**Tasks are a shared library, and a preset picks from it.** A task is paid for once, then any preset can use it.

| Preset | Tasks | Tested? |
|---|---|---|
| Software team | write, debug, explain | Yes |
| Tech company | the same, plus company documents | Not yet |
| Engineering firm | calculations, documents, tables | Not yet |
| Business team | tables, documents | Not yet |

The app also shows a **CAD design** card with results from a [published benchmark](https://arxiv.org/abs/2605.18430). They are not ours, and no recommendation uses them. A CAD exam of our own would come next.

Code is graded by running it, exact answers by checking them, and explanations by a judge model. Every task has 30 prompts, written the way people really type. In the first small run, one cheap new model (DeepSeek V4.1 Flash) matched GPT-5 on all three coding tasks for under 1% of the cost, so the exam recommended no routing at all. See the [results and what went wrong](docs/adr/005-model-exam.md#first-run-the-tech-preset). It is a demonstration, not a ranking of models.

> **For a real company:** this demo uses made-up prompts and a mid-priced judge to stay cheap. In practice, build the routing on the company's own prompts, with permission and private details removed, not on public or synthetic ones. Use the strongest model available as the judge, ideally from a different maker than the models being tested, and check it against people.

```sh
python -m exam check          # is the exam itself sound? (free)
python -m exam plan           # what would it cost? (free)
python -m exam answers --go --first 3   # a small pilot (paid)
python -m exam status         # what it cost so far, and what the rest should cost (free)
python -m exam answers --go   # every model answers the rest (paid)
python -m exam judge --go     # a judge model marks the explanations (paid)
python -m exam human          # mark 10 yourself, to check the judge
python -m exam labels --go    # a model sorts the prompts by task (paid)
python -m exam compare        # compare strategies, check the best on unseen prompts (free)
python -m exam compare --budget 5   # the best quality for at most $5 per 1,000 prompts (free)
python -m exam compare --within 3   # the cheapest within 3 points of GPT-5 (free)
python -m exam publish        # update the scores the app uses (free)
```

Add `--neat` to any step to use the neat wording. Add `--preset engineering` to any step to use another preset. To add a model, edit `config/exam.json`. To add a preset, list its tasks and how common each one is in `presets/`. To add a task, make a folder in `tasks/`. Code written by models runs in the macOS sandbox, so `check` and `compare` need a Mac. See [why it exists and how it decides](docs/adr/005-model-exam.md).

## What if?

The same exam gives different answers for companies with different limits. This is the software team:

| Situation | Recommendation | Exam score | Cost per 1,000 |
|---|---|---|---|
| Everything allowed | DeepSeek V4.1 Flash for everything | 99% | $0.17 |
| Can't use DeepSeek | Gemma 4 writes, GPT-5 debugs and explains | 94% | $10.97 |
| Can't use DeepSeek, $5 budget | Gemma 4 writes and debugs, GPT-5 explains | 92% | $2.33 |
| Can't use DeepSeek, within 5 points of GPT-5 | Gemma 4 for everything | 91% | $0.16 |
| *Always GPT-5, to compare* | | 96% | $23.35 |

These use the 60 prompts for choosing, so only the first row was also checked on unseen prompts. An exam this small can't prove that routing beats Gemma 4 alone. The app's **What if** page lets you try any mix of models and budget. It needs no key.

## The local app

```sh
python -m app.server --demo     # made-up answers, no key needed
python -m app.server            # real answers, using the key in .env
```

Then open http://localhost:8765. It opens on **What if**. **Try it** shows the label, which models are allowed, which one is picked and why, updating as you type. **Rules** turns models on or off, sets the order for each label and estimates the effect. **Results** lets you compare the version 1 strategies. It runs on your computer only; the page's one outside request is for its font. Prompts and answers are not saved, but rule changes are, in `results/ask/rules.json`. They don't change the version 1 routes, and the command line ignores them.

## Where things are

- `exam/`, `tasks/`, `presets/`: the model exam, its task library and the presets, added after version 1
- `app/`: the local app, added after version 1
- `gateway/`: labeller, rules, routing and live calls
- `benchmark/`: strategies, scoring, grading and the final test
- `config/`: routes, rules, prices and checklists
- `docs/adr/`: the decisions and the reasons for them
- `docs/DESIGN.md`: the original plan, which goes further than version 1
- `gateway/router.py`, `gateway/demo.py`, `config/models.json`: the first prototype. The demo uses made-up numbers, which are not part of the results.

## Next

Pages to save prompts, correct labels and compare routing strategies. Then more advice prompts, with an LLM judge checked against human grades, and a new set of unseen questions.

## Credits

Scores and token counts come from LLMRouterBench. The underlying datasets keep their own licences.
