# Axiom changelog

Versioning (set by the owner): start at **35.0**. A major update is a whole number (35 → 36). A minor update is a decimal (35.0 → 35.1).
Rule: every prompt ends with a commit and a push, and gets an entry here. The entries for 35.0 to 36.0 were written afterwards from the work log, because those prompts all landed in one commit (`88c7e31`). From 36.1 on, each prompt gets its own commit and tag.

## 36.1 — Process and planning (prompt 6)
- Added this changelog and `docs/ROADMAP.md` (outline of the later work).
- Set the rule: push after every prompt, one entry per prompt, version names as above.
- No app code changed.

## 36.0 — Honors proofs, laws, Algebra 2 / Trig (prompt 5) — MAJOR
Prompt: continue; focus on two-column proofs and the laws; keep Geometry Honors difficulty; use the attached Jurgensen syllabus; add Algebra 2 and trigonometry.
- Read the 15-page Geometry Honors outline and used it as the scope for all 14 chapters.
- 32 two-column proofs (`gproofs.py`, `gproofs2.py`); every line is evaluated on random concrete figures, and wrong figures are rejected.
- Proof question generator (`proofq.py`): fill in reasons, fill in statements, pick the reason for a line, pick the plan. Distractor reasons come from a different family than the right one. Statement blanks only hide rows with a unique reason.
- Laws and theorems (`laws.py`): about 190 name/statement questions and match sets, one law lesson per chapter.
- Honors numeric problems for triangles, quadrilaterals, similarity, right triangles and trig, circles, area, solids, coordinates, transformations (`nums_a.py`, `nums_b.py`), each re-derived a second way.
- Algebra 2 / trig set (`a2t.py`): quadratics and complex numbers, polynomials, logs and exponentials, sequences, unit circle, radians, laws of sines and cosines.
- New lessons appended next to the existing ones: Proof workshop, Laws and theorems, Honors practice or Honors challenge.
- Pack merge (`build.py`): 1,226 new questions (pack total 7,512), 185 proofs, deduplicated and validated. Deterministic build.
- Tests: `tests/content_test.py` (17 checks). End-to-end ranking test made statistically robust. All tests pass.
- Pushed to branch `adaptive-honors-geometry` (commit `88c7e31`). Not deployed.

## 35.3 — Chapters 1 and 3, geometry proofs, pack merge (prompt 4)
Prompt: continue; if the book can't be found, use similar content, especially proofs.
- Chapter 1 generators (points, lines, planes, segments, angles) and Chapter 3 generators (parallel lines, transversals, triangle and polygon angle sums), each answer re-measured from coordinates (`ch1.py`, `ch3.py`, `geo.py`).
- First 7 geometry proofs and the first pack merge.

## 35.2 — Textbook search (prompt 3)
Prompt: find a copy of Jurgensen and use it instead of Big Ideas.
- Found that the attached Geo.zip was Big Ideas Math, not Jurgensen. The Jurgensen text is not freely available, so I used its published 14-chapter sequence plus open references (CK-12/LibreTexts, Wikibooks) and wrote original content.

## 35.1 — Design rules and logic unit (prompt 2)
Prompt: design rulebook and the symbolic logic slides attached.
- Readiness card styled to the rulebook (8pt spacing, tonal surface, transform-only motion, reduced-motion support, text label so color is never the only signal).
- Chapter 2 symbolic logic unit built from the slides (`logic.py`, `ch2.py`): 175 questions, 21 verified proofs, 13 rules, notation as on the slides.

## 35.0 — Adaptive engine (prompt 1) — MAJOR
Prompt: make the Axiom lessons adaptive using diagnostic scores, time by question type, accuracy and streaks; personalize for middle schoolers; follow the design rules; check all answers in code.
- Reviewed the Cloudflare worker and the repo; made the build reproducible (`source/rebuild_app.sh`, byte-identical to the deployed files before any change).
- Axiom Adaptive Engine: ability per topic, per-type timing, streaks, forgetting, mastery stages, staircase placement, Math Validation readiness (`adapt_core.js`, `adapt.js`, `adapt_ui.js`).
- Tests: 19 engine tests and a Chromium end-to-end test.
