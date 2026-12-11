#!/usr/bin/env python3
# Second hand on the size night of 2026-12-11 (prereg/size_night_2026-12-07.md, "The reading"), home VS.
# Reads only size/job/manifest.json, size/job/raw_counts.json and size/runs/*.json (name, chain, role, block); no code
# under gpu/. Bit strings: the rightmost character is classical bit 0 = the chain's first qubit (measured[j] is the
# qubit of classical bit j; checked equal to the chain here). The recorded size/score.json is read only at the end.
# Reading: per arrangement and n > 4, m(n) = mean over the interior qubits (two neighbours on the chain) of P(0);
# Delta = m(n) - m(4); SE: the interior qubits' binomial SEs in quadrature (divided by their number, as a mean),
# Delta's SE the two in quadrature; SAME PER QUBIT when |Delta| <= 2 SE, MORE LOSS AT LARGER n when Delta < -2 SE,
# LESS LOSS AT LARGER n when Delta > 2 SE. The blocks circuit: interior = positions 1 and 2 inside each block of 4,
# against n = 4. Beside: C = P(all 0) - product of the qubits' own P(0); the readout pair's interior means (P(0) on
# |0...0>, P(1) on |1...1>); the end qubits.
# usage: python size_second_hand.py SIZE_DIR OUT.json
# Author: The Architect <love.os.architect@proton.me>
import json
import math
import os
import sys

S, OUT = sys.argv[1], sys.argv[2]
man = json.load(open(os.path.join(S, "job", "manifest.json")))
raw = json.load(open(os.path.join(S, "job", "raw_counts.json")))
cell = {c["cell"]: c["name"] for c in man["cells"]}
names = [cell[p["cell"]] for p in man["pubs"]]
rows = {r["pub"]: r["counts"] for r in raw["rows"]}

C = {}
for i, nm in enumerate(names):
    run = json.load(open(os.path.join(S, "runs", nm + ".json")))
    chain, meas = run["chain"], run["measured"]
    assert meas == chain, nm
    counts = rows[i]
    n = sum(counts.values())
    p0 = []
    for j in range(len(meas)):
        zeros = sum(c for k, c in counts.items() if k.replace(" ", "")[-1 - j] == "0")
        p0.append(zeros / n)
    allzero = sum(c for k, c in counts.items() if set(k.replace(" ", "")) <= {"0"}) / n
    C[nm] = dict(run=run, shots=n, p0=p0, p_all0=allzero)


def interior_positions(nq, block=None):
    if block:
        return [b + j for b in range(0, nq, block) for j in (1, 2)]
    return list(range(1, nq - 1))


def mean_se(p, pos, shots):
    m = sum(p[i] for i in pos) / len(pos)
    se = math.sqrt(sum(p[i] * (1 - p[i]) / shots for i in pos)) / len(pos)
    return m, se


res = {}
for arr in ("A", "B"):
    base = None
    for key in [f"size_{arr}_n{n}_mirror" for n in (4, 8, 12, 16)] + [f"size_{arr}_n16_blocks4"]:
        c = C[key]
        run = c["run"]
        nq, block = run["n"], run.get("block")
        pos = interior_positions(nq, block)
        m, se = mean_se(c["p0"], pos, c["shots"])
        prod = 1.0
        for x in c["p0"]:
            prod *= x
        ro0, ro1 = C[f"size_{arr}_n{nq}_ro0"], C[f"size_{arr}_n{nq}_ro1"]
        row = dict(arrangement=arr, n=nq, interior_mean=m, se=se, ends=[c["p0"][0], c["p0"][-1]],
                   correlated_part=c["p_all0"] - prod, p_all=c["p_all0"],
                   readout_interior={"0": sum(ro0["p0"][i] for i in pos) / len(pos),
                                     "1": sum(1 - ro1["p0"][i] for i in pos) / len(pos)})
        if nq == 4 and not block:
            base = (m, se)
        else:
            d, dse = m - base[0], math.sqrt(se ** 2 + base[1] ** 2)
            row.update(delta=d, delta_se=dse, word="SAME PER QUBIT" if abs(d) <= 2 * dse else
                       "MORE LOSS AT LARGER n" if d < 0 else "LESS LOSS AT LARGER n")
        res[key] = row

