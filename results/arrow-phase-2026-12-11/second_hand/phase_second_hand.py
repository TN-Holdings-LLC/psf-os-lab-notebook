#!/usr/bin/env python3
# Second hand on the arrow-phase test of 2026-12-11 (prereg/arrow_phase_2026-12-11.md, "The reading"), home VS.
# Reads only phase/job/manifest.json, phase/job/raw_counts.json and phase/runs/*.json (place, steps, phi, first);
# no code under gpu/. The recorded phase/score.json is read only at the end, to compare.
# Reading: per place and phi, D = P_F(all 0) - P_B(all 0), SE the two binomial SEs in quadrature. Per place, the slope
# of D against phi over |phi| <= 0.1 by weighted least squares (weights 1 / SE^2, with an intercept) and its SE;
# D MOVES WITH THE PHASE when |slope| > 2 SE. THE SIGN TURNS when some phi has D beyond 2 SE on the side opposite to
# D(0), D(0) itself beyond 2 SE; NO SIGN AT 0 when |D(0)| <= 2 SE. Beside: the line's zero crossing. AP-1: D MOVES WITH
# THE PHASE at both places. Beside (after the data, no word): a parabola fitted to P_F and to P_B per place (weighted)
# and its highest phi; the two places' slopes averaged with weights 1 / SE^2.
# usage: python phase_second_hand.py PHASE_DIR OUT.json
# Author: The Architect <love.os.architect@proton.me>
import json
import math
import os
import sys

import numpy as np

S, OUT = sys.argv[1], sys.argv[2]
man = json.load(open(os.path.join(S, "job", "manifest.json")))
raw = json.load(open(os.path.join(S, "job", "raw_counts.json")))
cell = {c["cell"]: c["name"] for c in man["cells"]}
names = [cell[p["cell"]] for p in man["pubs"]]
rows = {r["pub"]: r["counts"] for r in raw["rows"]}

P = {}
for i, nm in enumerate(names):
    run = json.load(open(os.path.join(S, "runs", nm + ".json")))
    counts = rows[i]
    n = sum(counts.values())
    p = sum(c for k, c in counts.items() if set(k.replace(" ", "")) <= {"0"}) / n
    P[(run["place"], int(run["steps"]), round(float(run["phi"]), 6), run["first"])] = (p, n)


def wls(x, y, w, deg=1):
    """Weighted least squares; returns coefficients (lowest order first) and their covariance."""
    X = np.vander(np.asarray(x, float), deg + 1, increasing=True)
    W = np.diag(w)
    cov = np.linalg.inv(X.T @ W @ X)
    beta = cov @ X.T @ W @ np.asarray(y, float)
    return beta, cov


res = {}
for place, steps in sorted({(k[0], k[1]) for k in P}):
    phis = sorted({k[2] for k in P if k[0] == place and k[1] == steps})
    pts = []
    for ph in phis:
        (pF, nF), (pB, nB) = P[(place, steps, ph, "F")], P[(place, steps, ph, "B")]
        D = pF - pB
        se = math.sqrt(pF * (1 - pF) / nF + pB * (1 - pB) / nB)
        pts.append(dict(phi=ph, p_F=pF, p_B=pB, D=D, se=se, nF=nF, nB=nB))
    fit = [p for p in pts if abs(p["phi"]) <= 0.1 + 1e-12]
    beta, cov = wls([p["phi"] for p in fit], [p["D"] for p in fit], [1 / p["se"] ** 2 for p in fit])
    slope, slope_se = float(beta[1]), float(math.sqrt(cov[1, 1]))
    d0 = next(p for p in pts if p["phi"] == 0.0)
    if abs(d0["D"]) <= 2 * d0["se"]:
        sign = "NO SIGN AT 0"
    else:
        s0 = 1 if d0["D"] > 0 else -1
        turned = any(-s0 * p["D"] > 2 * p["se"] for p in pts)
        sign = "THE SIGN TURNS" if turned else "THE SIGN DOES NOT TURN"
    # beside: parabolas to P_F and P_B (all phi, weights 1 / binomial variance), the phi where each is highest
    para = {}
    for side, key in (("F", "p_F"), ("B", "p_B")):
        w = [1 / (p[key] * (1 - p[key]) / (p["nF"] if side == "F" else p["nB"])) for p in pts]
        b, c = wls([p["phi"] for p in pts], [p[key] for p in pts], w, deg=2)
        top = -b[1] / (2 * b[2]) if b[2] < 0 else None
        para[side] = dict(coef=[float(x) for x in b], highest_phi=None if top is None else float(top),
                          opens_down=bool(b[2] < 0))
    res[f"{place}_s{steps}"] = dict(place=place, steps=steps,
                                    points=[{k: v for k, v in p.items() if k not in ("nF", "nB")} for p in pts],
                                    slope=slope, slope_se=slope_se, fit_range=0.1,
                                    word_moves="D MOVES WITH THE PHASE" if abs(slope) > 2 * slope_se
                                    else "D DOES NOT MOVE WITH THE PHASE",
                                    word_sign=sign, beside_zero_crossing_phi=float(-beta[0] / beta[1]),
                                    slope_over_se=slope / slope_se, beside_parabola=para)
ap1 = "HOLDS" if all(r["word_moves"] == "D MOVES WITH THE PHASE" for r in res.values()) else "DOES NOT HOLD"
ws = [1 / r["slope_se"] ** 2 for r in res.values()]
avg = sum(w * r["slope"] for w, r in zip(ws, res.values())) / sum(ws)
avg_se = 1 / math.sqrt(sum(ws))


# compare with the record (read only now)
def walk(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in b:
                continue                      # my beside fields are not in the record
            if k not in a:
                out.append(f"{path}.{k} missing in mine")
            else:
                walk(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path} length {len(a)} vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", out)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if abs(a - b) > 1e-12:
            out.append(f"{path}: mine {a!r} record {b!r} (diff {a - b:.3e})")
    elif a != b:
        out.append(f"{path}: mine {a!r} record {b!r}")


rec = json.load(open(os.path.join(S, "score.json")))
mine = dict(res, AP_1=ap1)
diffs = []
walk(mine, rec, "score", diffs)
worst = 0.0


def worst_of(a, b):
    global worst
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) & set(b):
            worst_of(a[k], b[k])
    elif isinstance(a, list) and isinstance(b, list):
        for x, y in zip(a, b):
            worst_of(x, y)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        worst = max(worst, abs(a - b))


worst_of(mine, rec)
out = dict(circuits=len(names), shots=sorted({n for _, n in P.values()}), results=res, AP_1=ap1,
           beside_slope_weighted_mean=dict(slope=avg, se=avg_se, over_se=avg / avg_se),
           vs_record=dict(differences=diffs, worst_abs=worst))
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for k, r in res.items():
    print(f"{k}: slope {r['slope']:+.4f} (SE {r['slope_se']:.4f}, {r['slope_over_se']:+.2f} SE) {r['word_moves']}; "
          f"{r['word_sign']}; zero crossing {r['beside_zero_crossing_phi']:+.3f}")
    for p in r["points"]:
        print(f"   phi {p['phi']:+.2f}  P_F {p['p_F']:.4f}  P_B {p['p_B']:.4f}  D {p['D']:+.4f}  SE {p['se']:.4f}")
    for side, v in r["beside_parabola"].items():
        print(f"   parabola P_{side}: highest at phi {v['highest_phi']}")
print("AP-1", ap1, "| weighted mean slope", f"{avg:+.4f} (SE {avg_se:.4f}, {avg / avg_se:+.2f} SE)")
print("vs record: differences", len(diffs), diffs[:5], "worst", worst)
