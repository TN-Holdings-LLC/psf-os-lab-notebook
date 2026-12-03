"""Dry runs of gpu/ohm_ruler_dd.py's two-arm job (workplace Claude, 2026-12-03; author The Architect; never a device).

As notes/ohm_ruler3_2026-11-25/dry3.py (every circuit sampled on its active qubits, Aer statevector, the ring sentinel
not sampled), with two changes for the two arms:
  - a DD copy is sampled with the seed of its original (seed + 10007 x the original's pub index in build5's job), so
    that without noise the two arms can be compared count for count;
  - --states also compares each pair's final state vectors before measurement (measurements and barriers removed,
    delays dropped): the largest 1 - |<a|b>| over the pairs.
  --fake-fez  instead of the noise-free state vector, Aer with qiskit-ibm-runtime's FakeFez noise model on the full
              circuit (matrix product state; ILLUSTRATIVE: a local copy of a device's properties, not tonight's
              device; Aer adds no noise to idle time that is not written as a delay)

  --only t1,t3  sample only the records whose names hold one of these time steps (and the readout circuits); every
              other circuit gets all-zero counts, as the sentinel, so that score runs, and only the rows of the sampled
              time steps mean anything (for a run that cannot cover t = 4 in the time it has)

  python notes/dd_night_2026-12-03/dry_dd.py OUT_DD [--seed 1] [--states] [--fake-fez] [--only t1,t3]
"""
import argparse
import json
import os

import numpy as np
from qiskit import qpy

SUFFIX = "_dd"


def counts_of(bits_rows):
    counts = {}
    for row in bits_rows:
        counts[row] = counts.get(row, 0) + 1
    return counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=20261203)
    ap.add_argument("--states", action="store_true")
    ap.add_argument("--fake-fez", action="store_true")
    ap.add_argument("--only", default="", help="comma-separated time steps to sample, e.g. t1,t3 (default: all)")
    a = ap.parse_args()
    from psf_os import feedforward as FF
    from qiskit.transpiler.passes import RemoveBarriers
    from qiskit_aer import AerSimulator
    job = os.path.join(a.out, "job")
    man = json.load(open(os.path.join(job, "manifest.json")))
    info = json.load(open(os.path.join(a.out, "dd.json")))
    bman = json.load(open(os.path.join(info["base"], "job", "manifest.json")))
    base_k = {(bman["cells"][p["cell"]]["name"], p["point"]): k for k, p in enumerate(bman["pubs"])}
    circs = qpy.load(open(os.path.join(job, "circuits.qpy"), "rb"))
    if a.fake_fez:
        from qiskit_ibm_runtime.fake_provider import FakeFez
        sim = AerSimulator.from_backend(FakeFez(), method="matrix_product_state")
    else:
        sim = AerSimulator(method="statevector")
    rows, skipped, kinds = [], [], {}
    for k, (pb, c) in enumerate(zip(man["pubs"], circs)):
        name = man["cells"][pb["cell"]]["name"]
        orig = name[:-len(SUFFIX)] if name.endswith(SUFFIX) else name
        bk = base_k[(orig, pb["point"])]
        nb = c.num_clbits
        role = man["roles"].get(name)
        only = [x for x in a.only.split(",") if x]
        skip_t = only and role != "readout" and not any(f"_{x}_" in orig for x in only)
        if role == "sentinel" or skip_t:
            rows.append(dict(pub=k, counts={"0" * nb: man["shots"]}))
            skipped.append(k)
            continue
        if a.fake_fez:
            run_c = c
        else:
            run_c = FF.compact(RemoveBarriers()(c))
            if run_c.num_qubits > 28:
                rows.append(dict(pub=k, counts={"0" * nb: man["shots"]}))
                skipped.append(k)
                continue
        mem = sim.run(run_c, shots=man["shots"], memory=True, seed_simulator=a.seed + 10007 * bk).result().get_memory(0)
        rows.append(dict(pub=k, counts=counts_of(m.replace(" ", "") for m in mem)))
    same = sum(1 for k in range(0, len(rows), 1)
               if man["cells"][man["pubs"][k]["cell"]]["name"].endswith(SUFFIX)
               and rows[k]["counts"] == rows[k - 1]["counts"])
    states = None
    if a.states and not a.fake_fez:
        svsim = AerSimulator(method="statevector")

        def state(c):
            c = c.copy()
            c.save_statevector()
            return np.asarray(svsim.run(c).result().get_statevector())
        worst, n = 0.0, 0
        for k in range(1, len(circs)):
            name = man["cells"][man["pubs"][k]["cell"]]["name"]
            if not name.endswith(SUFFIX) or k in skipped:
                continue
            def prep(c):
                c2 = RemoveBarriers()(c)
                c2.remove_final_measurements()
                c3 = c2.copy_empty_like()
                for ins in c2.data:
                    if ins.operation.name != "delay":
                        c3.append(ins)
                return FF.compact(c3)
            x, y = prep(circs[k - 1]), prep(circs[k])
            if x.num_qubits != y.num_qubits or x.num_qubits > 24:
                continue
            f = abs(np.vdot(state(x), state(y)))
            worst = max(worst, 1 - f)
            n += 1
        states = dict(pairs=n, worst_one_minus_overlap=worst)
    tag = f"{'fakefez-mps' if a.fake_fez else 'noise-free'}-{a.seed}" + (f"-only-{a.only}" if a.only else "")
    json.dump(dict(job_id=f"local-dry-dd-{tag}", submitted="dry", local=True, backend=man["fetch"]["backend"],
                   simulator=f"aer; {tag} (ILLUSTRATIVE)", sentinel_not_sampled=skipped),
              open(os.path.join(job, "submission.json"), "w"), indent=1)
    json.dump(dict(fetched="dry", job_id=f"local-dry-dd-{tag}", status="DONE (dry)", rows=rows),
              open(os.path.join(job, "raw_counts.json"), "w"))
    print(f"{len(circs)} circuits; not sampled: {skipped}; {tag}; DD copies with the same counts as their original: "
          f"{same} of {len(circs) // 2}" + (f"; states: {states}" if states else ""))


if __name__ == "__main__":
    main()
