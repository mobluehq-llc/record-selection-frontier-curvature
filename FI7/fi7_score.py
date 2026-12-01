#!/usr/bin/env python3
"""F-I7 stage 0 scorer: applies bars B1-B4 of PLAN_FIXED_QUANTILE.md to cells.json. stdlib only.
Usage: fi7_score.py CELLS_JSON > verdict.json
"""
import sys, json

d = json.load(open(sys.argv[1])); cells = d["cells"]
z = [r for r in cells if r["c"] == 0.0]
nz = [r for r in cells if r["c"] != 0.0]
def right(r, k): return r[k]["sig_positive"] if r["c"] > 0 else r[k]["sig_negative"]
def wrong(r, k): return r[k]["sig_negative"] if r["c"] > 0 else r[k]["sig_positive"]
B1 = all(r["top2"]["excludes_zero"] <= 0.075 for r in z)
B2 = all(r["top2"]["coverage"] >= 0.92 for r in cells if r["noise"] != "t3")
B2h = all(r["top2"]["coverage"] >= 0.92 for r in cells if r["noise"] == "t3")
b3a = [r for r in z if r["noise"] == "normal" and r["schedule"] != "constant"]
B3a = all(r["record"]["excludes_zero"] >= 0.30 for r in b3a)
B3b = any(wrong(r, "record") >= 0.25 for r in nz) and all(wrong(r, "top2") <= 0.025 for r in nz)
B4 = all(right(r, "top2") >= 0.60 for r in nz if r["noise"] == "normal")
if not (B1 and B2): verdict = "ESTIMATOR NOT VALID"
elif not B3a: verdict = "NOTHING TO FIX"
elif B4: verdict = "GO" if B3b else "GO (false curvature only; no reversal)"
else: verdict = "VALID BUT WEAK"
json.dump({"B1": B1, "B2": B2, "B2h_t3": B2h, "B3a": B3a, "B3b": B3b, "B4": B4, "verdict": verdict,
           "reps": d["reps"]}, sys.stdout, indent=1); print()
