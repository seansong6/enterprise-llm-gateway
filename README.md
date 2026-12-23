# LLM Gateway

A tool for choosing which language models a team should use, and for testing whether routing between them is worth it. Pick the kinds of work a team does, a budget and a quality limit, and the planner returns the routing plan that fits best, using saved benchmark results.

**[Planner](https://seansong6.github.io/enterprise-llm-gateway/)** · **[Report](https://seansong6.github.io/enterprise-llm-gateway/#report)** · **[Benchmark questions and labelling](docs/benchmark.md)**

![The planner, set to a software team](docs/whatif.jpg)

## Results

**Study 1, public benchmark.** On 1,655 held-out questions from LLMRouterBench [1], a router matched GPT-5's average quality at 23% lower cost. Free keyword labels also passed. Details are in [version 1](docs/version-1.md).

**Study 2, team tasks.** Score and cost per 1,000 prompts. "Routed" is the cheapest plan within 2 points of GPT-5.

| Team | GPT-5 only | Routed | Gemma 4 only |
|---|---|---|---|
| Software team | 95.8%, $23.35 | 94.2%, $10.97 | 91.2%, $0.16 |
| Tech company | 96.8%, $19.33 | 95.1%, $1.71 | 93.4%, $0.13 |
| Business team | 97.5%, $7.80 | 97.5%, $5.95 | 92.5%, $0.14 |
| Engineering firm | 98.6%, $9.96 | 97.1%, $1.33 | 93.6%, $0.14 |

DeepSeek V4.1 Flash was also tested, and matched GPT-5 for under 1% of the cost. It is left out of the planner because some companies restrict DeepSeek models. Where it is allowed, none of these teams would need a router. See [007](docs/adr/007-leave-deepseek-out.md).

## Run it yourself

You need Python 3.10 or newer. There is nothing to install, and no key is needed.

```sh
python -m app.server --demo
```

Open http://localhost:8765. The scores are real, saved from the benchmark. The local version also has **Try it**, which routes a prompt as you type, and **Rules**. Chat answers are made up in demo mode.

## How it works

1. **Tasks** are a shared library: write, debug and explain code, engineering calculations, tables, and company documents. Each has 30 prompts, written the way people really type.
2. **A mix** says which tasks a team does, and how common each one is. The planner takes any mix, and `presets/` holds four example teams.
3. **Every model answers every prompt once.** Code is run against hidden tests in a sandbox. Calculations, tables and documents have one right answer. Explanations are marked by an AI judge, Gemini Helium, because they have no single right wording. It isn't told who wrote them.
4. **Strategies are compared** on those saved answers: one model for everything, or a route for each task, with labelling mistakes and labelling costs included.
5. **The winner is checked** on prompts that weren't used to choose it. So far this has been done with DeepSeek included, not for the three-model plans above.

Set a budget and it finds the best quality that fits. Set how much quality you'd give up and it finds the cheapest option that stays inside. [How it decides](docs/adr/005-model-exam.md), and [how budget and quality work](docs/adr/006-task-library-and-quality.md).

## Method notes

- A 37-cent pilot showed that the length limit was cutting one model off. Several "wrong" answers came from unclear questions, which were fixed for every model and [recorded](docs/adr/005-model-exam.md#first-run-the-tech-preset).
- Keyword rules labelled 85 of 90 tidy coding prompts correctly, and 12 of 90 once the prompts were reworded the way people type.
- A tidier version of the labelling instructions cut correct code labels from 97% to 28%, so it was not used.

## Limitations

- This is a demonstration, not a ranking of models. With 20 prompts per task for choosing and 10 for checking, only big differences show.
- The calculation, table and document prompts were too easy to separate the best models. DeepSeek V4.1 Flash got every one of them right.
- Teams share tasks, so some unseen prompts were checked more than once. Each reuse makes them a weaker check.
- The prompts, tests and answer keys were written by an AI. I reviewed some of them, and no person has checked the judge's marks.
- It isn't a production gateway. It has no login, and its privacy check is a simple pattern match.

**For a real company:** compare against a stronger current model than GPT-5, such as GPT-6.3 Astra. Use your own prompts, with permission and private details removed, and the strongest judge you can, ideally from a different maker than the models being tested. Check that judge against people.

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
| `exam/`, `tasks/`, `presets/` | The task benchmark, its questions and the example teams |
| `app/` | The app, and the build for the hosted copy |
| `gateway/` | Labelling, rules, live calls and the spending cap |
| `benchmark/`, `data/` | [Version 1](docs/version-1.md) and its recorded scores |
| `docs/adr/` | Each decision, and why |
| `docs/results-exam/` | Full results for each team |

## How it was built

I built this with Claude Code, which wrote most of the code, prompts and tests. I set the direction and made the decisions: what to test, when to stop, and the change from a router to an evaluator.

## References

1. Li, H., Zhang, Y., Guo, Z., et al. (2026). LLMRouterBench: A Massive Benchmark and Unified Framework for LLM Routing. *Findings of ACL 2026*. [arXiv:2601.07206](https://arxiv.org/abs/2601.07206). Study 1 uses its [recorded scores](https://huggingface.co/datasets/NPULH/LLMRouterBench), whose datasets keep their own licences.
2. Jain, N., et al. (2024). LiveCodeBench. [arXiv:2403.07974](https://arxiv.org/abs/2403.07974)
3. Wang, Y., et al. (2024). MMLU-Pro. [arXiv:2406.01574](https://arxiv.org/abs/2406.01574)
4. Wei, J., et al. (2024). Measuring short-form factuality in large language models (SimpleQA). [arXiv:2411.04368](https://arxiv.org/abs/2411.04368)
5. Lin, B. Y., et al. (2024). WildBench. [arXiv:2406.04770](https://arxiv.org/abs/2406.04770). The informal wording is based on reading its [prompts](https://huggingface.co/datasets/allenai/WildBench).
