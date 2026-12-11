"""Home model check after the size night of 2026-12-11 (read after the data; not a declared reading).

Question: with independent gate errors only (no crosstalk, no "size itself"), does an interior qubit of the
declared mirror return less in a longer chain than in a short one, and less in the whole n = 16 chain than in the
blocks-of-4 circuit? The declaration's existing-theory line said (1 + r^16) / 2 at every n, which ignores errors
on the neighbours spreading through the mirror's light cone.

Model: the declared circuits (gpu/newq_common.tfim_u and tfim_u_dagger, 2 steps, J = h = 0.25) on a straight
chain of n qubits, transpiled to cz/rz/sx/x; depolarizing error p2 after every cz, p1 after every sx/x; no readout
error, no idle error, no crosstalk. Aer, 8 000 shots per circuit. Without crosstalk the blocks circuit is four
independent n = 4 chains, so its block-interior qubits are given by the n = 4 chain (not simulated again).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "gpu"))
import newq_common as N  # noqa: E402
from qiskit import QuantumCircuit, transpile  # noqa: E402
from qiskit_aer import AerSimulator  # noqa: E402
from qiskit_aer.noise import NoiseModel, depolarizing_error  # noqa: E402

STEPS, SHOTS = 2, 8000


def mirror(n, block=None):
    ch = list(range(n))
    qc = QuantumCircuit(n, n)
    qc.compose(N.tfim_u(n, ch, STEPS, block=block), inplace=True)
    qc.barrier()
    qc.compose(N.tfim_u_dagger(n, ch, STEPS, block=block), inplace=True)
    qc.barrier()
    qc.measure(range(n), range(n))
    return transpile(qc, basis_gates=["cz", "rz", "sx", "x"], optimization_level=0)


def p0(counts, k):
    tot = sum(counts.values())
    return sum(v for key, v in counts.items() if key[-1 - k] == "0") / tot


def run(p2, p1):
    nm = NoiseModel()
    nm.add_all_qubit_quantum_error(depolarizing_error(p2, 2), ["cz"])
    nm.add_all_qubit_quantum_error(depolarizing_error(p1, 1), ["sx", "x"])
    sim = AerSimulator(noise_model=nm, seed_simulator=7)
    res = {}
    for n in (4, 8, 12, 16):
        res[n] = sim.run(mirror(n), shots=SHOTS).result().get_counts()
    k12 = (1, 2)
    kb = [k for k in range(16) if k % 4 in (1, 2)]
    m = lambda c, ks: sum(p0(c, k) for k in ks) / len(ks)
    print(f"p2 {p2}  p1 {p1}   (SE of a two-qubit mean about 0.002)", flush=True)
    print("  same qubits k = 1, 2:  n4 %.4f  n8 %.4f  n12 %.4f  n16 %.4f  (blocks = n4)"
          % (m(res[4], k12), m(res[8], k12), m(res[12], k12), m(res[16], k12)))
    print("  declared interior mean: " + "  ".join(
        "n%d %.4f" % (n, m(res[n], range(1, n - 1))) for n in (4, 8, 12, 16)))
    print("  block interiors, whole n16 minus blocks: %+.4f" % (m(res[16], kb) - m(res[4], k12)), flush=True)
    cz = mirror(4).count_ops().get("cz", 0), mirror(16).count_ops().get("cz", 0)
    print("  cz in n4 / n16 mirror:", cz)


if __name__ == "__main__":
    for p2, p1 in ((0.01, 0.0005), (0.005, 0.0003)):
        run(p2, p1)
