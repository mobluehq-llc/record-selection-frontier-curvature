# F-I1: census of record-selection bias on 24 real release calendars (pre-registration, 2026-11-25, BEFORE any run)
Source: an internal idea list; register row F-I1. **Label: EXPLORATORY** (post hoc reuse of the failed confirmatory arm (i) of the TOP-JOURNAL AMENDMENT; it does not rescue the sign law and must not be presented as doing so).

**Question.** On real release calendars, is the sign of the record-only quadratic-curvature bias (records of a steady-growth history, no acceleration) usually negative ("selection hides acceleration"), and does that survive heavy-tailed and lower noise? How often does the naive record F test reject falsely, and how much of a planted rr = 2 does the record fit recover?

**Data (frozen, no new data).** The 24 series of `topj/topj_common.py` (METR v1.0, METR v1.1, 22 Epoch). Per series: calendar `t`, scores `y`, n, linear OLS drift r and residual sigma, span T. [internal operations note redacted] Harness gate G0: recomputed (n, r, sigma) equal `topj/results/arm1_results.json` placement to 1e-6 for all 24; else STOP.

**Simulation.** Per series and scenario, 20,000 histories (10 batches of 2,000) on the series' own calendar with y = c0 + r t + sigma*eps. Scenarios: **S0** eps ~ N(0,1) (identical seeds/code path to arm1, so S0 null must reproduce arm1 `sim_mean`); **S1** eps ~ Student t(4) scaled to unit variance; **S2** Gaussian with sigma/2. Records = strict running maxima. Record fit = OLS of y on (1, tc, tc^2), tc = t - mean(t) over ALL releases (arm1 convention), valid if >= 4 records and non-singular. Seeds `SeedSequence([42, scen, 10000+idx, blk, kind])` (S0 null uses arm1's `[41, 10000+idx, blk]`).
- **Null (no acceleration):** mean record beta2 (sim_mean) with SE; sign TIE if |mean| <= 2 SE; standardized by the all-model curvature SE = sigma*||quad_w(t)||; q' = sim_mean*T/r and rr_eq = (1+q')/(1-q') where |q'| < 1 else "undefined". Naive record F test of the quadratic term (t^2 with n_rec-3 df): upward rejection = beta2 > 0 and p < .05, downward = beta2 < 0 and p < .05.
- **Planted rr = 2:** true mean c0 + r tc + (r/(3T)) tc^2 (rate ratio end/start = 2, consistent with PLAN rr_eq). Report mean(beta2_rec)/(r/(3T)) ("fraction recovered") and the upward rejection rate (power).
- Flagged no-drift series (drop from the count, still tabulated): TriviaQA, Winogrande (named in advance); x = rT/sigma is reported for all so any other low-drift series is visible.

**Bars (EXPLORATORY, frozen now).**
- B1: "masking is the rule" iff negative non-TIE sign on >= 17 of the 22 unflagged series under EACH of S0, S1, S2.
- B2: METR v1.0 stays positive (non-TIE) in S0, S1, S2 ("the exception").
- B3 (sanity): S0 null reproduces arm1 `sim_mean` within 4 SE for all 24.
**Falsifiers / how it can fail.** B1 fails in S1 or S2 => report "sign is model-dependent on N series", list the series that flip; B2 fails => the "exception" statement is withdrawn; B3 fails => harness defect, nothing else is reported. v1.0 -> v1.1 sign flip is reported per scenario.
**Not claimed:** anything about acceleration itself; any p-value for the count; no tuning after seeing results.
**Budget.** Under 1 CPU-h; 4 niced workers, OMP_NUM_THREADS=1. Runner `FI1/run_fi1.py`, hash in `FI1/SCRIPTS_SHA256.txt`, committed before the run.

## Amendment A1 (2026-11-25, POST HOC, written after the main run showed S1 flipping most signs; EXPLORATORY)
The registered statistic is the MEAN record beta2. Under t(4) noise the mean can be dominated by rare outlier-driven records, so S1 is re-read with the MEDIAN beta2 and P(beta2 > 0) per null cell (`run_fi1_median.py`, same seeds and code path as S1/S0/S2 null cells in `run_fi1.py`). This does not change B1-B3 (already scored on the mean); it only says whether the S1 failure is a mean artefact. Reported beside, never in place of, the registered verdict.
