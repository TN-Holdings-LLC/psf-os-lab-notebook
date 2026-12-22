"""Check that runs/<name>.qpy (read by xx_check.py) holds the same gates as the circuit of that name in job/circuits.qpy.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-22)
"""
import sys

from qiskit import qpy


def gates(qc):
    return [(i.operation.name, [float(p) for p in i.operation.params], [qc.find_bit(q).index for q in i.qubits],
             [qc.find_bit(c).index for c in i.clbits]) for i in qc.data]


d = sys.argv[1]
job = {qc.name: qc for qc in qpy.load(open(d + "/job/circuits.qpy", "rb"))}
for n in ("p2d_N33_th0785_s04", "p2d_N33_th0785_s08", "p2d_N33_th0785_s12"):
    r = qpy.load(open(f"{d}/runs/{n}.qpy", "rb"))[0]
    print(n, "same gates as job/circuits.qpy:", gates(r) == gates(job[n + "-0"]), len(r.data))
