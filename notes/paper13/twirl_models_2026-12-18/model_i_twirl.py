"""Explanation (i) of question 3 under the night's Pauli twirl: a computation, not a measurement (6 qubits, density
matrix). Conditions and context: this folder's README. Author The Architect (workplace, 2026-12-18).

    python notes/paper13/twirl_models_2026-12-18/model_i_twirl.py [--twirls 200] [--out FILE.json]

The step of notes/arrow_night_2026-12-09/model_check_density.py (R . Z . R, R = rx(sg x 0.25) on every qubit, Z = the
ZZ phases exp(-i sg 0.25 Z_q Z_q+1)) is written with explicit CZ: per bond exp(-i a ZZ) = CNOT(q, q+1) RZ_q+1(2a)
CNOT(q, q+1), CNOT = H CZ H. As in (i), after every step: a Z turn eps on every qubit, then amplitude damping g on
every qubit. F runs the step with sg = +1 s times, then with sg = -1 s times; B the other way round. Twirled: a random
Pauli pair (p, q) before every CZ and its image after (twirl_arrow.after_pauli), the same pairs by CZ index in F and B.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "gpu"))
from twirl_arrow import PAULIS, after_pauli  # noqa: E402  (the night's rule, imported unchanged)

n = 6
N = 2 ** n
I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], complex)
Y = np.array([[0, -1j], [1j, 0]])
Zm = np.diag([1, -1]).astype(complex)
Hm = np.array([[1, 1], [1, -1]], complex) / np.sqrt(2)
P1 = {"I": I2, "X": X, "Y": Y, "Z": Zm}
idx = np.arange(N)
bits = (idx[:, None] >> np.arange(n)) & 1
zsign = 1 - 2 * bits


def on(op, q):
    m = np.array([[1]], complex)
    for k in reversed(range(n)):
        m = np.kron(m, op if k == q else I2)
    return m


def cz(a, b):
    return np.diag(np.where((bits[:, a] & bits[:, b]) == 1, -1, 1).astype(complex))


def rx(t):
    return np.cos(t / 2) * I2 - 1j * np.sin(t / 2) * X


def rz(t):
    return np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])


def step_ops(sg):
    """The step as a list of (kind, operator): 'u' a one-qubit layer or gate, 'cz' a CZ (a, b)."""
    ops = []
    R = np.eye(N, dtype=complex)
    for q in range(n):
        R = on(rx(sg * 0.25), q) @ R
    ops.append(("u", R))
    a = sg * 0.25
    for q in range(n - 1):
        t = q + 1
        ops += [("u", on(Hm, t)), ("cz", (q, t)), ("u", on(Hm, t)), ("u", on(rz(2 * a), t)),
                ("u", on(Hm, t)), ("cz", (q, t)), ("u", on(Hm, t))]
    ops.append(("u", R))
    return ops


def amp_damp(rho, g):
    if g == 0:
        return rho
    K0 = np.array([[1, 0], [0, np.sqrt(1 - g)]], complex)
    K1 = np.array([[0, np.sqrt(g)], [0, 0]], complex)
    for q in range(n):
        A, B = on(K0, q), on(K1, q)
        rho = A @ rho @ A.conj().T + B @ rho @ B.conj().T
    return rho


def run(first, s, g, eps, pairs=None):
    """P(all 0) of the mirror that starts with sg = first; pairs: one (p, q) per CZ in order of the F circuit."""
    rho = np.zeros((N, N), complex)
    rho[0, 0] = 1
    E = np.diag(np.exp(-1j * eps / 2 * zsign.sum(1)))
    k = 0
    for sg in (first, -first):
        for _ in range(s):
            U = np.eye(N, dtype=complex)
            for kind, op in step_ops(sg):
                if kind == "u":
                    U = op @ U
                else:
                    a, b = op
                    if pairs is not None:
                        p, q = pairs[k]
                        U = on(P1[q], b) @ on(P1[p], a) @ U
                    U = cz(a, b) @ U
                    if pairs is not None:
                        p2, q2 = after_pauli(p, q)
                        U = on(P1[q2], b) @ on(P1[p2], a) @ U
                    k += 1
            U = E @ U
            rho = amp_damp(U @ rho @ U.conj().T, g)
    return rho[0, 0].real


def D(s, g, eps, pairs=None):
    return run(1, s, g, eps, pairs) - run(-1, s, g, eps, pairs)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--twirls", type=int, default=200)
    ap.add_argument("--seed", type=int, default=20261218)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    lines, out = [], dict(model="explanation (i): Z turn eps and amplitude damping g after every step; 6 qubits",
                          seed=a.seed, twirls=a.twirls, plain={}, twirled={})
    lines.append("# explanation (i), explicit CZ, 6 qubits, density matrix (a computation, not a measurement)")
    lines.append("M1: no Pauli (the model's D again):")
    for name, g, eps in (("relaxation only", 0.02, 0.0), ("Z turn only", 0.0, 0.1), ("relaxation + Z turn", 0.02, 0.1),
                         ("relaxation + Z turn, other sign", 0.02, -0.1)):
        ds = {s: D(s, g, eps) for s in (1, 2, 4)}
        out["plain"][name] = {str(s): v for s, v in ds.items()}
        lines.append(f"  {name:32s} " + " ".join(f"s{s} D={v:+.4f}" for s, v in ds.items()))
    rng = np.random.default_rng(a.seed)
    lines.append(f"M2: twirled, {a.twirls} random twirls (a Pauli pair before every CZ, its image after):")
    for name, g, eps in (("relaxation + Z turn", 0.02, 0.1), ("relaxation + Z turn, other sign", 0.02, -0.1)):
        out["twirled"][name] = {}
        parts = []
        for s in (1, 2, 4):
            ncz = 2 * 2 * s * (n - 1)
            vals = []
            for _ in range(a.twirls):
                pairs = [(PAULIS[u], PAULIS[v]) for u, v in rng.integers(0, 4, size=(ncz, 2))]
                vals.append(D(s, g, eps, pairs))
            vals = np.array(vals)
            dp = out["plain"][name][str(s)]
            se = float(vals.std(ddof=1) / np.sqrt(len(vals)))
            out["twirled"][name][str(s)] = dict(mean=float(vals.mean()), se=se, max_from_plain=float(np.abs(vals - dp).max()))
            parts.append(f"s{s} D={vals.mean():+.4f} (SE {se:.1e}; largest |twirl - plain| {np.abs(vals - dp).max():.1e})")
        lines.append(f"  {name:32s} " + "; ".join(parts))
    lines.append("Exact mean over all twirls: every twirled circuit is the plain circuit up to a global phase, because each")
    lines.append("Pauli pair sits right before and after its CZ with no error between them (CZ (p x q) CZ = +-(p' x q')),")
    lines.append("and (i)'s errors sit after the step; so the exact mean is the plain D, which the largest |twirl - plain|")
    lines.append("above shows to rounding.")
    lines.append("Beside, explanation (ii) (notes/coherent_cz_2026-12-17/exact_twirl_2026-12-17.json, 12 qubits, s = 2):")
    ex = json.load(open(os.path.join(HERE, "..", "..", "coherent_cz_2026-12-17", "exact_twirl_2026-12-17.json")))
    for e in ("0.05", "0.1"):
        lines.append(f"  Z turn {e} on both qubits of every CZ: plain D {ex['plain_' + e]:+.6f}, twirled D (exact mean) "
                     f"{ex[e]['D']:+.6f}")
    out["ii"] = {e: dict(plain=ex["plain_" + e], twirled=ex[e]["D"]) for e in ("0.05", "0.1")}
    text = "\n".join(lines)
    print(text)
    if a.out:
        json.dump(out, open(a.out, "w"), indent=1)
        open(os.path.splitext(a.out)[0] + ".txt", "w").write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
