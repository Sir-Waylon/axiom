# Axiom changelog

Versioning (set by the owner): start at **35.0**. A major update is a whole number (35 → 36). A minor update is a decimal (35.0 → 35.1).
Rule: every prompt ends with a commit and a push, and gets an entry here. The entries for 35.0 to 36.0 were written afterwards from the work log, because those prompts all landed in one commit (`88c7e31`). From 36.1 on, each prompt gets its own commit and tag.

## 37.8 — Math calculator and the known limits (prompt 15)
Prompt: fix all known limits, and add a new calculator with MathLive, KaTeX and a draggable script (or Desmos).
- **Math calculator:** new toolbar button next to the keypad calculator. Type or tap fractions, roots, powers, trig, logs, absolute value, nth roots and log with a base; results are drawn with KaTeX, with an exact fraction when there is one. The panel drags by its title bar, moves with the arrow keys from the grip button, stays on screen, remembers where you left it, and closes with Escape. DEG/RAD is shared with the keypad calculator. Evaluation does not use `eval`: the LaTeX is converted to plain text and passed to the same safe parser as the keypad calculator. Shown only where the question allows a calculator.
- **Why not Desmos:** it would need a third-party script and a looser Content-Security-Policy on a site used by a child. MathLive (MIT) and KaTeX (MIT) are served from this site, so the policy is unchanged. They load only when the button is first used (MathLive about 840 KB, nothing added to first load).
- **Shared evaluator fixes:** `sec`, `csc`, `cot`; `sin(180)` and `cos(90)` now give exactly 0; `tan(90)` is an error instead of a huge number.
- **Mistake tags:** 1,074 of 1,271 multiple-choice questions now name the mistake behind their wrong answers (was 742); 2,931 of 3,813 wrong options (was 2,090). New families: converse/inverse/contrapositive, other-theorem, discriminant, triangle classification and inequality, midpoint, translation, circle equations, radians, trig ratios, connectives, and more. 197 questions are still untagged (a miss counts as conceptual).
- **Hints:** the generic second hint is gone for all but 6 of 8,025 questions. Multiple choice crosses out one wrong option, multi-select names one wrong option, matching shows one pair, ordering names the first step, numeric answers give sign and size, text answers give word count and first letter. A test checks that none leaks the answer.
- **Course list:** every unit shows its track badge.
- **Not done:** the question bank is still one pack (splitting per track would change how the app boots; no speed gain was measured). One end-to-end test failed once earlier and has passed 30+ runs since; its cause was never found.
- Tests: all suites pass, plus `tests/calc.mjs` (conversion against known values, bad input, drag, keypad, focus, 390 px layout, no CSP refusals).

## 37.7 — One class, three tracks (prompt 14)
Prompt: build multi-track support (Geometry, Algebra 2, Trig) in one class with the hardcoded adaptive, question, explanation, UI and performance rules.
Audit gaps found first: no track or prerequisite metadata and no bridges; no per-question hints or hint UI; misses not classified or scheduled by cause; distractors not tied to named mistakes and no trap or close-versus-wrong feedback; whole state written to storage on every answer and reference tools not lazy.
- **Metadata:** every topic, unit, lesson and question carries `track` and `prerequisites[]` (`source/jur/curriculum.py`, acyclic and checked at build). Question copies equal to their topic's are rebuilt at boot, so the shipped pack stays lean.
- **Bridges:** six bridge nodes with a lesson each at the start of the unit they lead into: right triangles to the unit circle, unit circle to sine waves, coordinates to transformations, transformations to function shifts, distance formula to circles, right triangles to the laws of sines and cosines. 53 new questions, all answers computed in code, mixing direct solve, spot-the-error, which-method and picture-to-equation. Every wrong option is one distinct named mistake; two hints, a "Watch out for" line and a "Why" on every step.
- **Lesson flow for all lessons:** goal line and prerequisite check, then learn, worked example, guided practice, mastery check.
- **Hints:** two progressive hints for all 8,025 questions (authored for the new ones; for older ones the study card, then the first solution step with any result cut off). A test checks that no hint contains the answer. Drawer plus `H` key.
- **Error reasons and review:** each miss is classified as conceptual, reading or execution (from the named distractor, sign/unit/near-miss numbers, and answer speed), shown as Close or Needs review with a next step, logged in `S.err`, and scheduled 2, 3 or 4 days out by cause, then 7 days, then cleared after two good reviews. Review queue card on Today lists weak skills.
- **Interleaving:** 20-30% of topic practice comes from earlier skills it builds on.
- **UI:** track badges, collapsible Hints and Reference drawers (formula sheet per track, unit circle with all 16 special angles), `H` for hints, digits 1-9 pick a choice, Enter checks or continues. `**pivot word**` bold supported in explanations, and cards can carry an SVG.
- **Performance:** the reference tools are a separate lazily loaded file; saves are batched (700 ms, flushed on leaving) instead of one write per answer. Local audit unchanged (first paint 124 ms).
- **Fix:** two lessons in the triangles unit shared the id `tri-H2`, so finishing one marked both done. The second is now `tri-H2b`.
- Older multiple-choice questions: 742 of 1,271 now have tagged distractors (mostly the coarse "confused with a similar reason"); the other 529 are untagged, so a miss on them counts as a conceptual miss. Not done: per-track splitting of the question bank, and track badges on the Course list.
- Tests: new `tests/multitrack.mjs` (metadata, bridges, hints on every question, classification, 2-7 day schedule, interleave ratio, lesson flow, drawers, shortcuts, saves) and extra content checks; all older suites pass.

