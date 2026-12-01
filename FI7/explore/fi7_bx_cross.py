#!/usr/bin/env python3
"""EXPLORATORY (reviewer request): why do the F-I7 simulator and the second simulator disagree about the record curve under a steady trend?
Cross-runs the two worlds' parameters on ONE generic simulator, c = 0 (steady LINEAR mean line) everywhere:
  calendar (entry rate):  FI7 constant16 / growing 4-64 / front 64-4 (24 periods)  vs  the second simulator's actual devices per half-year 57..5026 (15 periods, from the second simulator's results)
                          plus second-simulator calendar rescaled to max 64 (same shape, 80x fewer devices) and FI7 growing rescaled to 4..5026 (24 periods)
  tail:                   normal, t3, lognormal right-skew, lognormal LEFT-skew (mirror; the second simulator's residuals have a long low tail)
  beta/sigma per period:  0.1, 0.3 (FI7), 1.0
Two estimators of the record curve, both applied in every world: FI7's (quadratic OLS curvature, t interval, share significant by sign) and the second simulator's (knot at the window midpoint, r = after/before slope, valid when before-slope > 0.25 beta).
Synthetic only. numpy+scipy. Usage: fi7_bx_cross.py OUT_JSON [reps]. Seed SeedSequence([20261126, 12, cell])."""
import sys, json, itertools, time
import numpy as np
from scipy.stats import t as tdist
BXN = [57, 149, 448, 987, 1523, 1688, 2555, 3139, 3205, 4053, 4693, 4968, 5026, 4488, 849]
def fi7(name, T=24):
    if name == "constant16": return np.full(T, 16)
    g = np.round(4 * (16.0 ** (np.arange(T) / (T - 1)))).astype(int); return g if name == "growing4-64" else g[::-1].copy()
CAL = {"FI7_constant16": fi7("constant16"), "FI7_growing4-64": fi7("growing4-64"), "FI7_front64-4": fi7("front"),
       "BX_actual": np.array(BXN), "BX_rescaled_max64": np.maximum(4, np.round(np.array(BXN) * 64 / 5026)).astype(int),
       "FI7_growing_4-5026": np.round(4 * (5026 / 4.0) ** (np.arange(24) / 23)).astype(int)}
def sim_fast(cal, noise, beta, reps, rng):
    n = CAL[cal]; T = len(n); tc = np.arange(T) - (T - 1) / 2.0; P = np.empty((reps, T))
    for j in range(T):
        left = n[j]; mx = np.full(reps, -np.inf)
        while left > 0:
            k = min(left, 1024); mx = np.maximum(mx, draw(rng, noise, (reps, k)).max(axis=1)); left -= k
        P[:, j] = mx + beta * tc[j]
    return np.maximum.accumulate(P, axis=1)
def draw(rng, noise, shape):
    if noise == "normal": return rng.standard_normal(shape)
    if noise == "t3": return rng.standard_t(3, shape) / np.sqrt(3.0)
    s = 0.75; z = (np.exp(s * rng.standard_normal(shape)) - np.exp(s * s / 2)) / np.sqrt((np.exp(s * s) - 1) * np.exp(s * s))
    return z if noise == "lognormal_right" else -z
def quad(Y):
    T = Y.shape[1]; t = np.arange(T) - (T - 1) / 2.0; X = np.stack([np.ones(T), t, t * t], 1); XtXi = np.linalg.inv(X.T @ X)
    b = Y @ X @ XtXi; E = Y - b @ X.T; s2 = (E ** 2).sum(1) / (T - 3); se = np.sqrt(s2 * XtXi[2, 2]); q = tdist.ppf(0.975, T - 3)
    lo, hi = b[:, 2] - q * se, b[:, 2] + q * se
    return {"false_curv": float(np.mean((lo > 0) | (hi < 0))), "sig_neg": float(np.mean(hi < 0)), "sig_pos": float(np.mean(lo > 0)), "median_c": float(np.median(b[:, 2]))}
def knot(Y, beta, tk):
    T = Y.shape[1]; t = np.arange(T, dtype=float); X = np.stack([np.ones(T), t - tk, np.maximum(t - tk, 0)], 1)
    B = Y @ np.linalg.pinv(X).T; b, c = B[:, 1], B[:, 2]; ok = b > 0.25 * beta; r = np.where(ok, (b + c) / np.where(ok, b, 1), np.nan)
    rv = r[ok]
    return {"r_median": float(np.median(rv)) if len(rv) else None, "r_valid": float(ok.mean()), "share_r_le_0.5": float(np.mean(rv <= 0.5)) if len(rv) else None,
            "share_slowdown_r_lt_1": float(np.mean(rv < 1)) if len(rv) else None}
if __name__ == "__main__":
    out = []; reps = int(sys.argv[2]) if len(sys.argv) > 2 else 2000; t0 = time.time()
    for ci, (cal, noise, beta) in enumerate(itertools.product(CAL, ("normal", "t3", "lognormal_right", "lognormal_left"), (0.1, 0.3, 1.0))):
        rng = np.random.default_rng(np.random.SeedSequence([20261126, 12, ci])); Y = sim_fast(cal, noise, beta, reps, rng); T = len(CAL[cal])
        tk = 6.5 if cal.startswith("BX_") and T == 15 else (T - 1) / 2.0
        out.append({"calendar": cal, "T": T, "noise": noise, "beta_over_sigma": beta, "reps": reps, "quad": quad(Y), "knot": knot(Y, beta, tk)})
        print(cal, noise, beta, out[-1]["quad"]["false_curv"], out[-1]["knot"]["r_median"], flush=True)
    json.dump({"reps": reps, "seed": "SeedSequence([20261126,12,cell])", "numpy": np.__version__, "cells": out, "secs": time.time() - t0}, open(sys.argv[1], "w"), indent=1); print("DONE", len(out), time.time() - t0)
