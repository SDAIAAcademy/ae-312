# Changes

## 2027.6.0 (2026-12-22)

- The subtitle of Day 3 no longer ends with "and the review": the review is drafted in the capstone's self-study notebook. Nothing else changed.

## 2027.5.0 (2026-12-20)

The course promises only what it has. No topic, data, calculation, outcome or answer changes.

- Removed: the supervised check on cost arithmetic and caching trade-offs, which had no paper. Its 20% of the marks goes to the other two parts in proportion: the capstone repository is now 75% (was 60%) and the live defence 25% (was 20%). The points inside the rubric are unchanged, and so is passing: 70% overall and at least 60% on the capstone rubric.
- Changed: the AI policy names Lab 1.1 and the live defence as the places without AI assistance. Lab 1.1 and three trainer notes no longer refer to the check.

## 2027.4.1 (2026-12-20)

Corrections after a check of every figure against the lab runs. No key, data or code that computes changed.

- Fixed: Day 1, `rate-limit-or-budget`: with the rate limit the loop was slowed 3 hours 23 minutes before the budget ran out (12:49 to 16:12), not 2 hours 46.
- Fixed: Day 3, `the-month-on-batch`: of the 546 failed attempts, 260 timed out and were billed (SAR 10); the others were errors, which cost nothing.
- Fixed: Day 3, notes of `the-floor-in-production`, and Lab 3.3: configuration B was exactly on the offline floor in Arabic (45 of 50), not one task above it.
- Fixed: Day 2, `how-a-prefix-cache-matches`: the steps of 128 tokens and the 5 minutes hold for some models, not for every one; the notes give the provider's current rules, with their date. Notes of `router-results`: the chosen policy gives up about half of the possible saving.
- Fixed: notes of `keys-and-tags` (the gateway's documentation is not consistent on spend by tag) and of `break-even` (what the FinOps guidance says about low utilisation).
- Fixed: Lab 1.1: the input side is about 90% of the request's cost, and the instructions and policy text are more than 6,000 tokens. Lab 3.4, checkpoint 2: nine peaks of about a quarter of an instance, so that adding the peaks gives four instances and the shared peak three.
- Fixed: the cost-review notebook: the router's check misses 2 wrong answers in the 48 it keeps; configuration B doubles what billing operations spends on people.
- Fixed: the trainer's answer key: step numbers for Labs 1.1, 1.4 and 2.1, the length of the looping sessions (30 to 74 steps), and the scope of the rate limit.
- Fixed: practice question `q-semantic-05`, explanation: at most about 960 old answers after a price change, not 2,400.
- Changed: the questions of `q-batch-02`, `q-stream-02` and `q-agent-02` are more exact, so that only the key can be defended.

## 2027.4.0 (2026-12-20)

Pacing revision: the course now stands on its own, names each term only after the problem it solves, and reveals its points step by step.

- Added: two slides on Day 1, `course-map` (the week on one page) and `course-assumes` (what the course expects you to know). Every other slide keeps its id, its outcome and its place.
- Changed: each term is defined once, on the slide where it is first needed (60 entries, listed in `course.json` under `terms`). Earlier slides, checkpoints and practice items no longer use a term before its definition.
- Changed: content slides reveal their points in steps, five at most, and the notes say what each press shows and what to ask first. Headings, labels and colours that gave the answer away are now neutral.
- Changed: no slide or note sends the trainer to another course to explain something; other courses are named only as places to go deeper. The pointer to an archived course on `placement-before-price` now names FN-106.
- Changed: lab and step numbers moved from the slide kickers to the notes; details moved from the slides of Days 2 and 3 to the notes.
- Fixed: the rule for setting budget levels on Day 1 is now a starting rule, and the notes say where the call-summary job departs from it.
- Fixed: the live check of Lab 2.1 is step 5 in the setup check and the labs' README, as in the lab itself. The notes of Day 3 describe the last lab as it is now.
- Fixed: the condition for hosting the call-summary job again is the break-even against the small tier, in-Kingdom: about a million summaries a month, forty times today's volume (slide `when-to-host-anyway` and one line of the cost-review notebook). It was the break-even against the medium tier.
- Changed: wording of one sentence in Lab 3.4, of one checkpoint question (`check-break-even`), and of three practice items (`q-agent-03`, `q-agent-04`, `q-stream-02`). No key, data or code that computes changed, and no figure apart from the hosting condition above.

## 2027.3.0 (2026-12-14)

- Changed: the case organisation and its systems are now described instead of named (a regional mobile and fibre operator; the gateway, the care assistant, the call-summary job, the dispute agent); places in the data are generic locations; app keys `assistant`, `call-summary`, `billing-agent`; `labs/telecom.py` and `labs/gateway.py` replace the old helper modules; variables `AE312_*`; data regenerated with the same seed; Lab 2.4 figures updated from the rerun (scoped 0.95: 25.4% hits, 0.3% wrong, about SAR 231 a month).
- Replaced: day 3, session 4 "The cost review" with "Many small models: placement and pools". Removed slides `two-readers`, `seven-candidates`, `savings-do-not-add`, `energy-beside-cost`, `anatomy-of-the-review`, `the-capstone` and `check-review`. Added `twelve-small-models`, `requirement-first`, `peak-of-the-sum`, `one-accelerator-pool`, `what-a-pool-can-break`, `base-and-peak`, `four-placements`, the checkpoint `check-placement`, and `the-review-ahead`, which points to the capstone's self-study notebook.
- Added: Lab 3.4 `D3_4_placement.ipynb`, twelve small models placed by latency objective, pooled at the peak of the sum and bought as a reserved base with an on-demand peak, with its solution, references and new data in `labs/data/hosting/` (generated with the course seed).
- Moved: the old Lab 3.4, the two-page cost review, to the guided self-study notebook `C_cost_review.ipynb` before capstone day. Its reference results are renamed `c_review_*`.
- Added: Lab 2.1 step 4, two shorter prompts retested in both languages (new data `eval/outputs_trimmed.jsonl` and `eval/trimmed_prompts.json`); the live rerun is now step 5. Lab 2.2 judges the router on the traffic it keeps on the cheap tier. Lab 2.3 adds time to first token and total time; `data/prices.json` gains a decode time per output token for the synthetic latency model.
- Added: slides `trim-then-retest`, `what-to-trim`, `judge-the-routed-traffic`, `first-token-or-last` and `which-time-to-promise` (day 2); `stale-answers` now shows invalidation by version.
- Changed: LO5 now covers placing serving capacity on processors, accelerators and shared pools; day 3 is "Host, place and buy"; session outcomes of day 2 sessions 1 to 3 updated.
- Changed: slide text cut on all three days to bring each day into the pace band; details moved to the notes.
- Added: 18 exam-style practice questions (`q-cost-04`, `q-agent-04`, `q-showback-04`, `q-budget-04`, `q-trim-01`, `q-trim-02`, `q-route-04`, `q-route-05`, `q-prefix-04`, `q-stream-01`, `q-stream-02`, `q-semantic-05`, `q-host-05`, `q-batch-04`, `q-outcome-04`, `q-place-01` to `q-place-03`). Every existing question lengthened to exam style with four options; `q-semantic-04` says "(Choose TWO.)".
- Fixed (review): the synthetic prices and benchmark of day 3 are labelled on the slide itself (`a-node-bills-hours`, `requirement-first`, `base-and-peak`); the notes of `base-and-peak` say how they compare with a public price list.
- Fixed (review): the README's outcome LO5 follows course.json (placement of small models).

## 2027.2.0 (2026-11-24)

- Added: `commit-or-on-demand` and `commitment-break-even` (day 3, session 1): when committed capacity costs less than on-demand hours, with the break-even calculation, on a parallel example.
- Added: a continuation of the Lab 3.1 stretch, reserved or by the hour for the operator's node, with its reference solution and check.
- Added: practice question `q-host-04` on committed capacity against on-demand hours.
- Added: `labs/_tools/commitment_examples.py`, which computes the figures of the new slides and question.
- Notes: `when-to-host-anyway` tightened.
