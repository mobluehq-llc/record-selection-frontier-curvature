"""SM tables for the two later checks (main Sec. III.D), written from the committed result files only.
Reads ../FI7/results/cells.json, ../FI1/fi1_results.json, ../FI1/fi1_median.json. Nothing is recomputed."""
import json, os
from decimal import Decimal, ROUND_HALF_UP
def pc(x): return str(Decimal(repr(round(100 * x, 6))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))   # round half up, so 2.65 prints 2.7
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..")
def L(p): return json.load(open(os.path.join(R, p)))
def tex(s): return s.replace("&", "\\&").replace("_", "\\_")

# --- expected-best-of-two study: 27 settings, 20,000 data sets each (no invalid fits are possible: every fit is defined)
d = L("FI7/results/cells.json"); assert d["reps"] == 20000 and len(d["cells"]) == 27
NOISE = {"normal": "normal", "t3": "$t_3$", "lognormal": "lognormal"}; SCH = {"constant": "constant", "growing": "growing", "front": "front-loaded"}
rows = []
for c in d["cells"]:
    t, r = c["top2"], c["record"]
    rows.append("%s & %s & %+.3f & %s & %.3f & %s & %s & %s & %s & %s \\\\" % (SCH[c["schedule"]], NOISE[c["noise"]], c["c"], pc(t["excludes_zero"]), t["coverage"], pc(t["sig_positive"]), pc(t["sig_negative"]), pc(r["excludes_zero"]), pc(r["sig_positive"]), pc(r["sig_negative"])))
open(os.path.join(HERE, "table_later_fi7.tex"), "w").write("\n".join(rows) + "\n")

# --- noise study: per series, from the stored cells (kind 0 = null) and the median amendment
f = L("FI1/fi1_results.json"); med = L("FI1/fi1_median.json")
meta = {m["idx"]: m for m in f["meta"]}
null = {(c["idx"], c["scen"]): c for c in f["cells"] if c["kind"] == 0}
mm = {(c["idx"], c["scen"]): c for c in med}
LABEL = {"METR Time Horizons": "METR suite, average score", "METR v1.1": "METR v1.1 (20 models)", "OTIS Mock AIME 2024-2025": "OTIS Mock AIME",
         "FrontierMath-2025-02-28-Private": "FrontierMath", "FrontierMath-Tier-4-2025-07-01-Private": "FrontierMath Tier 4", "FrontierMath-Tiers-1-3-v2-Private": "FrontierMath Tiers 1--3 v2"}   # same labels as the audit tables S19-S20
def lab(n): return tex(LABEL.get(n, n))
def sg(c): return {"+": "$+$", "-": "$-$", "TIE": "tie"}[c["sign"]]
def se(x): return "%.2g" % x
ra, rb = [], []
for i in sorted(meta):
    m = meta[i]
    if m["flagged"]: continue
    a, b, e = null[(i, 0)], null[(i, 1)], null[(i, 2)]
    ra.append("%s & %+.3g & %s & %s & %+.3g & %s & %s & %+.3g & %s & %s \\\\" % (lab(m["name"]), a["mean"], se(a["se"]), sg(a), b["mean"], se(b["se"]), sg(b), e["mean"], se(e["se"]), sg(e)))
    rb.append("%s & %d & %.1f & %+.3f & %.2f & %d & %d & %d \\\\" % (lab(m["name"]), m["n"], m["x"], mm[(i, 1)]["median"], mm[(i, 1)]["p_pos"], a["nvalid"], b["nvalid"], e["nvalid"]))
open(os.path.join(HERE, "table_later_fi1.tex"), "w").write("\n".join(ra) + "\n")
open(os.path.join(HERE, "table_later_fi1b.tex"), "w").write("\n".join(rb) + "\n")
print("later tables written: %d unflagged series" % len(ra))

# --- all four registered estimators, stage 0 summary; and stage 0b (plateau calendars)
def rng(v, f="%.1f"): return (f + " to " + f) % (min(v), max(v))
rows = []
for k, nm in (("top2", "expected best of two (HC3)"), ("median", "per-period median (HC3)"), ("period_max", "per-period maximum (HC3)"), ("record", "running maximum (OLS)")):
    z = [100 * c[k]["excludes_zero"] for c in d["cells"] if c["c"] == 0]
    cv = [c[k]["coverage"] for c in d["cells"] if c["noise"] != "t3"]; ch = [c[k]["coverage"] for c in d["cells"] if c["noise"] == "t3"]
    right = lambda c: c[k]["sig_positive"] if c["c"] > 0 else c[k]["sig_negative"]
    pn = min(100 * right(c) for c in d["cells"] if c["c"] != 0 and c["noise"] == "normal"); pa = min(100 * right(c) for c in d["cells"] if c["c"] != 0)
    rows.append("%s & %s & %s & %s & %.1f & %.1f \\\\" % (nm, pc(min(z) / 100) + " to " + pc(max(z) / 100), rng(cv, "%.3f"), rng(ch, "%.3f"), pn, pa))
open(os.path.join(HERE, "table_later_est.tex"), "w").write("\n".join(rows) + "\n")
d0 = L("FI7/results_0b/cells.json"); assert d0["stage"] == "0b" and d0["seed"] == 2026112602 and d0["reps"] == 20000
SCH0 = {"constant": "constant 16", "plateau9": "plateau, 9 periods", "plateau16": "plateau, 16 periods"}
rows = []
for c in d0["cells"]:
    if c["c"] != 0: continue
    r = c["record"]
    rows.append("%s & %s & %s & %s & %s & %s & %s \\\\" % (SCH0[c["schedule"]], NOISE[c["noise"]], pc(c["top2"]["excludes_zero"]), pc(c["median"]["excludes_zero"]), pc(r["excludes_zero"]), pc(r["sig_negative"]), pc(r["sig_positive"])))
open(os.path.join(HERE, "table_later_0b.tex"), "w").write("\n".join(rows) + "\n")
print("estimator and stage-0b tables written")
