#!/usr/bin/env python3
# Second hand on the DD night (results/dd-night-2026-12-03b), home VS, 2026-12-03: from dd/job/raw_counts.json and
# dd/job/manifest.json only (no ohm_ruler_dd.py, no score5): the two arms split by the "_dd" suffix, raw W at t = 3,
# the t = 4 |0> mirror on physical 101 to 104, DQ2's R2; and five DD copies checked against their originals gate by
# gate. The recorded scores are read only at the end, to compare.
# usage: python dd_second_hand.py NIGHT_DIR OUT.json
# Author: The Architect <love.os.architect@proton.me>
import io
import json
import math
import sys
from collections import defaultdict

import numpy as np
from qiskit import qpy

R, OUT = sys.argv[1], sys.argv[2]
ARMS = ("A0", "A1", "A2")
out = {}

man = json.load(open(f"{R}/dd/job/manifest.json"))
raw = json.load(open(f"{R}/dd/job/raw_counts.json"))
circs = qpy.load(io.BytesIO(open(f"{R}/dd/job/circuits.qpy", "rb").read()))
cell = {c["cell"]: c["name"] for c in man["cells"]}
names = [cell[p["cell"]] + (f"#{p['point']}" if cell[p["cell"]].startswith("ksent") else "") for p in man["pubs"]]
rows = {r["pub"]: r["counts"] for r in raw["rows"]}
idx = {n: i for i, n in enumerate(names)}
dd = [n for n in names if n.split("#")[0].endswith("_dd")]
nodd = [n for n in names if not n.split("#")[0].endswith("_dd")]
out["pubs"] = dict(total=len(names), dd=len(dd), nodd=len(nodd),
                   every_dd_has_its_original=all(n.split("#")[0][:-3] + (("#" + n.split("#")[1]) if "#" in n else "")
                                                 in idx for n in dd),
                   interleaved=all(names[i + 1].split("#")[0] == names[i].split("#")[0] + "_dd"
                                   for i in range(0, len(names), 2) if not names[i].startswith("ksent")))
B = json.load(open(f"{R}/base/build.json"))
AL = json.load(open(f"{R}/base_answers"))
strs = B["strings"]


def window(t):
    return list(range(20, 20 + 2 * t - 1))


def measured(qc):
    return {qc.find_bit(i.qubits[0]).index: qc.find_bit(i.clbits[0]).index for i in qc.data if i.operation.name == "measure"}


def zs(name, phys):
    qc = circs[idx[name]]
    m = measured(qc)
    cl = [m[q] for q in phys]
    counts = rows[idx[name]]
    tot = sum(counts.values())
    z = np.zeros(len(cl))
    for key, c in counts.items():
        b = key.replace(" ", "")
        z += c * np.array([1 - 2 * int(b[-1 - k]) for k in cl])
    return z / tot, tot


# raw W at t = 3: ratio = mean (W_dev - W_exact)^2 / mean W_exact^2 over the 7 pairs (11-24's rule)
rawW = {}
for suf, arm in (("", "nodd"), ("_dd", "dd")):
    for a in ARMS:
        t, K = 3, 7
        wd, we = [], []
        for k in range(K):
            lab = {x: f"{a}_t{t}_L_{x}{k:02d}" for x in "sc"}
            it = B["items"][lab["s"]]
            ph = dict(zip(it["positions"], it["physical"]))
            wq = [ph[p] for p in window(t)]
            S, E = {}, {}
            for x in "sc":
                S[x] = zs(f"p2d_{lab[x]}{suf}", wq)[0].sum()
                E[x] = sum(AL["z"][lab[x]][str(q)] for q in wq)
            ms = sum(int(strs[f"s{k:02d}"][p]) for p in window(t))
            mc = sum(int(strs[f"c{k:02d}"][p]) for p in window(t))
            const = -(ms - mc) / 2
            wd.append(-(S["s"] - S["c"]) / 4 + const)
            we.append(-(E["s"] - E["c"]) / 4 + const)
        wd, we = np.array(wd), np.array(we)
        rawW[f"{arm} {a}_t3"] = float(np.mean((wd - we) ** 2) / np.mean(we ** 2))
out["raw_W_t3"] = rawW

