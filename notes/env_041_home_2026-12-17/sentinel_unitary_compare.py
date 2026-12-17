# Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-17). Usage: python sentinel_unitary_compare.py <notebook checkout> [run name]; PYTHONPATH must hold psf-os and the notebook.
# Compare the recorded and rebuilt sentinel: per qubit, the product of one-qubit gates between two-qubit ops, up to phase.
import importlib.util, json, os, sys, tempfile
import numpy as np
nb = sys.argv[1]; name = sys.argv[2]
spec = importlib.util.spec_from_file_location("reproduce", f"{nb}/reproduce.py")
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
from psf_os import device as Dv, user2d as U, job as J
from qiskit import qpy
from qiskit.quantum_info import Operator
run, dev_dir, circ = (os.path.join(R.ROOT, p) for p in R.REBUILD[name])
rep = json.load(open(os.path.join(run, "report.json"))); man = json.load(open(os.path.join(run, "job", "manifest.json")))
print("recorded build env:", json.dumps(man.get("env") or man.get("build_env")))
print("here:", json.dumps(J.build_env()))
items = [(t, U.load(os.path.join(circ, f"{t}.qpy"))) for t in rep["tags"]]
f = "ksent_n40_D24-fold_rule"
with tempfile.TemporaryDirectory() as t:
    U.build_batch(Dv.Device.load(dev_dir), items, t, shots=man["shots"], max_seconds=10 ** 6)
    old = qpy.load(open(os.path.join(run, "runs", f + ".qpy"), "rb")); new = qpy.load(open(os.path.join(t, "runs", f + ".qpy"), "rb"))
def segs(c):
    cur, out = {}, []
    for i in c.data:
        qs = [c.find_bit(q).index for q in i.qubits]
        if len(qs) == 1 and i.operation.name not in ("measure", "barrier", "delay"):
            cur[qs[0]] = Operator(i.operation).data @ cur.get(qs[0], np.eye(2))
        else:
            for q in qs:
                out.append((q, cur.pop(q, np.eye(2))))
            out.append((i.operation.name, tuple(qs)))
    for q in sorted(cur): out.append((q, cur[q]))
    return out
tot = bad = 0; maxd = 0.0; ndiff_gate = 0
for a, b in zip(old, new):
    sa, sb = segs(a), segs(b)
    assert len(sa) == len(sb)
    for x, y in zip(sa, sb):
        if isinstance(x[1], np.ndarray):
            tot += 1
            ov = abs(np.trace(x[1].conj().T @ y[1])) / 2
            maxd = max(maxd, 1 - ov)
            if 1 - ov > 1e-9: bad += 1
        else:
            assert x == y, (x, y)
    ndiff_gate += sum(1 for i, j in zip(a.data, b.data) if i.operation.name != j.operation.name or [float(p) for p in i.operation.params] != [float(p) for p in j.operation.params])
print(f"{name}: one-qubit stretches {tot}, unequal up to phase {bad}, max 1-|overlap| {maxd:.2e}; two-qubit ops and order identical; gates differing {ndiff_gate}")
