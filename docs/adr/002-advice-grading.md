# 002: Grading advice answers

**Status:** method accepted by the author; weights are drafts awaiting review. **Date:** 2026-12-22

**Context.** Advice has no answer key, and what matters depends on the question.

**Decision.** An LLM judge marks each checklist item good, mediocre or fail, with quoted evidence. A fail costs three times as much as a mediocre mark (author wanted full failures punished harder; the exact ratio is a draft). Each question has its own weights (0-3) and one specific check, frozen before any answer is collected. Code computes the score.

**Alternatives.** Equal weights (ignores context); one overall LLM score (hard to explain, tends to favour long answers); people grade everything (most trustworthy, slowest).

**Safeguards.** The judge is not told which model wrote an answer and is not one of the compared models. The author grades about 10 of the 30 answers before seeing the judge's marks.

**Open.** Judge model, how much agreement is enough, and the spending limit.

**Revisit when** the author and the judge disagree often.

## What the first hand grading showed (2026-12-23)

- Graded 6 answers (2 questions x 3 models), cut from 12 because reading took too long. Cut before any model names were revealed.
- The "downside" check was ambiguous: downside of the idea being asked about, or of the answer's own recommendation? One mark (advice-04, answer B) was corrected from fail to good, before the reveal, so all three answers used the first meaning. The original mark is kept in the results file.
- "What would change the recommendation" barely applies when advice has a near-factual answer, such as yellow text on white.
- Next version: ask for the main downside "of what it recommends", and set checks that do not apply to weight 0 before reading answers. This round keeps the original wording and weights.
