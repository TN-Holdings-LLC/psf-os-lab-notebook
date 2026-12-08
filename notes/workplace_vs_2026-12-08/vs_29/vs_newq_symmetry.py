"""VS その29, beside: why the equalities of items 1 and 2 hold, checked numerically (exact statevectors).
(i) P(U^dag|0>)(x) = |<0|U|x>|^2, so it equals P(U|0>)(x) = |<x|U|0>|^2 when U^T = U. rx, rz, rzz are each equal to
    their transpose, so a step that reads the same forwards and backwards gives U^T = U. Test: max |U - U^T| over
    the matrix, for the main step, the control step, and a palindromic step with rz (rx .3, rzz .5, rz .4, rzz .5,
    rx .3), whose probabilities should then agree again.
(ii) Return probability: 0101..., 1010... and 00...0 are linked by X on every other qubit (rx unchanged, rzz -> its
    negative angle) plus symmetries of the step, so equal values are forced. Test with starts not linked that way:
    000000000001, 001101011100, 111000000000.
  python vs_newq_symmetry.py"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector
N = 12
def U(s, layers):
    qc = QuantumCircuit(N)
    for _ in range(s):
        for kind, ang in layers:
            if kind == "rzz":
                for i in range(N - 1): qc.rzz(ang, i, i + 1)
            else:
                for i in range(N): getattr(qc, kind)(ang, i)
    return qc
MAIN = [("rx", 0.25), ("rzz", 0.5), ("rx", 0.25)]
CTRL = [("rx", 0.25), ("rzz", 0.5), ("rz", 0.4), ("rx", 0.3)]
PAL = [("rx", 0.3), ("rzz", 0.5), ("rz", 0.4), ("rzz", 0.5), ("rx", 0.3)]
print("(i) max |U - U^T| and max |P(U|0>) - P(U^dag|0>)|, s = 2")
for name, L in (("main", MAIN), ("control", CTRL), ("palindrome with rz", PAL)):
    qc = U(2, L); M = Operator(qc).data
    dp = np.max(np.abs(Statevector(qc).probabilities() - Statevector(qc.inverse()).probabilities()))
    print(f"   {name}: |U - U^T| {np.max(np.abs(M - M.T)):.1e}; probabilities {dp:.1e}")
print("(ii) return probability, main step, s = 1, 2, 4, 6, 8")
for bits in ("000000000001", "001101011100", "111000000000", "010101010101", "000000000000"):
    qc0 = QuantumCircuit(N)
    for i, b in enumerate(bits):
        if b == "1": qc0.x(i)
    b0 = Statevector(qc0)
    vals = [abs(b0.inner(b0.evolve(U(s, MAIN)))) ** 2 for s in (1, 2, 4, 6, 8)]
    print(f"   q0..q11 = {bits}: " + ", ".join(f"{v:.3f}" for v in vals))
