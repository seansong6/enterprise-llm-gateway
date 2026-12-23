# 005: The model exam

**Date:** 2026-12-23, written before any model took it.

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

A new model is a few lines in `preset.json`. Only its own answers are paid for. A preset is a folder: tasks, prompts, models, judge and rules.

## Comparing strategies
A strategy is a model choice for every prompt, plus what it costs to choose. Every model has already answered every prompt, so comparing strategies is a lookup. Labelling costs are included.

- **Labels** come from the preset's own task list, so a new task needs no code.
- **No budget:** recommend the cheapest strategy that is very unlikely to be more than 10 points worse than the best one.
- **With a budget:** the best quality that fits, found by checking every mix of models. It is compared with the best single model that also fits.
- The strategy is picked on the choosing prompts. Only that one is then scored on the unseen prompts.

## Decisions
- **When a cheaper model wins:** its likely worst gap to the best model must be within 20 points. We add one imaginary prompt it gets wrong, because 20 equal results don't prove two models never differ. In practice it may miss about one more prompt in 20 than the best model, but not two. Otherwise the verdict is "can't tell" and the stronger model stays. The limit was 15 at first. A rehearsal with fake models showed that it refused a model scoring 98% against 100%.
- **Final check:** average at most 5 points lower, no task more than 10 points lower, and either cheaper or better.
- **The judge is a reference, not the truth.** It is one setting, so a hobbyist can use a cheap one and a company a strong one. The report shows how often it agrees with a person on 10 answers, and warns when it shares a maker with a model being tested.
- **First judge:** Gemini Helium, at about a fifth of the price of GPT-6.3 Astra. It shares no maker with the four models being tested, which Astra does. The judge does not supply the right answers: it marks each answer against a key point written beforehand.
- **Failures:** a model that fails three times on a prompt scores 0 for it. A busy provider never counts as a failure. A judge failure never becomes a score.
- **Running model-written code:** the macOS sandbox, with no files, network or other programs, and limits on time, memory and output. It proves itself against 8 escape attempts before each grading run. Apple calls the tool outdated, so a company should use throwaway containers.

## Limits
- 20 prompts can only show large differences, and 10 unseen prompts are a light check.
- The prompts, tests and key points were written by Claude and need the author's review. They are small, single-file Python problems, and the explanations cover a few other languages.
- The prompts are neater than real ones. The author's review: people often paste code and ask "what does this do?" or "why isn't my code running?", without stating the rules it should follow. This exam gives every rule, because the hidden tests need them to be fair. So it measures coding skill, not how well a model works out what a vague request means. A second set should come from real prompts.
- Labelling looks too easy here. Free keywords get 85 of the 90 prompts right, because almost every prompt says "Write" or "Fix it". This set can't show which labeller is better.
- Real prompts that are already sorted exist. WildBench (CC BY 4.0) has 1,024 from real chats in 11 categories, each with a checklist. EditBench (Apache 2.0) has 540 real code-editing requests with tests. Moving to these was suggested by the author and is not done yet.
- Reusing the unseen prompts for each new model weakens them. The report counts the uses.
- Speed is recorded for each call but isn't used to choose yet.
- The gateway does not use these routes yet. It would first need to label prompts as write, debug or explain.
