# 005: The model exam

**Date:** 2026-12-23. The design was written before any model took it. The results section was added after.

## Why it exists
Version 1 chose routes from a published benchmark. A company can't rely on that for long:
- New models come out that no benchmark in our data covers.
- Its tasks differ from the benchmark's. "Code" may really be writing, debugging and explaining.
- Benchmarks are public, so models may have seen the questions in training.

So the lasting part is not one set of routes. It is a repeatable way to choose and check them.

## How it works
1. **Check the exam.** Every solution must pass its hidden tests and every broken program must fail.
2. **Collect answers** from every model to the same 30 prompts per task.
3. **Grade.** Code is run against hidden tests. Explanations are marked by a judge model that is not told who wrote them, and our code computes the score.
4. **Choose routes** using 20 prompts per task.
5. **Check** the chosen routes on the other 10 per task, against always using one strong model. The current routes stay unless the new ones pass.

A new model is a few lines in `config/exam.json`. Only its own answers are paid for. Tasks and presets were later split into a library: see 006.

## Comparing strategies
A strategy is a model choice for every prompt, plus what it costs to choose. Every model has already answered every prompt, so comparing strategies is a lookup. Labelling costs are included.

- **Labels** come from the preset's own task list, so a new task needs no code.
- **No budget:** recommend the cheapest strategy that is very unlikely to be more than 10 points worse than the best one.
- **With a budget:** the best quality that fits (see 006 for how, and for the quality setting). It is compared with the best single model that also fits.
- **What if:** `exam/whatif.py` answers for any mix of models and budget from a saved table of the choosing prompts only, so trying many situations never touches the unseen ones. A mix is swapped for another only if that one is better and cheaper. Ties go to the models that are best at their tasks.
- The strategy is picked on the choosing prompts. Only that one is then scored on the unseen prompts.

## Two wordings of every prompt
The author's review: the first prompts were too neat to test routing. So each one now has a messy version, based on reading WildBench's 149 one-message coding prompts. Of those, 36% start in lowercase, 2% mark their code as code, and 21% mention an error.

- **Messy is the main exam.** Neat is kept for comparison, with the same tests, to show how much each model loses when the prompt is messy.
- **The mess changes how something is said, not what is needed.** Every rule the hidden tests check should still be there, sometimes only as an example or an error message. A test checks that every function name and tested error appears. The other rules were checked by reading them against the tests.
- **It matters for labelling.** The same keyword rules get 85 of 90 neat prompts right, and 12 of 90 messy ones. Those keywords were written for the neat prompts, so this shows how easily such rules break, not how good keywords could be.

## Decisions
- **When a cheaper model wins:** its likely worst gap to the best model must be within 20 points. We add one imaginary prompt it gets wrong, because 20 equal results don't prove two models never differ. In practice it may miss about one more prompt in 20 than the best model, but not two. Otherwise the verdict is "can't tell" and the stronger model stays. The limit was 15 at first. A rehearsal with fake models showed that it refused a model scoring 98% against 100%.
- **Final check:** average at most 5 points lower, no task more than 10 points lower, and either cheaper or better.
- **The judge is a reference, not the truth.** It is one setting, so a hobbyist can use a cheap one and a company a strong one. The report shows how often it agrees with a person on 10 answers, and warns when it shares a maker with a model being tested.
- **First judge:** Gemini Helium with low thinking, much cheaper than GPT-6.3 Astra. It was picked because it shared no maker with the tested models. That stopped being true when Gemma 4 replaced DeepSeek R1. The judge does not supply the right answers: it marks each answer against a key point written beforehand.
- **Failures:** a model that fails three times on a prompt scores 0 for it. A busy provider never counts as a failure. A judge failure never becomes a score.
- **Running model-written code:** the macOS sandbox, with no files, network or other programs, and limits on time, memory and output. It proves itself against 8 escape attempts before each grading run. Apple calls the tool outdated, so a company should use throwaway containers.

## First run: the tech preset
A small demonstration, not a ranking of models.

| | Quality, choosing prompts | Cost per 1,000 |
|---|---|---|
| **Always DeepSeek V4.1 Flash (recommended)** | 99% | $0.17 |
| Qwen3 labels + exam routes | 99% | $0.20 |
| Always GPT-5 | 96% | $23.35 |
| Always Gemma 4 31B | 91% | $0.16 |
| Always Qwen3 | 78% | $0.33 |

On the 30 unseen prompts, Flash was at least as good as GPT-5 on every task, at $0.15 against $22.47 per 1,000. **For these tasks and models, routing is not needed.** The exam chose the same model for all three tasks.

What changed during the run:
- **DeepSeek R1 was dropped after the pilot.** Our 8,000-token limit cut off 5 of its 9 answers, and it took over two minutes per answer. That is a speed and cost decision, not proof that it can't code.
- **Free models were tried and gave no answers.** GLM 5.3 and Gemma 4 were both overloaded, so the paid Gemma 4 was used.
- **One prompt was reworded after seeing answers.** write-17 said "dont reorder my list", which could mean the list was already sorted. Every model was asked again as write-17b. Flash failed the old wording and passed the new one. It does not change the recommendation.
- **The judge's first pass was thrown away.** A third of its replies hit our length limit. All 120 answers were judged again with less thinking. On the 80 answers judged both ways, 87% of marks were the same, and scores were 7 points higher on average.
- **The labeller calls many explain prompts debug.** Qwen3 got every write and debug prompt right, but 17 of 30 explain prompts were labelled debug. "Why does this fail?" fits both. It costs nothing here, because both tasks use the same model.

## Limits
- 20 prompts can only show large differences, and 10 unseen prompts are a light check.
- The prompts, tests and key points were written by Claude and need the author's review. They are small, single-file Python problems, and the explanations cover a few other languages.
- The messy wording was written by an AI imitating people. It is shorter than real prompts (about 370 characters in the middle, against 870 in WildBench) and still states every rule the tests check, which real people often don't.
- WildBench (CC BY 4.0) has 1,024 real chat prompts in 11 categories, but puts all coding together and has no tests. It is used here for style, and is a good source for testing the labeller on real prompts. That is not done yet.
- Reusing the unseen prompts for each new model weakens them. The report counts the uses.
- Speed is recorded for each call but isn't used to choose yet.
- The gateway does not use these routes yet. It would first need to label prompts as write, debug or explain.
