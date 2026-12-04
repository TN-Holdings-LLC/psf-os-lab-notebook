#!/usr/bin/env python3
"""The split night's last check (beside, never a word): do the night's own slopes, applied to the t = 4 |0> mirror's
waits and CZ counts, give the mirror's low values on 101-104?

Author: The Architect. Home Claude, 2026-12-04 (the owner: "計算して"). Reads only the project's records:
results/split-2026-12-04/split/score.json (the night's own circuits), the DD night's mirror circuits (CZ per edge,
results/dd-night-2026-12-03b/base/runs) and the facts table of the declaration (idle dt). No calibration number.

The model is local and simple (guess, not measured, that it fits): for qubit q,
  Z_true(q) = prod over the mirror's edges at q of f_e(q)^n_e  x  exp(-idle_q / T1_q)
  Z_obs(q)  = Z_true x (p0|0 + p1|1 - 1) + (p0|0 - p1|1)          (readout from C)
f_e(q) = (Z_q at k = 16 / Z_q at k = 0)^(1/16) from B on the two good edges; the two edges B did not measure
(101-116, 104-105) take the qubit's measured good edge's f (guess). On 102-103, whose curve is not of that form,
Z_q at the mirror's CZ count is read off B's curve (linear between the measured k) and divided by Z_q at k = 0.
T1_q from A: P1 = (1 - Z) / 2 of the |1> preparation at tau = 0 and 2 tau_M (2 892 dt = 11.568 us).
"""
import json, math, sys
R = "results/split-2026-12-04/split/score.json"
s = json.load(open(R))
DT = 4e-9
ks = [0, 2, 4, 8, 16]
def zk(edge, q, k):
    z = s["SQ_B"][edge]["z_by_k"]
    end = 0 if int(edge.split("-")[0]) == q else 1
    pts = [(kk, z[str(kk)][end]) for kk in ks]
    for (k0, z0), (k1, z1) in zip(pts, pts[1:]):
        if k0 <= k <= k1:
            return z0 + (z1 - z0) * (k - k0) / (k1 - k0)
    raise ValueError(k)
def f_good(edge, q):
    return (zk(edge, q, 16) / zk(edge, q, 0)) ** (1 / 16)
T1 = {}
for q in (101, 102, 103, 104):
    z1 = s["SQ_A"][str(q)]["z1"]
    p0, p3 = (1 - z1[0]) / 2, (1 - z1[3]) / 2
    T1[q] = 2892 * DT / math.log(p0 / p3)
C = s["beside"]["C"]
CZ = {"A0": {"101-102": 8, "101-116": 4, "102-103": 8, "103-104": 12, "104-105": 12},
      "A1": {"101-102": 12, "101-116": 6, "102-103": 12, "103-104": 18, "104-105": 18}}
CZ["A2"] = CZ["A1"]
IDLE = {"A0": {101: 560, 102: 416, 103: 312, 104: 248}, "A1": {101: 990, 102: 756, 103: 612, 104: 498}}
IDLE["A2"] = IDLE["A1"]
OBS = {"A0": {101: 0.018, 102: 0.144, 103: 0.108, 104: -0.044}, "A1": {101: 0.206, 102: 0.124, 103: 0.146, 104: -0.092},
       "A2": {101: 0.290, 102: 0.030, 103: 0.212, 104: -0.144}}   # DD night, no-DD arm (results/dd-night-2026-12-03b)
good = {101: "101-102", 102: "101-102", 103: "103-104", 104: "103-104"}
rows = []
print("T1 from A (us):", {q: round(t * 1e6, 1) for q, t in T1.items()})
print("arm qubit | CZ part  wait part  readout -> model | observed (DD night, no DD)")
for arm in ("A0", "A1", "A2"):
    for q in (101, 102, 103, 104):
        cz = 1.0
        for e, n in CZ[arm].items():
            a, b = map(int, e.split("-"))
            if q not in (a, b):
                continue
            if e == "102-103":
                cz *= zk(e, q, n) / zk(e, q, 0)
            elif e in s["SQ_B"]:
                cz *= f_good(e, q) ** n
            else:
                cz *= f_good(good[q], q) ** n
        w = math.exp(-IDLE[arm][q] * DT / T1[q])
        p00, p11 = C[str(q)]["p0_given_0000"], C[str(q)]["p1_given_1111"]
        zt = cz * w
        zo = zt * (p00 + p11 - 1) + (p00 - p11)
        rows.append(dict(arm=arm, q=q, cz=cz, wait=w, model=zo, observed=OBS[arm][q]))
        print(f"{arm} {q} | {cz:+.3f}  {w:.3f}  ({p00:.3f}, {p11:.3f}) -> {zo:+.3f} | {OBS[arm][q]:+.3f}")
json.dump(dict(T1_us={q: T1[q] * 1e6 for q in T1}, rows=rows,
               note="beside, never a word; a local model, guess, not measured, that it fits"),
          open("results/split-2026-12-04/last_check.json", "w"), indent=1)
