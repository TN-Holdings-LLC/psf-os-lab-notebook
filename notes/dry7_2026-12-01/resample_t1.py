"""t = 1 only, many shot seeds, no noise (workplace Claude, 2026-12-01; author The Architect). A beside check of
whether the t = 1 SE is short (the workplace VS's 20 noise-free runs: SD of d over runs / SE 1.50 and 1.34 in A1 and
A2; the workplace's 20: 0.88 and 1.08). One full noise-free run (dry3.py) gives the counts of every pub; then, per
seed, only the pubs whose record name holds "_t1_" are sampled again (Aer statevector, no noise, as dry3.py) and
score5 is run; ruler (d)'s d and se at t = 1 are kept. The t >= 3 pubs keep the base counts, which t = 1 does not use.

  python resample_t1.py RUN ANSWERS SEED0 N OUT.json      (RUN: a dry3.py + score5 run folder; it is rewritten)
"""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
from qiskit import qpy


def main():
    run, ans, seed0, n, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    from psf_os import feedforward as FF
    from qiskit.transpiler.passes import RemoveBarriers
    from qiskit_aer import AerSimulator
    job = os.path.join(run, "job")
    man = json.load(open(os.path.join(job, "manifest.json")))
    cname = {c["cell"]: c["name"] for c in man["cells"]}
    names = [cname[p["cell"]] for p in man["pubs"]]
    t1 = [k for k, nm in enumerate(names) if "_t1_" in nm]
    circs = qpy.load(open(os.path.join(job, "circuits.qpy"), "rb"))
    comp = {k: FF.compact(RemoveBarriers()(circs[k])) for k in t1}
    base = json.load(open(os.path.join(job, "raw_counts.json")))
    sim = AerSimulator(method="statevector")
    res = json.load(open(out)) if os.path.exists(out) else dict(t1_pubs=len(t1), runs=[])
    done = {r["seed"] for r in res["runs"]}
    nb = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the notebook root
    for s in range(seed0, seed0 + n):
        if s in done:
            continue
        rows = [dict(r) for r in base["rows"]]
        for k in t1:
            mem = sim.run(comp[k], shots=man["shots"], memory=True, seed_simulator=s * 7919 + 10007 * k).result().get_memory(0)
            counts = {}
            for m in mem:
                key = m.replace(" ", "")
                counts[key] = counts.get(key, 0) + 1
            rows[k] = dict(pub=k, counts=counts)
        json.dump(dict(base, rows=rows), open(os.path.join(job, "raw_counts.json"), "w"))
        p = subprocess.run([sys.executable, "gpu/ohm_ruler_night5.py", "score5", os.path.abspath(run), ans, "--tau", "0.3"],
                           cwd=nb, capture_output=True, text=True)
        if p.returncode:
            print(p.stderr[-500:]); sys.exit(1)
        c = json.load(open(os.path.join(run, "scores3.json")))["cells"]
        res["runs"].append(dict(seed=s, **{k: [c[k]["rulers"]["d"]["d"], c[k]["rulers"]["d"]["se"],
                                                c[k]["rulers"]["d"]["words"]["t"]] for k in c if "_t1_" in k}))
        json.dump(res, open(out, "w"))
    json.dump(dict(base), open(os.path.join(job, "raw_counts.json"), "w"))


if __name__ == "__main__":
    main()
