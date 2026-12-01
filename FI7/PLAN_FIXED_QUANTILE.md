# F-I7 PLAN, stage 0: fixed-quantile (opportunity-standardised) trends against record curves (synthetic)

PRE-REGISTRATION written 2026-11-26 (about 03:30Z-04:00Z), BEFORE any run or any look at the data named below, [internal operations note redacted] Public data: none in this stage.

## 1. Claim under test
A "best so far" (record) curve bends from the release schedule alone (an earlier exploratory study of a second simulator found a median record-curve ratio of 0.59, a sign that follows the schedule, and a flip under heavy tails). The claim: scoring each period by a statistic whose number of opportunities is FIXED (the expected best of k = 2 models drawn without replacement from that period's models, an exact U-statistic) gives a trend whose curvature interval covers the true curvature under any schedule, while the record curve shows curvature that is not there or of the wrong sign.

## 2. Design (all fixed here)
T = 24 periods; score of a model in period t = 0.30 t + c t^2 + noise (t centred), c in {-0.015, 0, +0.015}; noise with variance 1 from {normal, Student t3, lognormal(0.75) centred}; models per period from {constant 16, growing 4 to 64 geometrically, front-loaded 64 to 4}: 27 cells, **20,000 replicates each** (`--reps 20000`), seed SeedSequence([20261126, 7, cell]). Four estimators of c by a quadratic least-squares fit over the 24 periods: **top2** (primary; HC3 interval, t quantile with 21 d.f.), per-period median (HC3), per-period maximum (HC3), and the **record** curve (running maximum; ordinary least-squares interval, the usual practice).

## 3. Bars
- **B1 level.** top2: in each of the 9 cells with c = 0, the interval excludes 0 in at most 7.5% of replicates.
- **B2 coverage.** top2: coverage of the true c at least 0.92 in all 18 normal and lognormal cells. **B2h** (reported, scope only): the same for the 9 t3 cells.
- **B3a false curvature.** Record curve: with c = 0, normal noise and a non-constant schedule (2 cells), its interval excludes 0 in at least 30% of replicates in both. **B3b reversal.** In at least one cell with c != 0 the record curve is significant with the WRONG sign in at least 25% of replicates, while top2 is significant with the wrong sign in at most 2.5% in every cell.
- **B4 power.** top2 significant with the right sign in at least 60% of replicates in every normal-noise cell with c != 0.

## 4. Verdict rule (applied by the hashed scorer, nothing by eye)
ESTIMATOR NOT VALID if B1 or B2 fails. NOTHING TO FIX if B3a fails (the record curve is not misleading in this world). GO to the real replays (NAS-Bench-201 and COCO leaderboard histories; new plan, [internal operations note redacted]) if B1, B2, B3a, B4 hold; B3b decides whether the word "reverse" may be used. VALID BUT WEAK if only B4 fails. B2h failing limits the claim to finite-kurtosis score distributions (F-I1's bar B1 already failed under heavy tails).

## 5. Predictions (so they can be wrong)
B1, B2 hold; B2h fails in at least one cell; B3a holds with the growing schedule convex and the front-loaded one concave; B3b holds for c = -0.015 under the growing schedule; B4 holds (expected power about 85%).

## 6. Runner, hashes, host
`fi7_run.py` sha256 e42fa61ce51cbaf9b435c2eadfbd63c98cc6b9a58cf526390a4ba2cb4c347d5f; `fi7_score.py` sha256 8c839b12c0d6b6fce9a90344d5a05d69e686e59b996f7ac0729c38fdd4e02f88. numpy only, Python 3.9+. [internal operations note redacted]
**Disclosure.** Before this file was committed: `selftest` was run on the run host (PASS: exact weights against brute force, exact recovery of a noise-free quadratic, schedules, unit variances), and a harness smoke at 50 replicates was run to check that the file is written with 27 cells and that the scorer exits 0; its numbers were deleted unread. No number from any cell has been seen.

## 7. Limits
A synthetic world with independent models and a common noise law inside a period. Real leaderboards have developer clusters (paper F: p moves from 0.006 to 0.09-0.11 after clustering) and selective release; those belong to the replay PLAN.


## AMENDMENT 1 (2026-11-26, written BEFORE any stage-0b run): stage 0b under growth-then-plateau calendars
**Why.** Stage 0's verdict NOTHING TO FIX (B3a failed by 0.4-4 points) stands as recorded. The exploratory reconciliation with the second simulator (RESULTS.md, last section) found that the verdict came from the schedule family: under a calendar that grows and then plateaus the record curve showed false curvature in 52-73% of replicates. That run was exploratory, used 15 periods and did not test the estimator. A registered stage 0b was owed before the real replays reopen. [internal operations note redacted]
**Runner.** `fi7_s0b.py` sha256 `ab505a2f1b37f4c2ded63ba14c0539d1ebfbe63ad0aefd18c3520929d8fabac9`; scorer `fi7_score0b.py` sha256 `d18431a417f1d3141d5e964172f3cc9262a31300d14a83a43b2d6f9f4920596b`. The runner imports the unchanged stage-0 runner `fi7_run.py` (e42fa61c...347d5f): same estimators, noise laws, fit and cell function. Only two things change: the schedule family and the seed (2026112602).
**Design.** T = 24. Schedules: constant 16 (control); plateau9 (4 to 64 geometrically over the first 9 periods, then 64); plateau16 (4 to 64 over the first 16 periods, then 64). Noise normal, t3, lognormal; c in (-0.015, 0, +0.015); 27 cells; 20,000 replicates.
**Bars (applied by the hashed scorer).** B1 level: top2 excludes zero in at most 7.5% of replicates at c = 0 in all 9 cells. B2 coverage: top2 at least 0.92 in the 18 normal and lognormal cells (B2h, t3, scope only). **B3a:** the record curve excludes zero in at least 30% of replicates at c = 0, normal noise, in BOTH plateau schedules. B3s (sign): in both, significantly concave at least twice as often as convex. B3c (calendar contrast): plateau9 at least 10 points above the constant schedule of the same run. B4 power: top2 at least 60% in the normal cells with c != 0.
**Verdict rule.** ESTIMATOR NOT VALID UNDER A PLATEAU CALENDAR if B1 or B2 fails (then F-I7 has no estimator for real leaderboards, whose calendars plateau). NOTHING TO FIX if B3a fails (then the exploratory 52-73% was the 15-period second-simulator calendar, not plateaus in general, and the replays stay closed). VALID BUT WEAK if B4 fails. Otherwise GO to a replay PLAN, labelled "calendar-driven, concave" only if B3c and B3s hold.
**Predictions.** B3a holds (plateau9 about 50-70%, plateau16 about 35-50%); B3s and B3c hold; B4 holds. B1 and B2 are the open question: the first periods have 4 entries, so top2 there is the mean of very few pairs and its variance is far from the later periods'. HC3 should hold the level; I give B1 75% and B2 85%.
**Declared.** B3a's direction is partly known from the exploratory run. The smoke (throwaway seed 99, 300 replicates) ran the scorer on a relabelled copy to test the code path; its output was seen (record false curvature plateau9 0.71, plateau16 0.48, constant 0.25; B1 and B2 false at 300 replicates, where the 7.5% bar is inside the noise of 9 cells). Those numbers are not a result and the registered run uses a different seed.
**Host and queue.** [internal operations note redacted]