## 37.6 — Same-type mastery loop (prompt 13)
Prompt: ask the same question type again and again when it is wrong, to make sure of real mastery.
- A miss now schedules fresh questions of the same topic, type and family a few steps later, until two in a row are right. A second miss switches to easier siblings. After five failed tries the loop pauses for that session and stays open, so later sessions start with that skill (`S.ax.loop`). Mock tests and the placement check are exempt.
- Fixed while testing: questions shown as other widgets (type `tune`) were not matched; the loop now uses the pack's own question type.
- Test: `tests/mastery_loop.mjs`.

## 37.5 — Landing page fixes and a Reasons toolkit for proofs (prompt 12)
Prompt: fix the landing page and add lessons for the proof-reason questions.
- Landing page: the two style files are now one (`site.css`), so one fewer file blocks the first paint; `cs.js` is deferred; the Back and Next buttons no longer carry a label that differs from their visible text. Lighthouse (mobile, local): Performance 99, Accessibility 100, Best Practices 96, SEO 100, CLS 0, TBT 0 ms. The only console error left is `/api/me` 404 on the static test server, which the live Worker answers.
- Reasons toolkit: the student missed many "what is the reason for this line?" questions because no lesson taught the reasons. Every reason used in the 185 proofs (65 of them) now has a short card: what it says in plain words and when to reach for it, plus a check question built from a real proof line. Lessons `{topic}-R1…` in all 15 proof topics, placed before the proof workshops, so the mission teaches them first. "Given" is taught on the first card.
- 116 new check questions (reasons use distractors from a different family, so a wrong option can never also be right). Existing question ids unchanged.
- Tests: content (22 checks, incl. every reason has a card, none repeated, toolkit before workshops), engine, end-to-end, teach-first, cross-device and landing all pass.

## 37.4 — Teach before testing (prompt 11)
Prompt: make sure the engine actually teaches the topics beforehand.
- Finding: the student answered questions in topics he had never been taught (functions, trig graphs, conics and more). Mixed practice, the speed round, spaced review and the daily mission's warm-up and stretch drew from every topic, and the only guard was a short "new topic" popup that could be skipped.
- New rule in the engine (`adapt.js`): a topic counts as taught when a lesson in it is finished, the placement check showed he knows it, or he has already shown mastery (8+ answers at 75%+). Otherwise:
  - the question picker, mixed practice, the speed round and spaced review hold back its questions;
  - tapping Practice on an untaught topic (or general practice with nothing taught yet) opens that topic's lesson first, with teaching cards, a worked example and a try;
  - the daily mission already teaches the next lesson, and now only warms up and reviews on taught topics.
- The skippable "new topic" popup no longer appears for taught topics.
- Mock tests, unit tests and the placement check are unchanged on purpose, because they are assessments.
- Existing progress is kept. Topics he has already learned or mastered stay open; the rest start with a lesson.
- New test `tests/teach_first.mjs` (13 checks). All other tests still pass.

