"""Beside, not declared (2026-12-22): how much readout alone moves R on the echo night of 2026-12-21.
usage: python notes/echo_beside_2026-12-22/readout_only.py [RECORD] > out.txt
Reads the committed circuits, score.json and the readout job's readout.json; writes nothing into the record.
Workplace Claude; author The Architect. See README.md in this folder."""
import gzip
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def exact_probs(qc, chain):
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    idx = {q: i for i, q in enumerate(chain)}
    small = QuantumCircuit(len(chain))
    for x in qc.data:
        if x.operation.name in ("barrier", "delay", "measure"):
            continue
        qs = [qc.find_bit(b).index for b in x.qubits]
        small.append(x.operation, [idx[q] for q in qs])
    return Statevector(small).probabilities()      # index bit i = chain[i]


def p_all0_readout(p, chain, ro):
    n = len(chain)
    out = p.copy()
    for i, q in enumerate(chain):
        r = ro[str(q)]
        a0, a1 = r["p0_given_0"], 1.0 - r["p1_given_1"]          # P(read 0 | 0), P(read 0 | 1)
        bit = (np.arange(2 ** n) >> i) & 1
        out = out * np.where(bit == 0, a0, a1)
    return float(out.sum())


def main():
    from qiskit import qpy
    rec = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results", "echo-night-2026-12-21")
    runs = os.path.join(rec, "echo", "runs")
    ro = json.load(open(os.path.join(rec, "pre", "readout.json")))["qubits"]
    score = {r["name"]: r for r in json.load(open(os.path.join(rec, "echo", "score.json")))}
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in sorted(os.listdir(runs)) if f.endswith(".json")}
    pro, pex = {}, {}
    for nm, r in recs.items():
        qf = os.path.join(runs, r["export"]["qpy"])
        if not os.path.exists(qf) and os.path.exists(qf + ".gz"):
            qf += ".gz"                                   # the record keeps the circuits gzipped
        with (gzip.open(qf, "rb") if qf.endswith(".gz") else open(qf, "rb")) as fh:
            qc = qpy.load(fh)[0]
        p = exact_probs(qc, r["chain"])
        pex[nm] = float(p[0])
        pro[nm] = p_all0_readout(p, r["chain"], ro)
    chain = next(iter(recs.values()))["chain"]
    print("beside, not declared: readout alone (the night's readout job) on the echo night of 2026-12-21")
    print("chain qubits P(0|0) / P(1|1): " + ", ".join(
        f"{q} {ro[str(q)]['p0_given_0']:.3f}/{ro[str(q)]['p1_given_1']:.3f}" for q in chain))
    print("name, place, eps/pi, R_exact, R_readout_only, R_device (SE), (R_ro - R_exact)/SE, (R - R_exact)/SE, "
          "readout share of the excess, word")
    groups = {}
    for nm in sorted(score):
        s, r = score[nm], recs[nm]
        base = f"echo_t{r['depth']}_none_none_e0"
        assert abs(pex[nm] / pex[base] - s["R_exact"]) < 1e-9, nm      # the same exact R as the record's answers
        Rro = pro[nm] / pro[base]
        zro = (Rro - s["R_exact"]) / s["se"]
        z = (s["R"] - s["R_exact"]) / s["se"]
        share = (Rro - s["R_exact"]) / (s["R"] - s["R_exact"]) if abs(s["R"] - s["R_exact"]) > 1e-12 else float("nan")
        groups.setdefault((r["place"], s["word"]), []).append((zro, z))
        flag = " <" if s["word"] == "ABOVE THE EXACT" else ""
        print(f"  {nm}: {r['place']}, {s['eps_over_pi']:.4f}, {s['R_exact']:.4f}, {Rro:.4f}, {s['R']:.4f} "
              f"({s['se']:.4f}), {zro:+.2f}, {z:+.2f}, {share:.2f}, {s['word']}{flag}")
    print("by place and word: mean (R_ro - R_exact)/SE, mean (R - R_exact)/SE, n")
    for k in sorted(groups):
        v = groups[k]
        print(f"  {k[0]} {k[1]}: {np.mean([a for a, _ in v]):+.2f}, {np.mean([b for _, b in v]):+.2f}, {len(v)}")


if __name__ == "__main__":
    main()
