# 006: A task library, presets and a quality setting

**Date:** 2026-12-23

**Task library.** Tasks used to live inside one preset. Now each is a folder in `tasks/`, and a preset only lists tasks and how common each one is. Answers and marks are shared, and each task is frozen by its own first answer, so adding a task never disturbs the others. After the move, the software team's report was identical to the one from before it.

**New tasks.** Calculations, tables and company documents. Each has one right answer, so no judge is needed. Models are told to finish with an `ANSWER:` line. The check works out every calculated answer again. Some document questions have no answer in the documents, to see whether a model makes one up.

**Budget or quality.** A person can set either, or both:
- **Budget:** the best quality that fits.
- **Quality to give up:** the cheapest strategy within so many points of a chosen model. That model is only a yardstick, so it doesn't have to be allowed.
- **Both:** if nothing meets both, it says so and shows the nearest options.
- **Neither:** the cautious rule in 005.

This works from one curve: every plan that no other plan beats on both quality and cost. Labelling mistakes are already in the numbers. It replaced trying every plan, which grows too fast as tasks are added.

**For a real company.** The author's note: use the best model available as the judge, and build routes on the company's own prompts, not public or synthetic ones. We add: get permission, remove private details, prefer a judge from another maker, and check it against people.

**First run of the new tasks.** 360 answers, about 90 cents. DeepSeek V4.1 Flash was recommended for all three new presets and passed the unseen check each time, matching or beating GPT-5 for under 1% of the cost. It got every calculation, table and document question right, so these prompts are too easy to separate the best models.

Three questions were unfair, and were fixed for every model:
- tables-28 only accepted "Jan", not "January".
- documents-03 now accepts 29 days as well as 30, because the person got back the day before.
- documents-16 could mean that the reader is the release manager. It was reworded as documents-16b and every model was asked again.

**Limits**
- The quality setting uses average exam scores. With 20 prompts per task, a point or two can be luck.
- The new prompts were written by Claude, and the author has not reviewed them in detail.
- Documents are handed to the model. Finding the right document in a large collection is not tested.
