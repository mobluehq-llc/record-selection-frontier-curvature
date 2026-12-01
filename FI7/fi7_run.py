#!/usr/bin/env python3
"""F-I7 stage 0: fixed-quantile (opportunity-standardised) trends against record curves.
Synthetic only. numpy only. Python >= 3.9. See PLAN_FIXED_QUANTILE.md (registered before any run).
Usage: fi7_run.py selftest | fi7_run.py run --out DIR [--reps 2000]
"""
import sys, json, os, itertools, time
import numpy as np

T = 24                      # periods
TQ = 2.079614               # t quantile 0.975, df = T - 3 = 21
B_SLOPE = 0.30
C_LEVELS = (-0.015, 0.0, 0.015)
SCHEDULES = ("constant", "growing", "front")
NOISES = ("normal", "t3", "lognormal")
BASE_SEED = 20261126


def schedule(name):
    if name == "constant":
        return np.full(T, 16, dtype=int)
    g = np.round(4 * (16.0 ** (np.arange(T) / (T - 1)))).astype(int)   # 4 .. 64
    return g if name == "growing" else g[::-1].copy()


def draw(rng, noise, shape):
    if noise == "normal":
        return rng.standard_normal(shape)
    if noise == "t3":
        return rng.standard_t(3, shape) / np.sqrt(3.0)                 # variance 1
    s = 0.75                                                            # lognormal, mean 0, variance 1
    z = np.exp(s * rng.standard_normal(shape))
    m = np.exp(s * s / 2); v = (np.exp(s * s) - 1) * np.exp(s * s)
    return (z - m) / np.sqrt(v)


def top2_weights(n):
    """P(max of 2 drawn without replacement from n sorted-ascending values is the i-th)."""
    i = np.arange(n, dtype=float)                                       # i = rank - 1
    return i / (n * (n - 1) / 2.0)


def design():
    t = np.arange(T, dtype=float) - (T - 1) / 2.0
    X = np.stack([np.ones(T), t, t * t], axis=1)
    XtXi = np.linalg.inv(X.T @ X)
    H = X @ XtXi @ X.T
    return X, XtXi, np.diag(H).copy()


def fit(Y, X, XtXi, h, robust):
    """Y: reps x T. Returns c_hat, se (HC3 if robust else classical OLS)."""
    beta = Y @ X @ XtXi                                                  # reps x 3
    E = Y - beta @ X.T
    if robust:
        W = (E / (1.0 - h)) ** 2                                         # reps x T
        A = X @ XtXi                                                     # T x 3
        var_c = (W * (A[:, 2] ** 2)[None, :]).sum(axis=1)
    else:
        s2 = (E ** 2).sum(axis=1) / (T - 3)
        var_c = s2 * XtXi[2, 2]
    return beta[:, 2], np.sqrt(var_c)


def cell(ci, sched, noise, c, reps):
    n = schedule(sched)
    X, XtXi, h = design()
    t = np.arange(T, dtype=float) - (T - 1) / 2.0
    mu = B_SLOPE * t + c * t * t
    rng = np.random.default_rng(np.random.SeedSequence([BASE_SEED, 7, ci]))
    top2 = np.empty((reps, T)); med = np.empty((reps, T)); pmax = np.empty((reps, T))
    for j in range(T):
        x = np.sort(mu[j] + draw(rng, noise, (reps, n[j])), axis=1)
        top2[:, j] = x @ top2_weights(n[j])
        med[:, j] = np.median(x, axis=1)
        pmax[:, j] = x[:, -1]
    record = np.maximum.accumulate(pmax, axis=1)
    out = {"schedule": sched, "noise": noise, "c": c, "reps": reps}
    for name, Y, robust in (("top2", top2, True), ("median", med, True),
                            ("period_max", pmax, True), ("record", record, False)):
        ch, se = fit(Y, X, XtXi, h, robust)
        lo, hi = ch - TQ * se, ch + TQ * se
        sig = (lo > 0) | (hi < 0)
        out[name] = {
            "coverage": float(np.mean((lo <= c) & (c <= hi))),
            "excludes_zero": float(np.mean(sig)),
            "sig_positive": float(np.mean(lo > 0)),
            "sig_negative": float(np.mean(hi < 0)),
            "median_c_hat": float(np.median(ch)),
            "median_se": float(np.median(se)),
        }
    return out


def selftest():
    # (1) top-2 weights: sum to 1 and equal brute-force enumeration.
    x = np.array([0.3, 1.1, 1.7, 2.9, 4.0])
    brute = np.mean([max(a, b) for a, b in itertools.combinations(x, 2)])
    w = top2_weights(5)
    assert abs(w.sum() - 1) < 1e-12 and abs(x @ w - brute) < 1e-12, "weights"
    # (2) noise-free quadratic is recovered exactly, by both estimators of the variance.
    X, XtXi, h = design()
    t = np.arange(T, dtype=float) - (T - 1) / 2.0
    Y = (1.0 + 0.3 * t + 0.015 * t * t)[None, :]
    for robust in (True, False):
        ch, se = fit(Y, X, XtXi, h, robust)
        assert abs(ch[0] - 0.015) < 1e-10 and se[0] < 1e-8, "fit"
    # (3) schedules: 4..64, 64..4, constant 16; unit variance of each noise family (analytic; loose MC check).
    assert schedule("growing")[0] == 4 and schedule("growing")[-1] == 64 and schedule("front")[0] == 64
    rng = np.random.default_rng(1)
    for nz in NOISES:
        v = draw(rng, nz, 400000).var()
        assert 0.8 < v < 1.25, ("variance", nz, v)
    print("SELFTEST PASS")


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "selftest":
        return selftest()
    if len(sys.argv) >= 4 and sys.argv[1] == "run" and sys.argv[2] == "--out":
        out_dir = sys.argv[3]
        reps = int(sys.argv[5]) if len(sys.argv) >= 6 and sys.argv[4] == "--reps" else 2000
        os.makedirs(out_dir, exist_ok=True)
        t0 = time.time(); rows = []
        for ci, (s, nz, c) in enumerate(itertools.product(SCHEDULES, NOISES, C_LEVELS)):
            rows.append(cell(ci, s, nz, c, reps))
        with open(os.path.join(out_dir, "cells.json"), "w") as f:
            json.dump({"T": T, "reps": reps, "seed": BASE_SEED, "numpy": np.__version__, "cells": rows}, f, indent=1)
        print("DONE cells=%d reps=%d seconds=%.1f" % (len(rows), reps, time.time() - t0))
        return
    print(__doc__); sys.exit(2)


if __name__ == "__main__":
    main()
