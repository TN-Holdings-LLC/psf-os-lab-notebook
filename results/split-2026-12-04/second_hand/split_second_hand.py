#!/usr/bin/env python3
# Second hand on the 101-104 split night (results/split-2026-12-04), home VS, 2026-12-04: from split/job/raw_counts.json,
# split/job/manifest.json and the "measured" lists of split/runs/<name>.json only (no split1014.py): SQ-A, SQ-B with
# its curves, SQ-A', B' and C beside; and the CZ count of every circuit in split/job/circuits.qpy, counted here.
# Readings as declared in prereg/split_101_104_2026-12-04.md. The recorded score is read only at the end, to compare.
# usage: python split_second_hand.py NIGHT_DIR OUT.json
# Author: The Architect <love.os.architect@proton.me>
import io
import json
import math
import re
import sys

from qiskit import qpy

R, OUT = sys.argv[1], sys.argv[2]
S = f"{R}/split"
man = json.load(open(f"{S}/job/manifest.json"))
raw = json.load(open(f"{S}/job/raw_counts.json"))
cell = {c["cell"]: c["name"] for c in man["cells"]}
names = [cell[p["cell"]] for p in man["pubs"]]
rows = {r["pub"]: r["counts"] for r in raw["rows"]}
idx = {n: i for i, n in enumerate(names)}
out = {"names": names, "n": len(names), "shots": sorted({sum(rows[i].values()) for i in range(len(names))})}


def zq(name):
    """<Z> = P0 - P1 per measured physical qubit, its binomial variance, and the shots."""
    meas = json.load(open(f"{S}/runs/{name}.json"))["measured"]
    counts = rows[idx[name]]
    n = sum(counts.values())
    z = {}
    for k, q in enumerate(meas):
        ones = sum(c for key, c in counts.items() if key.replace(" ", "")[-1 - k] == "1")
        z[int(q)] = 1 - 2 * ones / n
    return {q: (v, (1 - v * v) / n) for q, v in z.items()}


Q = (101, 102, 103, 104)
TAU = {0: 0, 1: 723, 2: 1446, 3: 2892}
two = lambda d, se: abs(d) > 2 * se

# SQ-A: |1>'s <Z> at tau = 2 tau_M (tau3) minus at tau = 0; the same for |0>
sqa = {}
for q in Q:
    z1a, z1b = zq("a_wait_s1_tau0")[q], zq("a_wait_s1_tau3")[q]
    z0a, z0b = zq("a_wait_s0_tau0")[q], zq("a_wait_s0_tau3")[q]
    d1, se1 = z1b[0] - z1a[0], math.sqrt(z1a[1] + z1b[1])
    d0, se0 = z0b[0] - z0a[0], math.sqrt(z0a[1] + z0b[1])
    word = "NOT READ" if two(d0, se0) else "MOVES WITH THE WAIT" if d1 > 2 * se1 else "NO MOVE SEEN"
    sqa[q] = dict(d1=d1, se1=se1, d0=d0, se0=se0, word=word,
                  curve_s1={TAU[t]: zq(f"a_wait_s1_tau{t}")[q][0] for t in TAU},
                  curve_s0={TAU[t]: zq(f"a_wait_s0_tau{t}")[q][0] for t in TAU})
out["SQ_A"] = sqa

# SQ-B: per edge, the mean over its two ends of <Z> at k = 0 minus at k = 16 (SE: quadrature / 2)
sqb = {}
for e in ("101_102", "102_103", "103_104"):
    a, b = map(int, e.split("_"))
    z0, z16 = zq(f"b_cz_{e}_k0"), zq(f"b_cz_{e}_k16")
    d = ((z0[a][0] - z16[a][0]) + (z0[b][0] - z16[b][0])) / 2
    se = math.sqrt(z0[a][1] + z16[a][1] + z0[b][1] + z16[b][1]) / 2
    curve = {k: (zq(f"b_cz_{e}_k{k}")[a][0] + zq(f"b_cz_{e}_k{k}")[b][0]) / 2 for k in (0, 2, 4, 8, 16)}
    sqb[e] = dict(d=d, se=se, word="FALLS WITH CZ" if d > 2 * se else "NO FALL SEEN", curve=curve)
out["SQ_B"] = sqb

# SQ-A': DD minus no DD per qubit, pooled over the four (SE: quadrature / 4)
zd, zn = zq("a2_plus_dd"), zq("a2_plus_nodd")
per = {q: (zd[q][0] - zn[q][0], math.sqrt(zd[q][1] + zn[q][1])) for q in Q}
pd = sum(v[0] for v in per.values()) / 4
pse = math.sqrt(sum(v[1] ** 2 for v in per.values())) / 4
wd = lambda d, se: "RAISED BY DD" if d > 2 * se else "LOWERED BY DD" if d < -2 * se else "NO CHANGE SEEN"
out["SQ_A_prime"] = dict(per_qubit={q: dict(d=d, se=se, word=wd(d, se)) for q, (d, se) in per.items()},
                         pooled=dict(d=pd, se=pse, word=wd(pd, pse)))

# B' beside: neighbours |1> minus |0> at k = 16, per edge, the mean over the two ends
bp = {}
for e in ("101_102", "102_103", "103_104"):
    a, b = map(int, e.split("_"))
    s0, s1 = zq(f"b2_nb_{e}_s0"), zq(f"b2_nb_{e}_s1")
    bp[e] = dict(d=((s1[a][0] - s0[a][0]) + (s1[b][0] - s0[b][0])) / 2,
                 se=math.sqrt(s0[a][1] + s1[a][1] + s0[b][1] + s1[b][1]) / 2)
out["B_prime"] = bp

# C beside: e_q from 0000 and 1111
c_names = [n for n in names if n.startswith("c_")]
out["C_names"] = c_names
z0000 = zq(next(n for n in c_names if n.endswith("0000")))
z1111 = zq(next(n for n in c_names if n.endswith("1111")))
out["C_e_q"] = {q: (z0000[q][0] - z1111[q][0]) / 2 for q in Q}

# the CZ count of every circuit as sent, counted here
circs = qpy.load(io.BytesIO(open(f"{S}/job/circuits.qpy", "rb").read()))
cz = {n: circs[i].count_ops().get("cz", 0) for i, n in enumerate(names)}
want = {}
for n in names:
    m = re.fullmatch(r"b_cz_\d+_\d+_k(\d+)", n)
    want[n] = int(m.group(1)) if m else 16 if n.startswith("b2_") else 0
out["cz_counts"] = cz
out["cz_as_planned"] = {n: cz[n] == want[n] for n in names}
out["cz_all_as_planned"] = all(out["cz_as_planned"].values())

# compare with the record (read only now)
sc = json.load(open(f"{S}/score.json"))
out["record_score_keys"] = list(sc)
json.dump(out, open(OUT, "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k not in ("cz_counts", "cz_as_planned", "names")}, indent=1, default=str))
