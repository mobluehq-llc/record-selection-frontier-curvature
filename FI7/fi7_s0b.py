#!/usr/bin/env python3
"""F-I7 stage 0b: the stage-0 design under growth-then-plateau calendars.
Imports the FROZEN stage-0 runner fi7_run.py (sha256 e42fa61c...347d5f, checked by the queue line) and changes
only (a) the schedule family and (b) the seed stream. Estimators, noise laws, fit and cell() are stage 0's.
Synthetic only. numpy only. See PLAN_FIXED_QUANTILE.md AMENDMENT 1 (registered before any run).
Usage: fi7_s0b.py selftest | fi7_s0b.py run --out DIR [--reps 20000] | fi7_s0b.py smoke --out DIR
"""
import sys, json, os, itertools, time
import numpy as np
import fi7_run as F

SCHEDULES = ("constant", "plateau9", "plateau16")
SEED_0B = 2026112602          # registered run
SEED_SMOKE = 99               # throwaway; never scored


def schedule(name):
    """constant: 16 per period. plateauK: 4 -> 64 geometrically over the first K periods, then 64."""
    if name == "constant":
        return np.full(F.T, 16, dtype=int)
    k = int(name[len("plateau"):])
    j = np.minimum(np.arange(F.T), k - 1)
    return np.round(4 * (16.0 ** (j / (k - 1.0)))).astype(int)


def selftest():
    F.selftest()
    a, b = schedule("plateau9"), schedule("plateau16")
    assert a[0] == 4 and a[8] == 64 and (a[8:] == 64).all() and len(a) == F.T, "plateau9"
    assert b[0] == 4 and b[15] == 64 and (b[15:] == 64).all() and (np.diff(b) >= 0).all(), "plateau16"
    assert (schedule("constant") == 16).all()
    print("SELFTEST 0B PASS")


def run(out_dir, reps, seed):
    F.schedule = schedule            # cell() looks the schedule up in the module at call time
    F.BASE_SEED = seed
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time(); rows = []
    for ci, (s, nz, c) in enumerate(itertools.product(SCHEDULES, F.NOISES, F.C_LEVELS)):
        rows.append(F.cell(ci, s, nz, c, reps))
    with open(os.path.join(out_dir, "cells.json"), "w") as f:
        json.dump({"T": F.T, "reps": reps, "seed": seed, "numpy": np.__version__, "stage": "0b",
                   "schedules": {s: schedule(s).tolist() for s in SCHEDULES}, "cells": rows}, f, indent=1)
    print("DONE0B cells=%d reps=%d seed=%d seconds=%.1f" % (len(rows), reps, seed, time.time() - t0))


def main():
    a = sys.argv[1:]
    if a[:1] == ["selftest"]:
        return selftest()
    if len(a) >= 3 and a[0] in ("run", "smoke") and a[1] == "--out":
        reps = int(a[4]) if len(a) >= 5 and a[3] == "--reps" else (20000 if a[0] == "run" else 300)
        return run(a[2], reps, SEED_0B if a[0] == "run" else SEED_SMOKE)
    print(__doc__); sys.exit(2)


if __name__ == "__main__":
    main()
