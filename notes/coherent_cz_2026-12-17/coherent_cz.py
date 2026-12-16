"""Question 3's circuits with a fixed Z turn on every CZ (no relaxation), exact state vectors; and the same twirled.
Conditions C1 to C4 are in README.md, committed before this was run. No device.

    python notes/coherent_cz_2026-12-17/coherent_cz.py [--out FILE] [--json FILE]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "gpu"))

N = 12
CHAIN = list(range(N))
STEPS = (1, 2, 4)
READINGS = ("both", "first", "second")
REF = {0.05: (-0.021, -0.077, -0.019), -0.05: (-0.021, -0.077, -0.019), 0.1: (-0.056, -0.113, -0.001)}
REF_DEVICE = {"A": (-0.030, -0.099, -0.085), "B": (-0.070, -0.199, -0.148)}
TWIRLS, SEED = 200, 1217


class Dev:                      # pair() reads num_qubits only
    num_qubits = N


def compiled(steps, first):
    import arrow_night as AN
    import hyp_common as H
    qc = AN.pair(Dev, CHAIN, steps, first)
    qc = H.to_device(qc)
    ops = []
    for x in qc.data:
        op = x.operation
        if op.name in ("barrier", "measure"):
            continue
        ops.append((op.name, [qc.find_bit(q).index for q in x.qubits], [float(p) for p in op.params]))
    return ops


# ---- a small exact state-vector simulator (little endian: qubit q is bit q of the index)
IDX = np.arange(2 ** N)
BIT = [(IDX >> q) & 1 for q in range(N)]
I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], complex)
Y = np.array([[0, -1j], [1j, 0]], complex)
Z = np.diag([1, -1]).astype(complex)
PAULI = {"I": I2, "X": X, "Y": Y, "Z": Z}
SX = 0.5 * np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]])


def rz(t):
    return np.diag([np.exp(-0.5j * t), np.exp(0.5j * t)])


def one(psi, m, q):
    psi = psi.reshape(-1, 2, 2 ** q)
    a, b = psi[:, 0, :].copy(), psi[:, 1, :].copy()
    return np.stack([m[0, 0] * a + m[0, 1] * b, m[1, 0] * a + m[1, 1] * b], axis=1).reshape(-1)


def cz(psi, a, b):
    return psi * np.where(BIT[a] & BIT[b], -1, 1)


def after_pauli(p1, p2):
    """CZ (p1 x p2) CZ = q1 x q2 up to a sign: X_a -> X_a Z_b, Z_a -> Z_a (and the same for b)."""
    xa, za = p1 in "XY", p1 in "ZY"
    xb, zb = p2 in "XY", p2 in "ZY"
    za2, zb2 = za ^ xb, zb ^ xa

    def name(x, z):
        return {(0, 0): "I", (1, 0): "X", (0, 1): "Z", (1, 1): "Y"}[(int(x), int(z))]
    return name(xa, za2), name(xb, zb2)


def run(ops, eps, reading, twirl=None):
    """P(all 0); twirl: a list of (p1, p2), one per CZ, in order."""
    psi = np.zeros(2 ** N, complex)
    psi[0] = 1
    k = 0
    for name, qs, ps in ops:
        if name == "rz":
            psi = one(psi, rz(ps[0]), qs[0])
        elif name == "sx":
            psi = one(psi, SX, qs[0])
        elif name == "x":
            psi = one(psi, X, qs[0])
        elif name == "cz":
            a, b = qs
            if twirl is not None:
                p1, p2 = twirl[k]
                psi = one(one(psi, PAULI[p1], a), PAULI[p2], b)
            psi = cz(psi, a, b)
            if eps:
                if reading in ("both", "first"):
                    psi = one(psi, rz(eps), a)
                if reading in ("both", "second"):
                    psi = one(psi, rz(eps), b)
            if twirl is not None:
                q1, q2 = after_pauli(p1, p2)
                psi = one(one(psi, PAULI[q1], a), PAULI[q2], b)
            k += 1
        else:
            raise ValueError(f"unexpected gate {name}")
    return float(abs(psi[0]) ** 2)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    import qiskit
    from qiskit.quantum_info import Statevector
    circ = {(s, f): compiled(s, f) for s in STEPS for f in "FB"}
    ncz = {s: sum(1 for o in circ[(s, "F")] if o[0] == "cz") for s in STEPS}
    out = dict(qiskit=qiskit.__version__, cz=ncz, plain={}, twirled={}, device={})
    lines = [f"qiskit {qiskit.__version__}; 12-qubit chain; CZ per circuit {ncz} (F and B alike: "
             f"{all(sum(1 for o in circ[(s, 'B')] if o[0] == 'cz') == ncz[s] for s in STEPS)})"]

    # the simulator against qiskit's Statevector, error free (P(all 0) of F and B at every s)
    import arrow_night as AN
    import hyp_common as H
    worst = 0.0
    for s in STEPS:
        for f in "FB":
            qc = H.to_device(AN.pair(Dev, CHAIN, s, f)).remove_final_measurements(inplace=False)
            qc.data = [x for x in qc.data if x.operation.name != "barrier"]
            worst = max(worst, abs(Statevector(qc).probabilities()[0] - run(circ[(s, f)], 0.0, "both")))
    lines.append(f"simulator against qiskit Statevector, no error: largest difference {worst:.1e}")
    lines.append(f"no error: D = " + ", ".join(
        f"s{s} {run(circ[(s, 'F')], 0, 'both') - run(circ[(s, 'B')], 0, 'both'):+.2e}" for s in STEPS))
    lines.append("")

    lines.append("C1: D = P_F - P_B with a Z turn eps on every CZ (no relaxation)")
    c1 = {}
    for r in READINGS:
        ok = True
        for eps, ref in REF.items():
            d = []
            for s in STEPS:
                pf, pb = run(circ[(s, "F")], eps, r), run(circ[(s, "B")], eps, r)
                d.append(pf - pb)
                out["plain"][f"{r}_{eps}_s{s}"] = dict(F=pf, B=pb, D=pf - pb)
            hit = all(abs(x - y) <= 0.002 for x, y in zip(d, ref))
            ok &= hit
            lines.append(f"  {r:6s} eps {eps:+.2f}: D " + ", ".join(f"s{s} {x:+.4f}" for s, x in zip(STEPS, d)) +
                         f"   reference {ref}  {'met' if hit else 'not met'}")
        c1[r] = ok
        lines.append(f"  {r}: C1 {'PASS' if ok else 'FAIL'}")
    lines.append("")

    hits = [r for r in READINGS if c1[r]]
    lines.append(f"readings that meet C1: {hits or 'none'}")
    for r in hits or ["both"]:
        tag = "" if hits else " (none met C1; 'both' shown for the record)"
        fb = [(s, out["plain"][f"{r}_0.1_s{s}"]["F"], out["plain"][f"{r}_0.1_s{s}"]["B"]) for s in STEPS]
        c2 = abs(fb[1][1] - 0.27) <= 0.01 and abs(fb[1][2] - 0.39) <= 0.01
        lines.append(f"C2 ({r}{tag}) eps 0.1: " + ", ".join(f"s{s} F {f:.3f} B {b:.3f}" for s, f, b in fb) +
                     f"; reference F 0.27, B 0.39 (s = 2 assumed): {'PASS' if c2 else 'FAIL'}")
        rng = np.random.default_rng(SEED)
        res = {}
        for eps in (0.05, 0.1):
            for s in STEPS:
                n = ncz[s]
                ds, fs, bs = [], [], []
                for _ in range(TWIRLS):
                    tw = [("IXYZ"[i], "IXYZ"[j]) for i, j in rng.integers(0, 4, size=(n, 2))]
                    pf, pb = run(circ[(s, "F")], eps, r, tw), run(circ[(s, "B")], eps, r, tw)
                    ds.append(pf - pb)
                    fs.append(pf)
                    bs.append(pb)
                res[(eps, s)] = (np.mean(ds), np.std(ds, ddof=1) / np.sqrt(TWIRLS), np.mean(fs), np.mean(bs))
                out["twirled"][f"{r}_{eps}_s{s}"] = dict(D=res[(eps, s)][0], se=res[(eps, s)][1],
                                                         F=res[(eps, s)][2], B=res[(eps, s)][3])
        # the twirl with eps = 0 changes nothing (a check of the twirl itself)
        tw = [("IXYZ"[i], "IXYZ"[j]) for i, j in rng.integers(0, 4, size=(ncz[2], 2))]
        tw0 = abs(run(circ[(2, "F")], 0, r, tw) - run(circ[(2, "F")], 0, r))
        lines.append(f"twirl check, eps 0: one twirled F s2 against the plain one: {tw0:.1e}")
        for (eps, s), (d, se, f, b) in sorted(res.items()):
            lines.append(f"  twirled ({r}) eps {eps:.2f} s{s}: D {d:+.4f} (SE {se:.4f}), F {f:.3f}, B {b:.3f}")
        d, se, _, _ = res[(0.05, 2)]
        _, _, f1, b1 = res[(0.1, 2)]
        c3 = abs(d) <= 2 * se and abs(f1 - 0.77) <= 0.03 and abs(b1 - 0.77) <= 0.03
        lines.append(f"C3 ({r}): twirled D at 0.05 s2 {d:+.4f} within 2 SE ({2 * se:.4f}) of 0; at 0.1 s2 F {f1:.3f}, "
                     f"B {b1:.3f} against 0.77: {'PASS' if c3 else 'FAIL'}")
    lines.append("")

    sc = json.load(open(os.path.join(ROOT, "results", "arrow-night-2026-12-09", "arrow", "score.json")))
    c4 = True
    for place, ref in REF_DEVICE.items():
        got = [sc[f"{place}_s{s}"]["D"] for s in STEPS]
        out["device"][place] = got
        hit = all(abs(x - y) <= 0.0006 for x, y in zip(got, ref))
        c4 &= hit
        lines.append(f"C4 device {place}: record " + ", ".join(f"{x:+.5f}" for x in got) + f"; reference {ref}: "
                     f"{'met' if hit else 'not met'}")
    lines.append(f"C4 {'PASS' if c4 else 'FAIL'}")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
