# Record selection can mimic or mask acceleration in AI benchmarks

Reproducibility bundle for paper F (paper version v21 of 30 November 2026; release v1.2).

**Author:** Adam Faust, MOBLUEHQ, Inc. See `CITATION.cff`.

**Cite as:** Adam Faust, MOBLUEHQ, Inc. Release v1.2, Zenodo (DOI of this release: https://doi.org/10.5281/zenodo.24706005; all versions: https://doi.org/10.5281/zenodo.24521480 ; v1.1: https://doi.org/10.5281/zenodo.24544777 ; v1.0, which regenerates draft v10: https://doi.org/10.5281/zenodo.24521481). Repository: https://github.com/mobluehq-llc/record-selection-frontier-curvature . See `CITATION.cff`.

## What the paper is
Acceleration claims for AI capability trends are often read off the best-so-far (record) curve of a benchmark. The paper simulates steady exponential progress on the release calendar and task structure of the public METR time-horizon data, shows that a quadratic fitted to the record-setting models has a spurious curvature, audits record-based and all-model tests on 22 Epoch AI benchmark series with date permutation and trend planting, and re-analyses the real METR series with cluster-robust (CR2, Webb) and permutation tests. Gated, confirmatory, corrective and exploratory results are labelled as such in the paper.

## One command
```
make verify          # python3 -I verify.py CLAIMS.md ; standard library only, about a minute
```
1. **Regeneration.** `paper/make_numbers.py` is re-run on the *stored* results in a temporary copy of `paper/`; all 697 macros of `paper/numbers.tex` and all 19 `paper/table_*.tex` produced by `make_numbers.py` must equal the shipped files. A second step (v1.2) rewrites the five later-check tables `paper/table_later_*.tex` from the stored results in `FI7/` and `FI1/` with `paper/make_later_tables.py` and requires identity. Every macro's source file and key is listed in `paper/numbers_manifest.txt`.
2. **Claims.** `CLAIMS.md` ties each abstract number to its macro, to the abstract text and, where a single file carries it, to the stored result (JSON keys, SHA-256 of the main stored results). Exit status is non-zero on any mismatch or missing file.

This regenerates every number and table from stored results; it does **not** repeat the simulations. The simulations are re-runnable with the scripts below (a fresh run under another NumPy/SciPy version draws different random numbers, so the stored files are the record). Pinned versions: `requirements.txt` (NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.1, matplotlib 3.11.2, Python 3.12+).

## Layout
- `paper/` paper v21 source (`main.tex`, `supplement.tex`, tables, `numbers.tex`, `refs.bib`, `figs/`), the two PDFs, `ABSTRACT.txt`, and the builders (`make_numbers.py`, `make_figs.py`, `make_arxiv.py`, `build.sh`, illustration/sensitivity scripts and their stored JSON).
- `code/` the first-plan simulators and tests: `fcore.py` (METR runs to the dense model x task representation, logistic horizon fits, bootstraps), `fsim.py` (calibrated simulator), `size_sim.py`, `power_sim.py`, `real_run.py`, `holdout.py`, `hinge_study.py`, `hinge_aiccv.py` (Table S15 re-run with AICc counting the residual variance; outputs `results/hinge_aiccv/`), `split_task.py`, `vuong.py` (Smith/Vuong-type likelihood comparison), `validate_fit.py`, `calibrate.py`, analysis scripts.
- `design/` the design grid, Amendments 2 and 3 and follow-up 1 (frozen core `fcore.py`, `fdesign*.py`, `fsim.py`, `grid*.py`, `run_*.py`, `analyze_*.py`), including the censored-crossing and inverse-Mills arms, with stored results in `results_a2/`, `results_a3/`, `summary_base/`, and `cf1_closed_form.py`/`cf1_out.json`.
- `real_data/` the one-shot real-data run (`real_data_run.py`, `PINS.txt`) and the cluster-robust tests (`cluster_test.py`: CR2 and Webb; `cluster_size.py`), outputs in `out/`.
- `multibench_audit/` the 22-series Epoch audit with date permutation and trend planting (`audit_core.py`, `audit_run.py`, one-sided re-score), with the 46,000-row stored manifest (25 MB) in `results/`.
- `redteam_final/`, `topj/` the later red-team and top-journal amendments (hinge, split-task, permutation arms); `results/` first-plan and hinge/split-task results; `holdout_data/` (see data note).
- `U_frontier_trend_forecast_coverage/` the sibling forecast-coverage study used in one table (code, stored results).
- `plans/` the frozen pre-registration texts (files 01-12, redacted as described there) and the number manifest of the arXiv v2 build (file 13; the v18 manifest is `paper/numbers_manifest.txt`).
- `FI7/`, `FI1/` (v1.2) the two later simulation checks of main Sec. III.D: the frozen plans with their amendments (`FI7/PLAN_FIXED_QUANTILE.md`, `FI1/PLAN.md`), the registered runners and scorers (`fi7_run.py`, `fi7_score.py`, `fi7_s0b.py`, `fi7_score0b.py`, `run_fi1.py`, `run_fi1_median.py`), the stored raw results (`FI7/results/`, `FI7/results_0b/`, `FI1/fi1_results.json`, `FI1/fi1_median.json`), the exploratory cross-run (`FI7/explore/`), and the scored summaries (`RESULTS.md`; the FI7 one carries an erratum).
- `PATCHES.md`, `REDACTIONS.md` what differs from the working archive.
- `CLAIMS.md`, `verify.py`, `Makefile`.

## Data and licences of inputs
- **METR run files** (`runs.jsonl` of time-horizon 1.0 and 1.1, and `release_dates.yaml`) are public at github.com/METR/eval-analysis-public. That repository carries no licence file, so **they are not redistributed here.** `python3 data/fetch_metr.py` (or `make fetch-data`) downloads them into `data/metr/` and `holdout_data/` and verifies the SHA-256 in `data/SHA256SUMS_METR.txt` (v1.0 runs `f489d117...`, v1.1 runs `609f904f...`, dates `317b9291...`). They are needed only to re-run simulations or the real-data scripts.
- **Epoch AI benchmark files** (`data/epoch/`) are CC BY 4.0 (Epoch AI, "Capabilities & benchmarking", epoch.ai, retrieved 23 November 2026); redistributed with that attribution. Checksums: `data/epoch/SHA256SUMS.txt`.
- Code (`code/`, `design/`, `real_data/`, `multibench_audit/`, `redteam_final/`, `topj/`, `paper/*.py`, `verify.py`, the sibling study's `code/`): MIT, `LICENSE`. Paper text, figures, plans, stored results and the Epoch-derived data notice: CC BY 4.0, `LICENSE-DATA-TEXT`.

C1–C6 and D1–D5 were chosen from a larger internal brainstorm; the selection rule is in plans/04.

## Redactions and patches
Plans and narrative notes had internal operations notes (machine names, launch commands, local paths) replaced by "[internal operations note redacted]" (`REDACTIONS.md`). The redactions are operational only; the originals are available to referees on request. Scripts had absolute local paths replaced by script-relative ones (`PATCHES.md` lists the original and new SHA-256 of every patched file, because some files were pinned by checksum before their runs). No estimator, seed or statistic was edited.

## Changes in v1.1
Paper source and PDFs updated from arXiv v10 to v18 (outside-review rounds; text, `ABSTRACT.txt`, `numbers_manifest.txt`); `paper/make_numbers.py` and `paper/make_arxiv.py` updated to the v18 builders; new `code/hinge_aiccv.py` and its stored results `results/hinge_aiccv/`; `table_hinge.tex` and four macros in `numbers.tex` follow from them. No earlier stored result was changed.

## Changes in v1.2
Paper source and PDFs updated from arXiv v18 to v21 (30 November 2026). Added: main Sec. III.D and supplement Sec. S9 (two synthetic simulation checks run after v1.1: the expected-best-of-two score against the running-maximum comparator, with all four registered estimators and the stage-0 and stage-0b plateau-calendar results and their registered verdicts, and the noise-model study on 24 real release calendars), the corresponding Table S1 rows, Tables S21-S25, and the files listed under `FI7/` and `FI1/` above with `paper/make_later_tables.py`. The abstract, introduction, limitations and `ABSTRACT.txt` were rewritten: the direction of record-selection bias depends on the noise distribution as well as on the release calendar. **Every number and table of v1.1 is unchanged** (`paper/numbers.tex`, `numbers_manifest.txt`, `make_numbers.py` and all stored results of v1.1 are identical); the new simulations are not METR-calibrated. `CLAIMS.md` gained eight rows for the later checks. Release DOI: 10.5281/zenodo.24706005.
