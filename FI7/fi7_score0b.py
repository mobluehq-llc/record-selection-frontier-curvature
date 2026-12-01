#!/usr/bin/env python3
"""F-I7 stage 0b scorer: bars of PLAN_FIXED_QUANTILE.md AMENDMENT 1 applied to cells.json. stdlib only.
Usage: fi7_score0b.py CELLS_JSON > verdict0b.json
"""
import sys, json

d = json.load(open(sys.argv[1])); cells = d["cells"]
assert d.get("stage") == "0b" and d["seed"] == 2026112602 and d["reps"] >= 20000, "not the registered 0b run"
z = [r for r in cells if r["c"] == 0.0]
nz = [r for r in cells if r["c"] != 0.0]
def right(r, k): return r[k]["sig_positive"] if r["c"] > 0 else r[k]["sig_negative"]
def get(s, n): return [r for r in z if r["schedule"] == s and r["noise"] == n][0]
B1 = all(r["top2"]["excludes_zero"] <= 0.075 for r in z)
B2 = all(r["top2"]["coverage"] >= 0.92 for r in cells if r["noise"] != "t3")
B2h = all(r["top2"]["coverage"] >= 0.92 for r in cells if r["noise"] == "t3")
p9, p16, k = get("plateau9", "normal"), get("plateau16", "normal"), get("constant", "normal")
B3a = all(r["record"]["excludes_zero"] >= 0.30 for r in (p9, p16))
B3s = all(r["record"]["sig_negative"] >= 2 * r["record"]["sig_positive"] for r in (p9, p16))
B3c = p9["record"]["excludes_zero"] - k["record"]["excludes_zero"] >= 0.10
B4 = all(right(r, "top2") >= 0.60 for r in nz if r["noise"] == "normal")
if not (B1 and B2): verdict = "ESTIMATOR NOT VALID UNDER A PLATEAU CALENDAR"
elif not B3a: verdict = "NOTHING TO FIX"
elif not B4: verdict = "VALID BUT WEAK"
else: verdict = "GO" + (" (calendar-driven, concave)" if (B3c and B3s) else " (record curve misleads; calendar contrast or sign not as predicted)")
json.dump({"B1": B1, "B2": B2, "B2h_t3": B2h, "B3a": B3a, "B3s_concave": B3s, "B3c_calendar_contrast": B3c, "B4": B4,
           "record_false_curvature": {"plateau9": p9["record"]["excludes_zero"], "plateau16": p16["record"]["excludes_zero"],
                                      "constant": k["record"]["excludes_zero"]},
           "verdict": verdict, "reps": d["reps"]}, sys.stdout, indent=1); print()
