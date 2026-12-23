# Task benchmark and labelling

This page covers the questions behind Study 2, how requests are labelled, and how answers are graded. The [report](https://seansong6.github.io/enterprise-llm-gateway/#report) covers the results.

## Request path

1. **Label.** A small model reads the request and names its task.
2. **Route.** A lookup table maps that task to a model the company allows.
3. **Answer.** The chosen model gets the original request.

Routing can fail at each step: a wrong label, a poor choice of model, or a wrong answer. The benchmark records all three, so a routing score includes the cost of labelling mistakes.

## Task labels

There are six labels. The labeller sees these definitions word for word.

| Label | The person... | Graded by |
|---|---|---|
| Write | wants new code written from a description | Hidden tests |
| Debug | has code that does the wrong thing and wants it fixed | Hidden tests |
| Explain | has code and wants to understand it, not change it | Judge model |
| Calculate | wants a number worked out from engineering or science values | Exact answer |
| Tables | wants something counted, added up or looked up in a table of data they give | Exact answer |
| Documents | asks a question that company documents they give should answer | Exact answer |

A request that fits none of them is labelled "unsure" and goes to GPT-5, or to the best allowed model if GPT-5 isn't allowed. Each team uses only the labels for its own tasks.

## Questions

Each task has 30 questions: 20 for choosing a plan and 10 held back for checking it. All of them are synthetic. They are worded informally, because tidy prompts made labelling look easier than it is. These examples are quoted as written.

| Task | Example question | Expected answer |
|---|---|---|
| Write | need a python function parse_duration(text) that takes stuff like 1h30m or 45s or 2d4h and gives me back total seconds as an int. | Passes 13 hidden checks |
| Debug | Tags are leaking between my articles!! I make one article, then another one with no tags and it already has "new" in it twice. | Passes the hidden tests |
| Explain | i only changed the first row. why did both change | Both rows are the same list object |
| Calculate | pump has to move 45 m3/h of water up a total head of 32 m. pump efficiency 68%. how many kW at the shaft? use 1000 kg/m3 and 9.81 | 5.77, within 1% |
| Tables | how much did the west region order in total (all statuses, money not pieces). someone typed west in different ways, its all the same region | 7315 |
| Documents | can i claim wifi on the plane | Not stated |

### Table questions

The table questions use six made-up data sets, with five questions on each. The data is pasted into the prompt as CSV text, so reading Excel files is not tested.

| Data set | Columns | Example question |
|---|---|---|
| Orders | order, date, customer, region, product, qty, unit_price, status | how many chairs were ordered in october, dont count refunded ones |
| Expenses | name, team, date, category, amount, approved | total of approved expenses please. blank means nobody looked at it yet so thats not approved |
| Stock | sku, item, in_stock, reorder_at, supplier, unit_cost | how many items do i need to reorder? thats when in_stock is at or below reorder_at |
| Support tickets | ticket, opened, closed, priority, agent, rating | How many closed tickets took longer than 3 days |
| Timesheets | person, project, mon, tue, wed, thu, fri | how many people logged more than 8 hours on wednesday, all their projects added up |
| Monthly sales | month, north, south, online, target | in how many months did we hit the target? total of the 3 channels, equal counts as hit |

The difficulty comes from the data: inconsistent spelling, blank cells, inclusive limits, and totals that need several rows per person.

### Document questions

Each document question comes with four short company documents. Some are out of date, and some are irrelevant. Five of the 30 questions have no answer in the documents, which tests whether a model makes one up.

The full sets, with answers and tests, are in the [tasks folder](https://github.com/seansong6/enterprise-llm-gateway/tree/main/tasks).

## Labeller

### Choice of model

The labeller is Qwen3 (235B). It runs on every request, so it has to be cheap. It was the cheapest of the three models in Study 1, and labelling costs $0.03 to $0.06 per 1,000 prompts. It was compared with free keyword rules but not with other models, so a smaller model might do as well.

### Instructions

The labeller gets the definitions for the team's own tasks and is told to reply with the label only. If two labels fit, it picks the main thing the person needs. It sees the first 4,000 characters of the person's own words and data. It does not see the answer-format instruction added for grading, because that would give the task away.

### Accuracy

| Team | Keyword rules | Qwen3 |
|---|---|---|
| Software team | 13% | 81% |
| Tech company | 33% | 83% |
| Business team | 73% | 95% |
| Engineering firm | 86% | 90% |

Accuracy also depends on how many tasks the labeller must choose between. Given all six at once, Qwen3 labelled 81% correctly, but only 15 of 30 document questions. With just tables and documents to choose from, it labelled 95% correctly. A team should therefore give the labeller only the tasks it uses. The [planner](https://seansong6.github.io/enterprise-llm-gateway/#plan) uses the shortest tested list that covers the chosen tasks.

Keyword rules labelled 85 of 90 tidy coding prompts correctly, but only 12 of 90 after the same prompts were reworded informally. They were written for the tidy versions, so this shows how easily such rules break, not the best they could do.

All of Qwen3's errors for the software team were explain prompts labelled debug, 17 out of 30. "Why does this fail?" fits both. The mistake only matters when the two tasks go to different models.

In Study 1, a cleaner rewrite of the labelling instructions cut correct code labels from 97% to 28%. It had dropped a phrase about programming puzzles, which describes most of that benchmark's code questions. The original wording was kept.

## Grading

- **Hidden tests.** Code runs in a sandbox with no files or network, and with time and memory limits. It scores 1 if every test passes and 0 otherwise.
- **Exact answer.** The model ends with a line starting "ANSWER:". The checker compares that line with the expected value, with a small tolerance for rounding.
- **Judge model.** Gemini Helium marks each explanation against a key point written beforehand, without knowing which model wrote it. It marks five items as good, mediocre or fail. Code then computes the score.

A judge is used only for explanations, because they have no single correct wording and can't be run as code. Gemini Helium was chosen because it costs much less than GPT-6.3 Astra, and because at first it shared no maker with the tested models. That changed when Gemma 4, also made by Google, was added.

| Judge item | Weight |
|---|---|
| Everything it says about the code is true | 3 |
| It gets the key point across | 3 |
| It answers the question near the start | 2 |
| It points to the actual lines or values | 1 |
| A new teammate could follow it | 1 |

A good mark earns the full weight and a mediocre mark earns half. A fail subtracts half, so a wrong statement costs more than a vague one.

## Scores

A score is the average share of marks earned, from 0 to 100%. One point is one percentage point. A team's score weights each task by how common it is for that team.

With 20 questions per task, one wrong answer moves that task by 5 points. For the software team, it moves the overall score by about 1.7 points. "Within 5 points of GPT-5" therefore means about three more wrong answers in 60.

| Task | GPT-5 | Gemma 4 | Qwen3 |
|---|---|---|---|
| Write | 95% | 90% | 60% |
| Debug | 95% | 90% | 80% |
| Explain | 98% | 94% | 94% |
| Calculate | 100% | 95% | 90% |
| Tables | 95% | 85% | 90% |
| Documents | 100% | 100% | 85% |

## Use in practice

GPT-5 is the baseline because it was the strongest of the Study 1 models. For real use, compare against a stronger current model such as GPT-6.3 Astra. A weaker baseline makes the cheaper options look closer to the best available than they are.

## Corrections during the benchmark

- **Length limit.** A 37-cent pilot showed one model failing most code questions. The 8,000-token limit was cutting off its answers, so it was dropped.
- **Judge length limit.** A third of the judge's first replies were cut off. All 120 were discarded and marked again.
- **Ambiguous questions.** Two questions could be read two ways, and were reworded and asked again for every model. Two answer keys were too strict, and now accept "January" as well as "Jan", and 29 days as well as 30.
- **Failed calls.** In Study 1, 96 of 310 labelling calls were refused by the provider and counted as "unsure". Failed calls are now retried and recorded separately.
