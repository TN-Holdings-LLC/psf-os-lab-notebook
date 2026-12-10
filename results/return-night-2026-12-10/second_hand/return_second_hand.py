#!/usr/bin/env python3
# Second hand on the return night of 2026-12-10 (question 1; prereg/return_night_2026-12-07.md), home VS.
# Reads only ret/runs/*.json (start, start_bits, steps, chain, measured), ret/job/manifest.json, ret/job/raw_counts.json
# and ret/answers.json (with its sha256); none of gpu/return_night.py, newq_common.py, hyp_common.py, split1014.py.
# P_exact recomputed here with my own state vector: 12 qubits in chain order, one symmetric step = rx(0.25) on every
# qubit, rzz(0.5) on every neighbouring pair of the chain, rx(0.25) on every qubit (qiskit's gate definitions).
# Reading as declared: per start and s, P = the share of shots that return the start's bit string; read only when
# P_exact >= 10 / 2^12; FOLLOWS THE EXACT when |P - P_exact| <= 2 SE (binomial), BELOW / ABOVE THE EXACT otherwise.
# R-1: at s = 2, |0101...> or |1010...> ABOVE THE EXACT. The recorded score.json is read only at the end.
# usage: python return_second_hand.py RET_DIR OUT.json
# Author: The Architect <love.os.architect@proton.me>
import hashlib
import json
import math
import os
import sys

import numpy as np
from qiskit import QuantumCircuit, qpy
from qiskit.quantum_info import Statevector

R, OUT = sys.argv[1], sys.argv[2]
N = 12
THRESH = 10 / 2 ** N

man = json.load(open(os.path.join(R, "job", "manifest.json")))
raw = json.load(open(os.path.join(R, "job", "raw_counts.json")))
cell = {c["cell"]: c["name"] for c in man["cells"]}
names = [cell[p["cell"]] for p in man["pubs"]]
rows = {r["pub"]: r["counts"] for r in raw["rows"]}
ans_blob = open(os.path.join(R, "answers.json"), "rb").read()
ans_sha = hashlib.sha256(ans_blob).hexdigest()
ans_sha_file = open(os.path.join(R, "answers.sha256")).read().split()[0]
ans = json.loads(ans_blob)["circuits"]


def step_circuit(steps):
    qc = QuantumCircuit(N)
    for _ in range(steps):
        for q in range(N):
            qc.rx(0.25, q)
        for q in range(N - 1):
            qc.rzz(0.5, q, q + 1)
        for q in range(N):
            qc.rx(0.25, q)
    return qc


def p_exact(bits, steps):
    """|<start| U^steps |start>|^2, qubit i = chain position i (bits in chain order)."""
    idx = sum(int(b) << i for i, b in enumerate(bits))
    sv = Statevector.from_int(idx, 2 ** N).evolve(step_circuit(steps))
    return float(abs(sv.data[idx]) ** 2)


res = {}
for i, nm in enumerate(names):
    run = json.load(open(os.path.join(R, "runs", nm + ".json")))
    chain = run["chain"] if isinstance(run["chain"], list) else json.loads(run["chain"])
    meas = run["measured"] if isinstance(run["measured"], list) else json.loads(run["measured"])
    steps = int(run["steps"])
    # the start as sent: the qubits the circuit flips with x before anything else (read from the circuit itself);
    # checked against start_bits read both ways (the instruction says chain order; the circuits say the reverse)
    qc = qpy.load(open(os.path.join(R, "runs", nm + ".qpy"), "rb"))[0]
    flipped = {qc.find_bit(ins.qubits[0]).index for ins in qc.data if ins.operation.name == "x"}
    bits = "".join("1" if q in flipped else "0" for q in chain)      # chain order, as sent
    sb = run["start_bits"]
    order_note = ("start_bits in chain order" if sb == bits else
                  "start_bits reversed (rightmost = chain position 0)" if sb[::-1] == bits else "start_bits differs")
    want = [bits[chain.index(q)] for q in meas]          # the start's bit for classical bit j
    counts = rows[i]
    n = sum(counts.values())
    back = 0
    per_q = np.zeros(len(meas))
    for key, c in counts.items():
        k = key.replace(" ", "")
        got = [k[-1 - j] for j in range(len(meas))]
        if got == want:
            back += c
        per_q += c * np.array([g == w for g, w in zip(got, want)], float)
    p = back / n
    se = math.sqrt(p * (1 - p) / n)
    pe = p_exact(bits, steps)
    row = dict(start=run["start"], start_bits_record=sb, start_as_sent_chain_order=bits, start_bits_order=order_note,
               steps=steps, p=p, se=se, p_exact=pe,
               p_exact_answers=ans[nm]["p_exact"], per_qubit_returned={str(q): float(per_q[j] / n) for j, q in enumerate(meas)})
    if steps > 0:
        if pe >= THRESH:
            row["word"] = ("FOLLOWS THE EXACT" if abs(p - pe) <= 2 * se else "BELOW THE EXACT" if p < pe
                           else "ABOVE THE EXACT")
        else:
            row["word"] = "NOT READ (P_exact below 10 / 2^12)"
    res[nm] = row

r1 = any(res[f"ret_{s}_s2"].get("word") == "ABOVE THE EXACT" for s in ("alt01", "alt10"))

# compare with the record (read only now)
sc = json.load(open(os.path.join(R, "score.json")))["rows"]
cmp = {}
for nm, r in res.items():
    d = sc.get(nm, {})
    cmp[nm] = dict(p=abs(d.get("p", math.nan) - r["p"]), se=abs(d.get("se", math.nan) - r["se"]),
                   p_exact_vs_record=abs(d.get("p_exact", math.nan) - r["p_exact"]),
                   word_equal=d.get("word") == r.get("word"))
out = dict(answers_sha256=ans_sha, answers_sha256_file=ans_sha_file, answers_sha_ok=ans_sha == ans_sha_file,
           p_exact_vs_answers_worst=max(abs(r["p_exact"] - r["p_exact_answers"]) for r in res.values()),
           threshold=THRESH, rows=res, R_1="HELD" if r1 else "NOT HELD",
           vs_record=dict(worst_p=max(v["p"] for v in cmp.values()), worst_se=max(v["se"] for v in cmp.values()),
                          worst_p_exact=max(v["p_exact_vs_record"] for v in cmp.values()),
                          words_equal=all(v["word_equal"] for v in cmp.values()), per_row=cmp))
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k not in ("rows",)}, indent=1, ensure_ascii=False)[:3000])
for nm, r in res.items():
    print(f"{nm:20s} P {r['p']:.5f} SE {r['se']:.5f} P_exact {r['p_exact']:.5f} {r.get('word', '(readout)')}")
