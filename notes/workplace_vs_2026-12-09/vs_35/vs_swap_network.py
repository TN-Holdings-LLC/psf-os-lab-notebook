"""VS その35 item 1: all-to-all rzz on a line by a swap network, written without proto/arm-isa/swap_network.py.
  python vs_swap_network.py
Fused gate on positions (p, p+1): rzz(t) then SWAP = CX(p->p+1) rz_{p+1}(t) CX(p+1->p) CX(p->p+1), each CX = h CZ h
(so 3 CZ). Layers 0..n-1: even layers act on bonds (0,1),(2,3),..., odd layers on (1,2),(3,4),... (odd-even
transposition). Check: the circuit's unitary equals REV . prod_{i<j} rzz_ij(t_ij) on the logical qubits (REV puts
logical k at position n-1-k), random t_ij; every pair meets once; the final order is reversed; CZ = 3 n(n-1)/2;
CZ layers (per-qubit CZ timelines) = 3 n. Then L = r^(2 CZ) at n = 12 for r = 0.9932 and 1 - 1.9e-3 (the high r is written so in records)."""
import math
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

def h(qc, q):
    qc.h(q)

def cx(qc, c, t):
    h(qc, t); qc.cz(c, t); h(qc, t)

def fused(qc, p, t):
    cx(qc, p, p + 1); qc.rz(t, p + 1); cx(qc, p + 1, p); cx(qc, p, p + 1)

def network(n, th):
    qc = QuantumCircuit(n); pos = list(range(n)); met = set()
    for layer in range(n):
        for p in range(layer % 2, n - 1, 2):
            i, j = pos[p], pos[p + 1]
            fused(qc, p, th[min(i, j), max(i, j)]); met.add((min(i, j), max(i, j)))
            pos[p], pos[p + 1] = j, i
    return qc, pos, met

def target(n, th):
    qc = QuantumCircuit(n)
    for i in range(n):
        for j in range(i + 1, n):
            qc.rzz(th[i, j], i, j)
    for k in range(n // 2):
        qc.swap(k, n - 1 - k)
    return qc

def cz_layers(qc):
    t = [0] * qc.num_qubits; top = 0
    for ins in qc.data:
        if ins.operation.name == "cz":
            a, b = (qc.find_bit(q).index for q in ins.qubits)
            L = max(t[a], t[b]) + 1; t[a] = t[b] = L; top = max(top, L)
    return top

rng = np.random.default_rng(35)
ok = True
for n in range(2, 11):
    th = rng.uniform(-math.pi, math.pi, (n, n))
    qc, pos, met = network(n, th)
    U = Operator(qc).data; T = Operator(target(n, th)).data
    k = np.argmax(np.abs(T.reshape(-1))); ph = U.reshape(-1)[k] / T.reshape(-1)[k]
    diff = np.max(np.abs(U - ph * T))
    ncz = sum(1 for x in qc.data if x.operation.name == "cz"); lay = cz_layers(qc)
    good = (diff < 1e-10 and abs(abs(ph) - 1) < 1e-10 and pos == list(range(n))[::-1]
            and len(met) == n * (n - 1) // 2 and ncz == 3 * n * (n - 1) // 2 and lay == (3 if n == 2 else 3 * n))
    ok &= good
    print(f"n={n:2d}: max |U - phase x target| {diff:.1e}; final order reversed {pos == list(range(n))[::-1]}; "
          f"pairs met {len(met)} of {n*(n-1)//2}; CZ {ncz} (3n(n-1)/2 = {3*n*(n-1)//2}); CZ layers {lay} (3n = {3*n}; n = 2 has one layer, 3): "
          f"{'PASS' if good else 'FAIL'}")
print("ALL PASS" if ok else "FAIL")
n = 12; ncz = 3 * n * (n - 1) // 2
print(f"n=12: fused gates {n*(n-1)//2}, CZ {ncz}, CZ layers {3*n}; L = r^(2 x {ncz}) = r^{2*ncz}: "
      + ", ".join(f"r {nm} -> {r ** (2 * ncz):.3f}" for nm, r in (("0.9932", 0.9932), ("1 - 1.9e-3", 1 - 1.9e-3)))
      + f"; rounded to 2 places {0.9932 ** (2*ncz):.2f}..{(1 - 1.9e-3) ** (2*ncz):.2f}")

# The split night's r without rounding, from its score.json (SQ-B z_by_k of 101-102 and 103-104, k = 0 and 16), my
# own reading: r = (mean z at 16 / mean z at 0)^(1/16) per edge. Only L is printed (r is kept to 4 places in records).
import json, sys
if len(sys.argv) > 1:
    sc = json.load(open(sys.argv[1]))
    rs = []
    for e in ("101-102", "103-104"):
        z = sc["SQ_B"][e]["z_by_k"]
        rs.append((sum(z["16"]) / 2 / (sum(z["0"]) / 2)) ** (1 / 16))
    lo, hi = min(rs), max(rs)
    print(f"split night r unrounded: rounds to {lo:.4f} and 1 - {round(1 - hi, 4):.1e}; L at n=12 = {lo ** 396:.3f}..{hi ** 396:.3f} "
          f"(2 places {lo ** 396:.2f}..{hi ** 396:.2f}); r giving L >= 0.475 needs r >= 1 - {1 - 0.475 ** (1/396):.2e}: "
          f"high r meets it {hi ** 396 >= 0.475}")
