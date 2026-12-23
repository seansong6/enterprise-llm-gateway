# LLM Gateway

**Which AI models should a team use, and is it worth routing between them?** Give this tool your tasks, the models you allow, and a budget or a quality level. It tells you what to use, based on an exam every model took.

**[Try it in your browser](https://seansong6.github.io/enterprise-llm-gateway/)**, or read [how I got here](https://seansong6.github.io/enterprise-llm-gateway/#design).

![The What if page: a software team that can't use DeepSeek, with a $5 budget](docs/whatif.jpg)

## What it found

The same software team gets a different answer when its limits change:

| Situation | Recommendation | Exam score | Cost per 1,000 prompts |
|---|---|---|---|
| Everything allowed | DeepSeek V4.1 Flash for everything. No routing. | 99% | $0.17 |
| Can't use DeepSeek | Route: Gemma 4 writes, GPT-5 debugs and explains | 94% | $10.97 |
| Can't use DeepSeek, $5 budget | Route: Gemma 4 writes and debugs, GPT-5 explains | 92% | $2.33 |
| Can't use DeepSeek, within 5 points of GPT-5 | Gemma 4 for everything | 91% | $0.16 |
| *Always GPT-5, to compare* | | 96% | $23.35 |

I started out building a router. The exam then showed that one cheap, new model matched GPT-5 for all four teams, for under 1% of the cost, so none of them needs one unless something rules that model out.

## Run it yourself

You need Python 3.10 or newer. There is nothing to install, and no key is needed.

```sh
python -m app.server --demo
```

Open http://localhost:8765. The **What if** scores are real, saved from the exam. This version also has **Try it**, which routes a prompt as you type, and **Rules**. Only the chat answers are made up in demo mode.

## How it works

1. **Tasks** are a shared library: write, debug and explain code, engineering calculations, tables, and company documents. Each has 30 prompts, written the way people really type.
2. **Presets** pick tasks for a kind of team, and say how common each one is.
3. **Every model answers every prompt once.** Code is run against hidden tests in a sandbox. Calculations, tables and documents have one right answer. Explanations are marked by a judge model that isn't told who wrote them.
4. **Strategies are compared** on those saved answers: one model for everything, or a route for each task, with labelling mistakes and labelling costs included.
5. **The winner is checked** on prompts that weren't used to choose it.

Set a budget and it finds the best quality that fits. Set how much quality you'd give up and it finds the cheapest option that stays inside. [How it decides](docs/adr/005-model-exam.md), and [how budget and quality work](docs/adr/006-task-library-and-quality.md).

## What I learned

- **Test the test.** A 37-cent pilot showed that my own length limit was cutting one model off. Several "wrong" answers later turned out to be unclear questions of mine, so I fixed them for every model and [wrote down each change](docs/adr/005-model-exam.md#first-run-the-tech-preset).
- **Neat prompts hide problems.** Free keyword rules labelled 85 of my 90 tidy coding prompts correctly, and 12 of 90 once I rewrote them the way people type.
- **Tidier instructions can be worse.** A cleaner version of the labelling instructions cut correct code labels from 97% to 28%. A test caught it.
- **A small baseline can nearly win.** In [version 1](docs/version-1.md), which matched GPT-5 for 23% less on 1,655 hidden benchmark questions, free keywords passed too.

## Limits

- This is a demonstration, not a ranking of models. With 20 prompts per task for choosing and 10 for checking, only big differences show.
- The calculation, table and document prompts were too easy to separate the best models. DeepSeek Flash got every one of them right.
- Teams share tasks, so some unseen prompts were checked more than once. Each reuse makes them a weaker check.
- The prompts, tests and answer keys were written by an AI. I reviewed some of them, and no person has checked the judge's marks.
- It isn't a production gateway. It has no login, and its privacy check is a simple pattern match.

**For a real company:** use your own prompts, with permission and private details removed, and the strongest judge you can, ideally from a different maker than the models being tested. Check that judge against people.

## Add your own

- **A model:** add it to `config/exam.json`.
- **A team:** list its tasks in `presets/`.
- **A task:** make a folder in `tasks/` with prompts and how to grade them.

```sh
python -m exam check                           # is the exam itself sound? (free)
python -m exam plan --preset engineering       # what would it cost? (free)
python -m exam answers --go --first 3          # a small pilot (paid)
python -m exam compare --within 3              # the cheapest within 3 points of GPT-5 (free, once answered)
python -m unittest discover -s tests           # run the tests
```

Paid steps need an OpenRouter key in `.env`, show their cost first, and stop at a spending cap. `python -m exam --help` lists every step. Code that models write runs in the macOS sandbox, so `check` and `compare` need a Mac. A company should use throwaway containers instead.

## Where things are

| | |
|---|---|
| `exam/`, `tasks/`, `presets/` | The exam, its tasks and the teams |
| `app/` | The app, and the build for the hosted copy |
| `gateway/` | Labelling, rules, live calls and the spending cap |
| `benchmark/`, `data/` | [Version 1](docs/version-1.md) and its recorded scores |
| `docs/adr/` | Each decision, and why |
| `docs/results-exam/` | Full results for each team |

## How it was built

I built this with Claude Code, which wrote most of the code, prompts and tests. I set the direction and made the decisions: what to test, when to stop, and the change from a router to an evaluator.

Version 1 uses scores from [LLMRouterBench](https://huggingface.co/datasets/NPULH/LLMRouterBench), whose datasets keep their own licences. The messy wording is based on reading prompts in [WildBench](https://huggingface.co/datasets/allenai/WildBench).
