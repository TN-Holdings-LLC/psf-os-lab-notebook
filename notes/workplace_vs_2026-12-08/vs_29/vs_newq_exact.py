"""VS その29 items 1 and 2, exact statevectors, no gpu/newq_common.py code.
12-qubit chain (open, 11 neighbour pairs). One step = rx(0.25) on all, rzz(0.5) on neighbours, rx(0.25) on all.
U = s steps; U^dagger = the steps in reverse order with every angle negated (U.inverse(), and also built by hand).
1: max over the 4096 outcomes of |P(U|0>) - P(U^dag|0>)| for s = 1, 2, 4, and for a control step
   rx(0.25), rzz(0.5), rz(0.4), rx(0.3) where the two should differ.
2: |<b|U^s|b>|^2 for b = 0101..., 1010..., 00...0, s = 1, 2, 4, 6, 8.
  python vs_newq_exact.py"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
N = 12

def step(qc, layers):
    for kind, ang in layers:
        if kind == "rzz":
            for i in range(N - 1):
                qc.rzz(ang, i, i + 1)
        else:
            for i in range(N):
                getattr(qc, kind)(ang, i)

def U(s, layers):
    qc = QuantumCircuit(N)
    for _ in range(s):
        step(qc, layers)
    return qc

def Udag_by_hand(s, layers):
    qc = QuantumCircuit(N)
    for _ in range(s):
        step(qc, [(k, -a) for k, a in reversed(layers)])
    return qc

MAIN = [("rx", 0.25), ("rzz", 0.5), ("rx", 0.25)]
CTRL = [("rx", 0.25), ("rzz", 0.5), ("rz", 0.4), ("rx", 0.3)]
print("1. max |P(U|0>) - P(U^dag|0>)| over 4096 outcomes")
for name, L in (("main step", MAIN), ("control step", CTRL)):
    for s in (1, 2, 4):
        p = Statevector(U(s, L)).probabilities()
        q1 = Statevector(U(s, L).inverse()).probabilities()
        q2 = Statevector(Udag_by_hand(s, L)).probabilities()
        print(f"   {name}, s = {s}: inverse() {np.max(np.abs(p - q1)):.1e}; by hand {np.max(np.abs(p - q2)):.1e}; "
              f"inverse() vs by hand {np.max(np.abs(q1 - q2)):.1e}")
print("2. return probability |<b|U^s|b>|^2 (main step)")
starts = {"0101... (q0 = 0, q1 = 1, ...)": "".join("01"[i % 2] for i in range(N)),
          "1010... (q0 = 1, q1 = 0, ...)": "".join("10"[i % 2] for i in range(N)),
          "00...0": "0" * N}
for label, bits in starts.items():
    qc0 = QuantumCircuit(N)
    for i, b in enumerate(bits):
        if b == "1":
            qc0.x(i)
    b0 = Statevector(qc0)
    vals = [abs(b0.inner(b0.evolve(U(s, MAIN)))) ** 2 for s in (1, 2, 4, 6, 8)]
    print(f"   {label}: " + ", ".join(f"s={s} {v:.3f}" for s, v in zip((1, 2, 4, 6, 8), vals)))