# S-1: at n = 16, MORE LOSS in both arrangements and SAME PER QUBIT for the blocks in both
s1 = all(res[f"size_{a}_n16_mirror"]["word"] == "MORE LOSS AT LARGER n" for a in "AB") and \
     all(res[f"size_{a}_n16_blocks4"]["word"] == "SAME PER QUBIT" for a in "AB")


# compare with the record (read only now)
def walk(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in a or k not in b:
                out.append(f"{path}.{k} missing ({'mine' if k not in a else 'record'})")
            else:
                walk(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", out)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if abs(a - b) > 1e-12:
            out.append(f"{path}: mine {a!r} record {b!r} (diff {a - b:.3e})")
    elif a != b:
        out.append(f"{path}: mine {a!r} record {b!r}")


rec = json.load(open(os.path.join(S, "score.json")))
diffs = []
walk(res, rec, "score", diffs)
worst = 0.0
for k in res:
    for f in ("interior_mean", "se", "delta", "delta_se", "correlated_part", "p_all"):
        if f in res[k] and f in rec.get(k, {}):
            worst = max(worst, abs(res[k][f] - rec[k][f]))

# beside: qubit 90; chain positions 1-2 across n; the blocks' 8 interior positions, whole chain minus blocks
beside = {}
q90 = {}
for nm, c in C.items():
    ch = c["run"]["chain"]
    if 90 in ch:
        q90[nm] = dict(role=c["run"]["role"], position=ch.index(90), p0=c["p0"][ch.index(90)],
                       se=math.sqrt(c["p0"][ch.index(90)] * (1 - c["p0"][ch.index(90)]) / c["shots"]))
beside["qubit_90"] = q90
pos12 = {}
for arr in "AB":
    b0 = mean_se(C[f"size_{arr}_n4_mirror"]["p0"], [1, 2], 4000)
    for key in [f"size_{arr}_n{n}_mirror" for n in (4, 8, 12, 16)] + [f"size_{arr}_n16_blocks4"]:
        c = C[key]
        m, se = mean_se(c["p0"], [1, 2], c["shots"])
        pos12[key] = dict(mean=m, se=se, minus_n4=m - b0[0], minus_n4_se=math.sqrt(se ** 2 + b0[1] ** 2))
beside["positions_1_2"] = pos12
blk = {}
for arr in "AB":
    w, b = C[f"size_{arr}_n16_mirror"], C[f"size_{arr}_n16_blocks4"]
    ch = w["run"]["chain"]
    for i in interior_positions(16, 4):
        sw = math.sqrt(w["p0"][i] * (1 - w["p0"][i]) / w["shots"])
        sb = math.sqrt(b["p0"][i] * (1 - b["p0"][i]) / b["shots"])
        blk[f"{arr} pos{i} q{ch[i]}"] = dict(whole=w["p0"][i], blocks=b["p0"][i], whole_minus_blocks=w["p0"][i] - b["p0"][i],
                                            se=math.sqrt(sw ** 2 + sb ** 2))
beside["blocks_interior_whole_minus_blocks"] = blk

out = dict(circuits=len(names), shots=sorted({c["shots"] for c in C.values()}), results=res, S_1="HELD" if s1 else "FAILS",
           vs_record=dict(differences=diffs, worst_abs=worst), beside=beside)
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for k, r in res.items():
    print(f"{k:22s} m {r['interior_mean']:.5f} se {r['se']:.5f}" + (f" delta {r['delta']:+.5f} ({r['delta_se']:.5f}) {r['word']}" if 'delta' in r else ""))
print("S-1", out["S_1"], "| differences vs record:", len(diffs), diffs[:5], "worst", worst)
