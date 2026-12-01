"""Time the heaviest circuit of a job before a dry run (workplace VS, 2026-12-01; workplace Claude's sono3, item 2).

Every circuit of JOB (job/circuits.qpy and job/manifest.json) is put on its touched qubits as dry3.py does
(RemoveBarriers, then psf_os.feedforward.compact); circuits over 28 qubits are left out (as dry3.py, which gives them
all-zero counts). The heaviest one (most qubits, then most operations) is sampled once on Aer's statevector with the
manifest's shots, and its seconds are printed. The time for every circuit is an estimate (a guess, not measured):
each circuit is scaled from the measured one by 2^qubits x operations.

  python tools/heaviest_circuit_time.py JOB_DIR [--json OUT]

Read only. Desk or pod; it never reaches a device.
"""
import argparse
import collections
import json
import os
import sys
import time

LIMIT = 28


def weights(circs):
    """[(qubits, operations, index, compacted circuit)] of the circuits at most LIMIT qubits wide, and the indices
    left out."""
    from psf_os import feedforward as FF
    from qiskit.transpiler.passes import RemoveBarriers
    kept, left = [], []
    for k, c in enumerate(circs):
        cc = FF.compact(RemoveBarriers()(c))
        if cc.num_qubits > LIMIT:
            left.append(k)
            continue
        kept.append((cc.num_qubits, cc.size(), k, cc))
    return kept, left


def heaviest(kept):
    return max(kept, key=lambda w: (w[0], w[1], -w[2]))


def estimate(kept, top, seconds):
    """Seconds for every kept circuit, scaled from the measured one by 2^qubits x operations (a guess)."""
    q0, o0 = top[0], max(top[1], 1)
    return sum(seconds * 2.0 ** (q - q0) * (o / o0) for q, o, _, _ in kept)


def run(job_dir):
    from qiskit import qpy
    from qiskit_aer import AerSimulator
    man = json.load(open(os.path.join(job_dir, "manifest.json")))
    circs = qpy.load(open(os.path.join(job_dir, "circuits.qpy"), "rb"))
    cname = {c["cell"]: c["name"] for c in man.get("cells", [])}
    kept, left = weights(circs)
    if not kept:
        return dict(circuits=len(circs), kept=0, left_out=left)
    top = heaviest(kept)
    t0 = time.time()
    AerSimulator(method="statevector").run(top[3], shots=man["shots"], seed_simulator=1).result()
    sec = time.time() - t0
    name = cname.get(man["pubs"][top[2]]["cell"], "") if top[2] < len(man.get("pubs", [])) else ""
    return dict(circuits=len(circs), kept=len(kept), left_out=left, shots=man["shots"],
                heaviest=dict(pub=top[2], name=name, qubits=top[0], operations=top[1], seconds=sec),
                by_qubits=dict(sorted(collections.Counter(q for q, _, _, _ in kept).items(), reverse=True)),
                estimate_all_seconds=estimate(kept, top, sec))


def report(r):
    if not r.get("kept"):
        return f"heaviest_circuit_time: {r['circuits']} circuits, none at most {LIMIT} qubits"
    h = r["heaviest"]
    return "\n".join([
        f"heaviest circuit: pub {h['pub']} {h['name']}, {h['qubits']} qubits, {h['operations']} operations: "
        f"{h['seconds']:.2f} s on Aer statevector ({r['shots']} shots)",
        f"circuits: {r['circuits']}; at most {LIMIT} qubits: {r['kept']} (by qubits {r['by_qubits']}); "
        f"left out over {LIMIT} qubits: {len(r['left_out'])}",
        f"every circuit, estimated (a guess, not measured; scaled by 2^qubits x operations): "
        f"{r['estimate_all_seconds']:.0f} s"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job_dir")
    ap.add_argument("--json")
    a = ap.parse_args()
    if not os.path.exists(os.path.join(a.job_dir, "circuits.qpy")):
        print(f"heaviest_circuit_time: no circuits.qpy in {a.job_dir}", file=sys.stderr)
        return 2
    r = run(a.job_dir)
    print(report(r))
    if a.json:
        with open(a.json, "w", encoding="utf-8", newline="\n") as f:
            json.dump(r, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
