"""VS その35 item 2: the measured far CZ run on qiskit-aer with mid-circuit measurements and if_test.
  python vs_teleport_aer.py PROTO_ARM_ISA_DIR
Takes teleport_cz.circuit(d) (gates only; the X-read helpers already have their h) and puts each helper's measurement
right after the last gate on it (mid-circuit, own clbit), then the corrections as real-time conditionals: for every
helper in za_bits, `if_test(bit == 1): z(a)`; for every helper in zb_bits, `if_test(bit == 1): z(b)` (Z applied once
per 1-bit = Z^(XOR)). Then a and b are read in the basis of the test. Inputs and what CZ gives (noiseless, exact +-1):
  |+>|+>: <X_a Z_b> = +1, <Z_a X_b> = +1      |+>|0>: <X_a> = +1   |+>|1>: <X_a> = -1
  |0>|+>: <X_b> = +1                          |1>|+>: <X_b> = -1
Also the same without corrections, and, independent of za/zb: every assignment of each helper to {none, a, b, a and b}
is tried and the assignments passing all the tests are listed (my own derivation of za_bits / zb_bits).
Counts: CZ, CZ layers (per-qubit CZ timelines), measurements; and that no gate touches a helper after its measurement."""
import itertools, sys
from qiskit import QuantumCircuit, ClassicalRegister, QuantumRegister
from qiskit_aer import AerSimulator
sys.path.insert(0, sys.argv[1])
import teleport_cz as T

SIM = AerSimulator(method="statevector"); SHOTS = 2000
TESTS = [("++", "XZ", +1), ("++", "ZX", +1), ("+0", "XI", +1), ("+1", "XI", -1), ("0+", "IX", +1), ("1+", "IX", -1)]

def build(d, za, zb, inp, basis):
    g, *_ = T.circuit(d)
    a, b = 0, d; helpers = list(range(1, d))
    last = {}
    for i, ins in enumerate(g.data):
        for q in ins.qubits:
            last[g.find_bit(q).index] = i
    qr = QuantumRegister(d + 1); cm = ClassicalRegister(max(1, d - 1), "m"); co = ClassicalRegister(2, "o")
    qc = QuantumCircuit(qr, cm, co)
    for q, s in ((a, inp[0]), (b, inp[1])):
        if s in "+-": qc.h(q)
        if s in "1-": qc.x(q) if s == "1" else qc.z(q)
    clb = {h: cm[k] for k, h in enumerate(helpers)}
    for i, ins in enumerate(g.data):
        qc.append(ins.operation, [qr[g.find_bit(q).index] for q in ins.qubits])
        for h in helpers:
            if last.get(h) == i:
                qc.measure(qr[h], clb[h])
    for h in za:
        with qc.if_test((clb[h], 1)): qc.z(a)
    for h in zb:
        with qc.if_test((clb[h], 1)): qc.z(b)
    for k, (q, B) in enumerate(((a, basis[0]), (b, basis[1]))):
        if B == "X": qc.h(q)
        qc.measure(qr[q], co[k])
    return qc

def expval(qc, basis):
    cnt = SIM.run(qc, shots=SHOTS, seed_simulator=7).result().get_counts()
    tot = 0
    for key, v in cnt.items():
        o = key.split()[0]                        # register "o" (added last) is the left word
        s = 1
        if basis[0] != "I" and o[-1] == "1": s = -s
        if basis[1] != "I" and o[-2] == "1": s = -s
        tot += s * v
    return tot / SHOTS

def run_tests(d, za, zb):
    return [expval(build(d, za, zb, i, B), B) for i, B, _ in TESTS]

for d in (2, 3, 4):
    g, za, zb, xm = T.circuit(d)
    helpers = list(range(1, d))
    ncz = sum(1 for x in g.data if x.operation.name == "cz")
    t = [0] * (d + 1); lay = 0
    for ins in g.data:
        if ins.operation.name == "cz":
            p, q = (g.find_bit(x).index for x in ins.qubits); L = max(t[p], t[q]) + 1; t[p] = t[q] = L; lay = max(lay, L)
    qc = build(d, za, zb, "++", "XZ")
    meas_at, after = {}, []
    for i, ins in enumerate(qc.data):
        nm = ins.operation.name; qs = [qc.find_bit(q).index for q in ins.qubits]
        if nm == "measure" and qs[0] in helpers: meas_at[qs[0]] = i
        elif any(q in meas_at for q in qs): after.append((nm, qs))
    print(f"d={d}: CZ {ncz} (d = {d}); CZ layers {lay}; mid-circuit measurements {len(meas_at)} (d - 1 = {d - 1}); "
          f"gates on a helper after its measurement: {after or 'none'}; za_bits {za}, zb_bits {zb}, X-read {xm}")
    got = run_tests(d, za, zb)
    print("  with corrections:    " + ", ".join(f"{i} <{B}> {v:+.3f} (CZ {w:+d})" for (i, B, w), v in zip(TESTS, got))
          + f": {'SAME AS CZ' if all(abs(v - w) < 1e-12 for (_, _, w), v in zip(TESTS, got)) else 'NOT CZ'}")
    got0 = run_tests(d, [], [])
    print("  without corrections: " + ", ".join(f"{i} <{B}> {v:+.3f}" for (i, B, w), v in zip(TESTS, got0))
          + f": {'SAME AS CZ' if all(abs(v - w) < 1e-12 for (_, _, w), v in zip(TESTS, got0)) else 'NOT CZ'}")
    passing = []
    for asg in itertools.product(("-", "a", "b", "ab"), repeat=len(helpers)):
        A = [h for h, s in zip(helpers, asg) if "a" in s]; B_ = [h for h, s in zip(helpers, asg) if "b" in s]
        if all(abs(v - w) < 1e-12 for (_, _, w), v in zip(TESTS, run_tests(d, A, B_))):
            passing.append((A, B_))
    print(f"  my search over {4 ** len(helpers)} assignments: passing {len(passing)}: "
          + "; ".join(f"Z on a from {A}, Z on b from {B_}" for A, B_ in passing)
          + f"; equal to teleport_cz's: {passing == [(sorted(za), sorted(zb))]}")
