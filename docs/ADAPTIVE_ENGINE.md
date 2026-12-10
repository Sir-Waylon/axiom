# Axiom Adaptive Engine (AAE) and the Honors content

## What changed
1. **Adaptive engine** (`source/engine3/adapt_core.js`, `adapt.js`, `adapt_ui.js`). Replaces how Apex picks questions, scores the placement check, and decides readiness.
2. **Honors geometry content** (`source/jur/`), aligned to the Jurgensen, Brown & King chapter sequence (14 chapters) and the Geometry Honors outline: two-column proofs, postulates and theorems, and Honors numeric problems, plus Algebra 2 and trigonometry questions.
3. **Tests**: `tests/adapt.test.mjs` (engine), `tests/e2e_adapt.mjs` (real app in Chromium), `tests/content_test.py` (content).

## How the engine decides (all constants are at the top of `adapt_core.js`)
- **Ability per topic**: θ (logit) with an uncertainty sd. P(correct) = guess + (1 − guess)·σ(θ − b), where b is the question difficulty and guess depends on the format (multiple choice 0.25, short answer about 0.01, and so on).
- **Accuracy**: each answer moves θ by a step that shrinks as sd shrinks. A hinted answer counts for half the evidence.
- **Time by question type**: each type (multiple choice, short answer, proof, match, …) has a prior time in seconds that scales with difficulty. It is blended with the student's own median after about 6 correct samples. Fast and correct earns a fluency bonus. Very fast and wrong is treated as a slip, not a gap.
- **Streaks**: 3 or more in a row adds momentum; 2 or more misses lowers the target. After a hot streak (5 or more) the target success rate drops to 0.68 (stretch).
- **Forgetting**: sd grows with days away, so old results count for less.
- **Mastery stages**: new → learning → practicing → fluent → mastered. "Mastered" needs a correct answer after a spaced gap.
- **Next question**: ranks every candidate on how close its P(correct) is to the target, plus due reviews, new items, weak topics, formats the student misses, and variety.
- **Placement check**: a staircase per topic (3 items for geometry, 1 or 2 for Algebra 1), scored by MAP over a θ grid. About 40 questions, about 20 minutes.
- **Readiness for Math Validation**: geometry topics count 1, Algebra 1 prerequisites 0.5. Ready when the weighted mean is at least 0.8, no topic is under 0.6, and none is unknown.

## How the content is made and checked
Nothing is typed in by hand without a check. Each generator computes an answer one way and re-derives it another way:
- Angle and length answers are re-measured from coordinates (`geo.py`, `gproofs2.py`).
- Logic uses two independent evaluators, an entailment check, and a rule-by-rule proof checker (`logic.py`).
- **Every line of every geometry proof is evaluated on hundreds of random concrete figures.** A line that is false in any figure fails the build. Lines that only exist inside an indirect proof (they depend on an assumption that no figure satisfies) are marked and cannot be tested this way; the tests report how many lines that is.
- Negative controls (`tests/content_test.py`): a non-isosceles figure, a non-parallelogram, a non-right triangle and wrong arcs must all be rejected.
- Distractor reasons in proof questions always come from a different family than the right reason (for example, a congruence rule is never offered against another congruence rule), so a distractor cannot also be correct.
- Statement-blank proof questions only hide rows whose reason is unique, so two blanks can never be swapped.

Rebuild: `python3 source/jur/build.py` (always starts from `source/apex-merged.base.json`), then `bash source/rebuild_app.sh`.

## Sources and scope
- Sequence and proof structure: Jurgensen, Brown & King chapter outline; the supplied Geometry Honors outline; CK-12 / LibreTexts "Reasoning and Proof"; Wikibooks Geometry; the supplied symbolic-logic slides (rules MP, HS, MT, DS, DN, CE, CA, DA, CD, TAUT, COMM, EQUIV, DM).
- The Jurgensen text itself was not available, so all lessons, wording and questions are original. Uploading the book would let the numbering and theorem names be cross-checked.
- Done: Chapters 1–3 lessons rebuilt; Chapter 2 logic unit; proof workshops and law lessons for Chapters 4–9 and 13; Honors practice for Chapters 4–14; Algebra 2 / trigonometry challenge lessons.
- Still to do: full lesson rewrites for Chapters 4–14 (the existing lessons stay, with the new workshops added beside them), constructions and loci problems, and more indirect and coordinate proofs.
