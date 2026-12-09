#!/usr/bin/env python3
# Second hand on the time-direction night of 2026-12-09 (prereg/arrow_night_2026-12-07.md), home VS.
# Reads only arrow/runs/*.json (place, steps, first, measured), arrow/job/manifest.json, arrow/job/raw_counts.json and,
# for the circuit check, arrow/runs/*.qpy and the device record's instruction lengths (no error number); none of
# gpu/arrow_night.py, gpu/newq_common.py, gpu/split1014.py. The recorded arrow/score.json is read only at the end.
# Reading as declared: per place and steps, D = P_F(all 0) - P_B(all 0), SE the two binomial SEs in quadrature;
# SAME BOTH WAYS when |D| <= 2 SE, FORWARD FIRST RETURNS MORE when D > 2 SE, BACKWARD FIRST RETURNS MORE when D < -2 SE.
# usage: python arrow_second_hand.py ARROW_DIR DEV_JSON OUT.json
# Author: The Architect <love.os.architect@proton.me>
import glob
import json
import math
import os
import sys

from qiskit import qpy

A, DEV, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
man = json.load(open(os.path.join(A, "job", "manifest.json")))
raw = json.load(open(os.path.join(A, "job", "raw_counts.json")))
cell = {c["cell"]: c["name"] for c in man["cells"]}
names = [cell[p["cell"]] for p in man["pubs"]]
rows = {r["pub"]: r["counts"] for r in raw["rows"]}

circ = {}
for i, nm in enumerate(names):
    run = json.load(open(os.path.join(A, "runs", nm + ".json")))
    meas = run["measured"] if isinstance(run["measured"], list) else json.loads(run["measured"])
    counts = rows[i]
    n = sum(counts.values())
    allzero = sum(c for k, c in counts.items() if set(k.replace(" ", "")) <= {"0"})
    per_q = {}
    for j, q in enumerate(meas):
        zeros = sum(c for k, c in counts.items() if k.replace(" ", "")[-1 - j] == "0")
        per_q[int(q)] = zeros / n
    circ[(run["place"], int(run["steps"]), run["first"])] = dict(name=nm, n=n, p_all0=allzero / n, per_q=per_q,
                                                                  measured=meas)

res = {}
for (place, s) in sorted({(p, s) for p, s, _ in circ}):
    f, b = circ[(place, s, "F")], circ[(place, s, "B")]
    pF, pB = f["p_all0"], b["p_all0"]
    D = pF - pB
    se = math.sqrt(pF * (1 - pF) / f["n"] + pB * (1 - pB) / b["n"])
    word = ("SAME BOTH WAYS" if abs(D) <= 2 * se else "FORWARD FIRST RETURNS MORE" if D > 0
            else "BACKWARD FIRST RETURNS MORE")
    res[f"{place}_s{s}"] = dict(place=place, steps=s, p_F=pF, p_B=pB, D=D, se=se, word=word,
                                per_qubit_returned={str(q): dict(F=f["per_q"][q], B=b["per_q"][q],
                                                                 F_minus_B=f["per_q"][q] - b["per_q"][q])
                                                    for q in f["per_q"]})

# the circuits: CZ count, one-qubit gate count, and length (as late as possible is not needed: the critical path with
# the record's instruction lengths, barriers as synchronisation points)
dev = json.load(open(DEV))
def find_lengths(d):
    """Instruction lengths in dt from the device record: look for a mapping gate -> qubits -> length."""
    for key in ("durations", "instruction_durations", "lengths"):
        if key in d:
            return d[key]
    for v in d.values():
        if isinstance(v, dict):
            r = find_lengths(v)
            if r is not None:
                return r
    return None


LEN = find_lengths(dev)


def length_of(op, qs):
    if op == "rz":
        return 0          # a frame change, no time
    if op == "delay":
        return None
    if LEN is None:
        return None
    t = LEN.get(op)
    if isinstance(t, dict):
        key = ",".join(map(str, qs))
        alt = ",".join(map(str, reversed(qs)))
        return t.get(key, t.get(alt, t.get(str(qs[0]))))
    return t


def span(qc):
    busy = {}
    for ins in qc.data:
        nm = ins.operation.name
        qs = [qc.find_bit(q).index for q in ins.qubits]
        start = max([busy.get(q, 0) for q in qs] + [0])
        if nm == "barrier":
            for q in qs:
                busy[q] = start
            continue
        d = int(ins.operation.params[0]) if nm == "delay" else length_of(nm, qs)
        if d is None:
            return None
        for q in qs:
            busy[q] = start + d
    return max(busy.values()) if busy else 0


checks = {}
for (place, s, first), c in circ.items():
    qc = qpy.load(open(os.path.join(A, "runs", c["name"] + ".qpy"), "rb"))[0]
    ops = qc.count_ops()
    oneq = sum(v for k, v in ops.items() if k in ("rz", "sx", "x"))
    checks.setdefault(f"{place}_s{s}", {})[first] = dict(cz=ops.get("cz", 0), one_qubit=oneq, sx=ops.get("sx", 0),
                                                         x=ops.get("x", 0), rz=ops.get("rz", 0),
                                                         delay=ops.get("delay", 0), span_dt=span(qc))
for k, v in checks.items():
    v["same_cz"] = v["F"]["cz"] == v["B"]["cz"]
    v["same_one_qubit"] = v["F"]["one_qubit"] == v["B"]["one_qubit"]
    v["same_span"] = v["F"]["span_dt"] == v["B"]["span_dt"] if v["F"]["span_dt"] is not None else None

sc = json.load(open(os.path.join(A, "score.json")))
cmp = {}
for k, r in res.items():
    d = sc.get(k, {})
    cmp[k] = dict(word_equal=d.get("word") == r["word"],
                  worst=max(abs(d.get(x, float("nan")) - r[x]) for x in ("p_F", "p_B", "D", "se")))
out = dict(shots=sorted({c["n"] for c in circ.values()}), n_circuits=len(names), lengths_found=LEN is not None,
           results=res, circuits=checks, vs_record=cmp,
           record_signs={k: v for k, v in sc.items() if k.startswith("sign")})
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k != "results"}, indent=1, ensure_ascii=False))
for k, r in res.items():
    print(k, f"pF {r['p_F']:.4f} pB {r['p_B']:.4f} D {r['D']:+.4f} SE {r['se']:.4f} {r['word']}")