## 37.3 — Question bank adapted to real results (prompt 10)
Prompt: view the results and adapt the question bank (only the owner's son and a few consenting friends use the site).
- Read-only look at the live progress data: 3 accounts, one Apex save with 131 answers (66% correct). Only aggregate, per-topic numbers were used.
- Finding 1: weak topics were trig graphs, right triangles and the unit circle, laws of sines/cosines, conics, sequences and solids. They had few or no level-1 questions (trig graphs had none), so a miss had nothing gentler to fall back on.
- Finding 2: about half of the 33 misses were "give the reason for this proof step" items, the hardest new format, plus matching and "find the mistake".
- Added 151 verified level-1 on-ramp questions (`source/jur/onramp.py`) for trig graphs (30), unit circle/right-triangle ratios (23), right triangles (21), sequences (21), solids (20), conics (19) and laws of sines/cosines/vectors (17). Each answer is computed two ways in code. Existing question ids are unchanged (0 changed, 0 removed), so progress is kept.
- Pack is now 7,663 questions. The adaptive engine will pick the new easy ones when a topic estimate is low.
- Caveat: one student and 131 answers is too little to be statistical, so only the clear gaps were acted on. Re-check after more practice.
- Tests: content 17, engine 19, end-to-end 10, cross-device 7, landing page all pass.

## 37.2 — Simple landing-page questions (prompt 9)
Prompt: the repo is already connected; fix the landing page so the questions are simple, not wordy, maybe playing with triangle angles.
- Replaced the 19 long sample cards (proofs, orbit and transformer questions) with 9 short ones plus the sign-up card.
- New "Angles of a triangle" card: two sliders, the third angle and the sum update live, then one question.
- Short number questions for Apex (third angle, straight line, 3-4-5 triangle, 2x + 6 = 14) and Quanta (speed, Ohm's law, current, force); Ohm's-law slider card kept with a simpler question.
- Every answer is checked in code before it goes in the page; `tests/landing.mjs` clicks through all cards on iPad, phone and desktop sizes.
- Cards no longer stretch to the tallest card, so short cards have no big empty gap.
- Merged to `main` and pushed (the Cloudflare Worker builds from `main`).

## 37.1 — Cross-browser and device checks (prompt 8)
Prompt: keep the animations (professional look); make sure it runs fast and bug-free on every OS and browser.
- Animations kept as they were (only the earlier easing cleanup from 37.0 remains).
- `tests/cross.mjs`: emulated iPad Pro, iPhone, Pixel, Windows and Mac user agents, reduced motion and dark mode, with the service worker on and an offline reload. All 7 pass, no console errors, no horizontal overflow.
- Built JS and CSS lint cleanly for Safari 13, Firefox 78, Chrome 80 and Edge 88 (syntax check).
- Added plain-colour shadow fallbacks before `color-mix()` on buttons for older Safari.
- Limit: only Chromium is installed here and Firefox/WebKit downloads are blocked, so real Firefox and Safari runs still need a manual check.
- Tests: adapt 19, content 17, e2e 10 pass. Pushed to the branch, not deployed.

## 37.0 — Performance and UI polish (prompt 7) — MAJOR
Prompt: push, then make the site as fast as possible with performance audits while keeping integrity; polish UI.
- Audit tooling: `tests/perf.mjs` (Chromium, 4x CPU slowdown, brotli static server, median of runs, hottest functions) and `tests/serve.mjs`.
- Pack trimmed: dropped the unused `tier` field and the `w` field when it equals the last solution step (restored at boot in `core.js`). About 45 KB brotli less, same data.
- First paint: the page now shows a designed loading skeleton (`#boot`, removed when the app mounts), preloads the two main fonts, adds a meta description, and loads scripts with `defer`. First paint went from about 580 ms to about 140-150 ms (4x CPU slowdown, local).
- Service worker: hashed assets and fonts are served cache-first with no background refetch (they are immutable). Navigations stay network-first. Cache name bumps with each build.
- `_headers`: caching for katex (30 days) and icons (7 days).
- UI: removed `transition:all`, replaced non-rulebook easings in transitions with `cubic-bezier(.16,1,.3,1)`, loading skeleton follows the 8pt grid and reduced-motion rules.
- Tried and reverted: embedding the pack as a `JSON.parse` string (no faster, doubled heap), and JS minification (file got larger or only 5% smaller after brotli).
- Measured (median, local): usable ~685-720 ms (unchanged, parse-bound), long task 233 ms to ~160-200 ms, TBT 183 ms to ~115-150 ms (runs are noisy). Heap unchanged at 15.4 MB.
- Tests: adapt 19, content 17, e2e 10 all pass.
- Not done yet: landing page render-blocking CSS/JS, further CSS audit of the bounce easings in `roster.css`. Tag pushes (`v36.1`, `v37.0`) are blocked by the environment proxy, so versions live in this file.
- Pushed to branch `adaptive-honors-geometry`. Not deployed.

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
