# Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-17). Usage: python sentinel_first_diff.py <notebook checkout> [run name]; PYTHONPATH must hold psf-os and the notebook.
# Rebuild one run2d result in a temp dir and compare the sentinel record with the committed one, circuit by circuit.
import importlib.util, json, os, sys, tempfile
from collections import Counter
nb = sys.argv[1]; name = sys.argv[2]
spec = importlib.util.spec_from_file_location("reproduce", f"{nb}/reproduce.py")
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
from psf_os import device as Dv, user2d as U
from qiskit import qpy
run, dev_dir, circ = (os.path.join(R.ROOT, p) for p in R.REBUILD[name])
rep = json.load(open(os.path.join(run, "report.json"))); man = json.load(open(os.path.join(run, "job", "manifest.json")))
items = [(t, U.load(os.path.join(circ, f"{t}.qpy"))) for t in rep["tags"]]
f = "ksent_n40_D24-fold_rule"
with tempfile.TemporaryDirectory() as t:
    U.build_batch(Dv.Device.load(dev_dir), items, t, shots=man["shots"], max_seconds=10 ** 6)
    old = qpy.load(open(os.path.join(run, "runs", f + ".qpy"), "rb")); new = qpy.load(open(os.path.join(t, "runs", f + ".qpy"), "rb"))
    jo = json.load(open(os.path.join(run, "runs", f + ".json"))); jn = json.load(open(os.path.join(t, "runs", f + ".json")))
def flat(d, p=""):
    for k, v in d.items():
        if isinstance(v, dict): yield from flat(v, p + k + ".")
        else: yield p + k, v
fo, fn = dict(flat(jo)), dict(flat(jn))
print("json keys differing:", [k for k in sorted(set(fo) | set(fn)) if fo.get(k) != fn.get(k)][:20])
print("circuits", len(old), len(new))
for a, b in zip(old, new):
    ia = [(i.operation.name, tuple(a.find_bit(q).index for q in i.qubits), tuple(round(float(x), 12) for x in i.operation.params if isinstance(x, (int, float)))) for i in a.data]
    ib = [(i.operation.name, tuple(b.find_bit(q).index for q in i.qubits), tuple(round(float(x), 12) for x in i.operation.params if isinstance(x, (int, float)))) for i in b.data]
    print(a.name, len(ia), len(ib), dict(Counter(x[0] for x in ia)) == dict(Counter(x[0] for x in ib)))
    if ia != ib:
        d = next(k for k in range(min(len(ia), len(ib))) if ia[k] != ib[k]) if any(ia[k] != ib[k] for k in range(min(len(ia), len(ib)))) else None
        print("  first diff at", d, ia[d] if d is not None else "", "|", ib[d] if d is not None else "")
        print("  ops old", dict(Counter(x[0] for x in ia))); print("  ops new", dict(Counter(x[0] for x in ib)))
