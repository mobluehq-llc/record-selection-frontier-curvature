# F-I1 RESULTS (run 2026-11-25; EXPLORATORY; scored against FI1/PLAN.md)
Run: `run_fi1.py` sha256 `9cca4a65...3e4`, 4 niced workers, OMP_NUM_THREADS=1, 5.9 s wall. Data: `fi1_results.json`; amendment A1 `fi1_median.json` (`run_fi1_median.py`, sha `d32aaffb...3b3`). 20,000 histories per cell, 24 series x 3 scenarios x {null, planted rr=2}.

**G0 passed** (all 24 series match arm1 n, r, sigma to 1e-6). **B3 passed**: S0 null reproduces arm1 `sim_mean` exactly (max |z| ~ 1e-10, same seeds).

| Bar | Result | Verdict |
|---|---|---|
| B1: negative non-TIE sign on >= 17 of 22 unflagged series in S0, S1 and S2 | S0 **18**/22, S1 **1**/22 (mean), S2 **17**/22 | **FAIL** (S1) |
| B2: METR v1.0 positive in S0, S1, S2 | +0.063, +0.073, +0.025, all non-TIE | **PASS** |
| B3: S0 reproduces arm1 | exact | **PASS** |

**Reading.** Under Gaussian noise (S0) and halved noise (S2) masking is the rule (18 and 17 of 22; the 17 is at the bar, no margin). Under t(4) noise the MEAN record curvature turns positive on most series, so the registered "masking is the rule under heavy tails" claim is **not supported by the registered statistic**; the honest statement is that the sign on a given series is model-dependent. Amendment A1 (post hoc, labelled): the S1 mean is dominated by outlier-driven records; by MEDIAN beta2 S1 is negative on **10**/22 (S0 18, S2 17), still well short of 17. So heavy tails remove most of the masking even robustly. Do not write "masking is the rule" without the noise-model qualifier.
- METR v1.0 (+0.063) and METR Time Horizons (+0.023), Mystery Game Puzzles (+0.139), OpenBookQA (+0.027), Winogrande (flagged, +0.058) are positive in S0; v1.1 is -0.031 in S0 but +0.008 (S1) and +0.006 (S2) (P(beta2>0) 0.45-0.51: a coin flip). So the v1.0 -> v1.1 sign flip is real under S0 and the v1.1 sign is not robust to noise; "direction is a property of the roster" survives, "v1.1 is masked" does not.
- Standardized (S0, mean / all-model curvature SE): METR v1.0 +1.19, v1.1 -0.13, ARC-AGI-2 -2.39, Aider -0.89: the bias is on the order of one all-model SE or less on the METR series. rr_eq (q' = mean*T/r) is defined (|q'| < 1) for most; full table in `fi1_results.json` (meta + cells).
- Naive record F test, S0, unflagged series: median false upward rejection 4.4% (max 22%, METR v1.0), median false downward 13.5% (max 37%). S1: up 9.6% median, down 5.2%. So the test is mis-sized in the direction of the bias, up to 22% upward on METR v1.0 and 37% downward elsewhere.
- Planted rr = 2: power (upward rejection) median 7.5% (S0), 13.6% (S1), 16% (S2), max 58% / 59% / 93% (METR v1.0 / TH under halved noise). Bias-corrected recovery of the planted curvature (excess over the null mean divided by the true q) median 0.76 (S0): the record fit recovers about three quarters of a planted rr = 2 on a typical calendar, with huge between-series spread.
- Flagged no-drift (TriviaQA x = 0.01, Winogrande x = 0.60) are excluded from counts. If Winogrande (x = 0.60) were counted the S0 tally is unchanged except it is positive (18 of 23).

**Status:** EXPLORATORY, not a rescue of the failed sign law. Paper use: the "one series" objection is answered for the Gaussian and low-noise calendars (18/22, 17/22), but the heavy-tail sensitivity must be stated alongside. Register row updated to "run; B1 failed".
