"""The exact twirled D: question 3's s = 2 circuits with the twirl's average of a Z turn on both qubits after every CZ,
as a density matrix (conditions X1, X2 in README.md, committed before this was run). No device.

The twirl's average of E = rz(eps) x rz(eps) after a CZ is the Pauli channel with weights c^4 (II), c^2 s^2 (ZI, IZ),
s^4 (ZZ), c = cos(eps / 2), s = sin(eps / 2).

    python notes/coherent_cz_2026-12-17/exact_twirl.py [--out FILE] [--json FILE]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import coherent_cz as CC                                    # noqa: E402  (the compiled circuits and gates)

N = CC.N
DIM = 2 ** N
SIGN = [1 - 2 * ((np.arange(DIM) >> q) & 1) for q in range(N)]     # Z's eigenvalue per basis state, qubit q


def left(rho, u, q):
    r = rho.reshape(DIM // (2 ** (q + 1)), 2, 2 ** q, DIM)
    return np.einsum("ab,ibjk->iajk", u, r).reshape(DIM, DIM)


def right(rho, u, q):
    r = rho.reshape(DIM, DIM // (2 ** (q + 1)), 2, 2 ** q)
    return np.einsum("ijbk,ab->ijak", r, u.conj()).reshape(DIM, DIM)


def one(rho, u, q):
    return right(left(rho, u, q), u, q)


def merged(ops):
    """The same circuit with each qubit's run of one-qubit gates between CZs multiplied into one 2 x 2 matrix (only a
    faster order of the same products)."""
    pend, out = {}, []
    mats = {"rz": lambda p: CC.rz(p[0]), "sx": lambda p: CC.SX, "x": lambda p: CC.X}
    for name, qs, ps in ops:
        if name in mats:
            q = qs[0]
            pend[q] = mats[name](ps) @ pend.get(q, np.eye(2, dtype=complex))
        elif name == "cz":
            for q in qs:
                if q in pend:
                    out.append(("u", [q], pend.pop(q)))
            out.append((name, qs, ps))
        else:
            raise ValueError(name)
    for q, m in sorted(pend.items()):
        out.append(("u", [q], m))
    return out


def run(ops, eps):
    ops = merged(ops)
    rho = np.zeros((DIM, DIM), complex)
    rho[0, 0] = 1
    c, s = math.cos(eps / 2), math.sin(eps / 2)
    w0, w1, w2 = c ** 4, c ** 2 * s ** 2, s ** 4
    for name, qs, ps in ops:
        if name == "u":
            rho = one(rho, ps, qs[0])
        elif name == "cz":
            a, b = qs
            sg = np.where(CC.BIT[a] & CC.BIT[b], -1.0, 1.0)
            rho = rho * np.outer(sg, sg)
            if eps:
                za = np.outer(SIGN[a], SIGN[a])
                zb = np.outer(SIGN[b], SIGN[b])
                rho = rho * (w0 + w1 * za + w1 * zb + w2 * za * zb)
        else:
            raise ValueError(name)
    return float(rho[0, 0].real), float(np.trace(rho).real)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    circ = {f: CC.compiled(2, f) for f in "FB"}
    lines, out = [], {}
    p0 = [run(circ[f], 0.0)[0] for f in "FB"]
    x2 = all(abs(p - 1) < 1e-9 for p in p0)
    lines.append(f"X2 no error: P_F {p0[0]:.12f}, P_B {p0[1]:.12f}: {'PASS' if x2 else 'FAIL'}")
    tw = json.load(open(os.path.join(HERE, "out_2026-12-16.json")))["twirled"]
    want = {0.05: -2.88e-3, 0.1: -9.35e-3}
    x1 = True
    for eps in (0.05, 0.1):
        pf, tf = run(circ["F"], eps)
        pb, tb = run(circ["B"], eps)
        d = pf - pb
        w = tw[f"both_{eps}_s2"]
        same_vs = round(d, 5) == want[eps] or float(f"{d:.3g}") == want[eps]
        within = abs(w["D"] - d) <= 2 * w["se"]
        x1 &= same_vs and within
        out[str(eps)] = dict(F=pf, B=pb, D=d, trace_F=tf, trace_B=tb)
        lines.append(f"eps {eps}: exact twirled P_F {pf:.6f}, P_B {pb:.6f}, D {d:+.6f} (traces {tf:.9f}, {tb:.9f}); "
                     f"the second hand {want[eps]:+.2e}: {'same' if same_vs else 'DIFFERENT'}; the 200 twirls "
                     f"{w['D']:+.4f} (SE {w['se']:.4f}) within 2 SE: {within}")
    lines.append(f"X1: {'PASS' if x1 else 'FAIL'}")
    plain = json.load(open(os.path.join(HERE, "out_2026-12-16.json")))["plain"]
    for eps in (0.05, 0.1):
        r = plain[f"both_{eps}_s2"]
        lines.append(f"beside, plain (exact state vector, the same file as before): eps {eps}, s = 2: D {r['D']:+.6f}")
        out[f"plain_{eps}"] = r["D"]
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
    return 0 if (x1 and x2) else 1


if __name__ == "__main__":
    sys.exit(main())