# the t = 4 |0> mirror on physical 101 to 104
mir = {}
for suf, arm in (("", "nodd"), ("_dd", "dd")):
    for a in ARMS:
        z, n = zs(f"p2d_{a}_t4_L_s00_mirror{suf}", [101, 102, 103, 104])
        for q, v in zip((101, 102, 103, 104), z):
            mir[(arm, a, q)] = (float(v), n)
out["mirror_t4"] = {f"{arm} {a} q{q}": round(v[0], 4) for (arm, a, q), v in mir.items()}
out["mirror_t4_max"] = {arm: max(((v[0], f"{a} q{q}") for (ar, a, q), v in mir.items() if ar == arm)) for arm in ("nodd", "dd")}
out["mirror_t4_all_below_0.3"] = {arm: all(v[0] < 0.3 for (ar, a, q), v in mir.items() if ar == arm) for arm in ("nodd", "dd")}

# DQ2, R2: per qubit the mean over the three arms of (DD - no DD); SE: the three binomial SEs in quadrature / 3
r2 = {}
for q in (101, 102, 103, 104):
    diffs, var = [], 0.0
    for a in ARMS:
        z0, n0 = mir[("nodd", a, q)]
        z1, n1 = mir[("dd", a, q)]
        diffs.append(z1 - z0)
        var += (1 - z0 ** 2) / n0 + (1 - z1 ** 2) / n1
    d, se = float(np.mean(diffs)), math.sqrt(var) / 3
    r2[str(q)] = dict(diff=d, se=se, beyond_2se=abs(d) > 2 * se,
                      word="RAISED BY DD" if d > 2 * se else "LOWERED BY DD" if d < -2 * se else "NO CHANGE SEEN")
out["DQ2_R2"] = r2


# five DD copies against their originals, gate by gate (no tool check)
def per_qubit_ops(qc):
    seq = defaultdict(list)
    multi = []
    for ins in qc.data:
        nm = ins.operation.name
        qs = tuple(qc.find_bit(q).index for q in ins.qubits)
        if nm in ("barrier", "delay"):
            continue
        prm = tuple(round(float(p), 12) for p in ins.operation.params)
        for q in qs:
            seq[q].append((nm, prm, qs))
        if len(qs) > 1 or nm == "measure":
            multi.append((nm, qs))
    return seq, multi


def compare(orig, ddc):
    so, mo = per_qubit_ops(orig)
    sd, md = per_qubit_ops(ddc)
    res = dict(same_qubits=set(so) == set(sd), same_multi_order=mo == md)
    ok, extra_x, extra_other = True, 0, 0
    for q in so:
        a, b = so[q], sd.get(q, [])
        i = 0
        gap = 0
        for op in b:
            if i < len(a) and op == a[i]:
                if gap % 2:
                    ok = False          # an odd number of inserted X between two original operations
                gap = 0
                i += 1
            elif op[0] == "x":
                gap += 1
                extra_x += 1
            else:
                extra_other += 1
        if i != len(a) or gap % 2:
            ok = False
    res.update(original_ops_in_order=ok, inserted_x=extra_x, inserted_other=extra_other,
               delays=sum(1 for ins in ddc.data if ins.operation.name == "delay"))
    return res


picks = ["p2d_A0_t4_L_s00", "p2d_A2_t4_L_c05", "p2d_A1_t4_L_s00_mirror", "p2d_A1_t3_L_s03", "p2d_A2_t3_L_c00_smirror"]
out["dd_copies"] = {n: compare(circs[idx[n]], circs[idx[n + "_dd"]]) for n in picks}

# compare with the record (read only now)
rec = {}
for arm in ("nodd", "dd"):
    s3 = json.load(open(f"{R}/dd/arms/{arm}/scores3.json"))
    for a in ARMS:
        rec[f"{arm} {a}_t3"] = s3["cells"][f"{a}_t3_L"]["W_ratio"]
out["raw_W_vs_record_worst"] = max(abs(rawW[k] - rec[k]) for k in rec)
side = json.load(open(f"{R}/dd/dd_side.json"))
out["DQ2_record"] = side["dq"]["DQ2"]["R2"]
json.dump(out, open(OUT, "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
