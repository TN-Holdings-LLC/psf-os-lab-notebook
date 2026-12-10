"""VS その37 item 2: arrow_phase's phi = 0 circuits against arrow_night's s = 2 circuits, operation by operation.
  python vs_qpy_compare.py OUT_P_RUNS OUT_A_RUNS [NIGHT_RUNS_DIR_WITH_QPY_GZ]
An operation = (name, physical qubit indices, clbit indices, parameters rounded to 12 places, duration and unit).
Compared: phase_<pl>_s2_p0000_<o>.qpy against arrow_<pl>_s2_<o>.qpy for pl in A, B and o in F, B; beside, phi = +0.1
against phi = 0 (what the added turn changes), and the measured qubits (the chain) against question 3's night record."""
import gzip, io, os, sys
from collections import Counter
from qiskit import qpy

def ops(path):
    data = gzip.open(path).read() if path.endswith(".gz") else open(path, "rb").read()
    c = qpy.load(io.BytesIO(data))[0]
    out = []
    for ins in c.data:
        o = ins.operation
        prm = tuple(round(float(p), 12) for p in o.params) if o.params else ()
        out.append((o.name, tuple(c.find_bit(q).index for q in ins.qubits), tuple(c.find_bit(b).index for b in ins.clbits),
                    prm, getattr(o, "duration", None), getattr(o, "unit", None)))
    return out

P, A = sys.argv[1], sys.argv[2]; night = sys.argv[3] if len(sys.argv) > 3 else None
allsame = True
for pl in "AB":
    for o in "FB":
        x = ops(os.path.join(P, f"phase_{pl}_s2_p0000_{o}.qpy")); y = ops(os.path.join(A, f"arrow_{pl}_s2_{o}.qpy"))
        same = x == y; allsame &= same
        first = next((i for i, (u, v) in enumerate(zip(x, y)) if u != v), None)
        meas = [q[0] for (nm, q, *_ ) in x if nm == "measure"]
        print(f"place {pl} {o}: phi=0 {len(x)} ops, arrow s=2 {len(y)} ops: {'SAME' if same else f'DIFFERENT (first at {first})'}; "
              f"ops {dict(Counter(t[0] for t in x))}; measured {meas}")
        if night:
            z = ops(os.path.join(night, f"arrow_{pl}_s2_{o}.qpy.gz"))
            mz = [q[0] for (nm, q, *_ ) in z if nm == "measure"]
            print(f"    question 3's night record arrow_{pl}_s2_{o}: {len(z)} ops; measured qubits the same {mz == meas}; "
                  f"ops the same as phi=0 {z == x}")
        p1 = ops(os.path.join(P, f"phase_{pl}_s2_p0100_{o}.qpy"))
        cx, c1 = Counter(t[0] for t in x), Counter(t[0] for t in p1)
        nonrz = [t for t in x if t[0] != "rz"] == [t for t in p1 if t[0] != "rz"]
        print(f"    phi=+0.1 beside: {len(p1)} ops; counts change {dict((k, c1[k] - cx[k]) for k in c1 | cx if c1[k] != cx[k])}; "
              f"non-rz operations the same {nonrz}")
print("phi = 0 against arrow_night s = 2, all four:", "SAME" if allsame else "DIFFERENT")
