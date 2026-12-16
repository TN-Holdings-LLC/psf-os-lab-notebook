"""Second hand (workplace VS), 2026-12-17c item 2: a fixed Z turn on both qubits right after every CZ, no relaxation.
Own 12-qubit code (state as a 2x2x...x2 array, one-qubit gates merged between CZ). Nothing of the notebook is imported:
the circuits are read from qpy files (the arrow night's recorded ones; those `gpu/twirl_arrow.py build` writes).

  python vs_coherent_cz.py shape  ARROW_RUNS TWIRL_RUNS
  python vs_coherent_cz.py plain  ARROW_RUNS
  python vs_coherent_cz.py twirl  ARROW_RUNS TWIRL_RUNS SETS     (K = 8 sets: the tool's own two, then SETS of mine)
  python vs_coherent_cz.py exact  ARROW_RUNS EPS F|B             (mean over all twirls, density matrix)
"""
import glob
import gzip
import io
import os
import sys
from multiprocessing import Pool

import numpy as np
from qiskit import qpy

N = 12
SX = np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]]) / 2
P1 = {"I": np.eye(2, dtype=complex), "X": np.array([[0, 1], [1, 0]], complex),
      "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1, -1]).astype(complex)}


def rz(t):
    return np.diag(np.exp(np.array([-0.5j, 0.5j]) * t))


def read(path):
    """[('u', qubit, 2x2) | ('cz', a, b)] on chain positions 0..11 (the order the qubits are measured in)."""
    raw = gzip.open(path).read() if path.endswith(".gz") else open(path, "rb").read()
    qc = qpy.load(io.BytesIO(raw))[0]
    seq = [(i.operation.name, [qc.find_bit(q).index for q in i.qubits], i.operation.params) for i in qc.data]
    pos = {q[0]: k for k, q in enumerate([q for n, q, _ in seq if n == "measure"])}
    out, acc = [], {}
    names = {}
    for n, q, p in seq:
        if n in ("barrier", "measure"):
            continue
        names[n] = names.get(n, 0) + 1
        if n == "cz":
            for x in q:
                if pos[x] in acc:
                    out.append(("u", pos[x], acc.pop(pos[x])))
            out.append(("cz", pos[q[0]], pos[q[1]]))
        else:
            m = {"rz": lambda: rz(float(p[0])), "sx": lambda: SX, "x": lambda: P1["X"]}[n]()
            acc[pos[q[0]]] = m @ acc.get(pos[q[0]], P1["I"])
    out += [("u", q, m) for q, m in acc.items()]
    return out, names


def act(t, m, ax):
    return np.moveaxis(np.tensordot(m, t, axes=(1, ax)), 0, ax)


def cz_(t, a, b):
    ix = [slice(None)] * t.ndim
    ix[a] = ix[b] = 1
    t[tuple(ix)] *= -1
    return t


def through(p, q):
    """The Pauli pair after the CZ, found from the matrices themselves: CZ (p x q) CZ = +-(p' x q')."""
    cz = np.diag([1, 1, 1, -1]).astype(complex)
    m = cz @ np.kron(P1[p], P1[q]) @ cz
    for a in "IXYZ":
        for b in "IXYZ":
            if abs(abs(np.trace(np.kron(P1[a], P1[b]).conj().T @ m)) - 4) < 1e-9:
                return a, b


THRU = {(p, q): through(p, q) for p in "IXYZ" for q in "IXYZ"}


def p0(ops, eps, tw=None, on="both"):
    t = np.zeros((2,) * N, complex)
    t[(0,) * N] = 1
    e, k = rz(eps), 0
    for o in ops:
        if o[0] == "u":
            t = act(t, o[2], o[1])
            continue
        _, a, b = o
        ma, mb = (e if on in ("both", "first") else P1["I"]), (e if on in ("both", "second") else P1["I"])
        if tw is not None:
            p, q = tw[k]
            t = act(act(t, P1[p], a), P1[q], b)
            r, s = THRU[p, q]
            ma, mb = P1[r] @ e, P1[s] @ e
        t = cz_(t.copy() if tw is None else t, a, b)
        t = act(act(t, ma, a), mb, b)
        k += 1
    return float(abs(t[(0,) * N]) ** 2)


def arrow(runs, pl, s, f):
    return read(glob.glob(os.path.join(runs, f"arrow_{pl}_s{s}_{f}.qpy*"))[0])


def _one(a):
    F, B, eps, seed = a
    r = np.random.default_rng(seed)
    n = sum(o[0] == "cz" for o in F)
    tw = [("IXYZ"[i], "IXYZ"[j]) for i, j in r.integers(0, 4, (n, 2))]
    return p0(F, eps, tw), p0(B, eps, tw)


def main():
    cmd, runs = sys.argv[1:3]
    if cmd == "shape":
        for pl in "AB":
            for s in (1, 2, 4):
                (f, nf), (b, nb) = arrow(runs, pl, s, "F"), arrow(runs, pl, s, "B")
                print(f"arrow {pl} s{s}: F {nf} B {nb} same counts {nf == nb}; first CZ of F {[o[1:] for o in f if o[0] == 'cz'][:12]}")
        for f in sorted(glob.glob(os.path.join(sys.argv[3], "tw_*_k1_*.qpy"))):
            ops, n = read(f)
            ref, _ = arrow(runs, f.split("_")[-5], 2, f[-5])
            print(f"{os.path.basename(f)}: {n}; CZ list as the arrow night's: "
                  f"{[o for o in ops if o[0] == 'cz'] == [o for o in ref if o[0] == 'cz']}; no error P {p0(ops, 0):.12f}")
    elif cmd == "plain":
        for eps in (0.0, 0.05, -0.05, 0.1, -0.1):
            for pl in "AB":
                v = [(p0(arrow(runs, pl, s, "F")[0], eps), p0(arrow(runs, pl, s, "B")[0], eps)) for s in (1, 2, 4)]
                print(f"eps {eps:+.2f} place {pl}: " + "; ".join(
                    f"s{s} P_F {f:.3f} P_B {b:.3f} D {round((f - b) * 1e4):+d}e-4" for s, (f, b) in zip((1, 2, 4), v)), flush=True)
        for on in ("first", "second"):
            d = [p0(arrow(runs, "A", s, "F")[0], 0.05, on=on) - p0(arrow(runs, "A", s, "B")[0], 0.05, on=on) for s in (1, 2, 4)]
            print(f"eps +0.05 on the {on} qubit of every CZ only: D at s = 1, 2, 4 " + ", ".join(f"{round(x * 1e4):+d}e-4" for x in d))
    elif cmd == "twirl":
        tr, sets = sys.argv[3], int(sys.argv[4])
        F, B = arrow(runs, "A", 2, "F")[0], arrow(runs, "A", 2, "B")[0]
        for eps in (0.05, 0.1):
            for pl in "AB":
                v = []
                for k in range(1, 9):
                    g = {f: read(glob.glob(os.path.join(tr, f"tw_*_{pl}_s2_k{k}_twirled_{f}.qpy"))[0])[0] for f in "FB"}
                    v.append((p0(g["F"], eps), p0(g["B"], eps)))
                d = np.array([f - b for f, b in v])
                print(f"eps {eps} the draft's own 8 twirls, place {pl}: P_F {np.mean([x[0] for x in v]):.3f} P_B "
                      f"{np.mean([x[1] for x in v]):.3f} D {d.mean() * 1e3:+.1f}e-3 (spread/sqrt(8) {d.std(ddof=1) / 8 ** .5 * 1e3:.1f}e-3)", flush=True)
            with Pool(6) as po:
                v = np.array(po.map(_one, [(F, B, eps, (1216, j)) for j in range(8 * sets)], chunksize=8))
            d = v[:, 0] - v[:, 1]
            m = d.reshape(sets, 8).mean(1)
            print(f"eps {eps} my {sets} sets of 8: P_F {v[:, 0].mean():.3f} P_B {v[:, 1].mean():.3f}; D over all {8 * sets}: "
                  f"{d.mean() * 1e3:+.2f}e-3 (SE {d.std(ddof=1) / len(d) ** .5 * 1e3:.2f}e-3); one twirl's D spread {d.std(ddof=1) * 1e3:.1f}e-3; "
                  f"mean of a set of 8: lowest {m.min() * 1e3:+.1f}e-3, 5 % {np.quantile(m, .05) * 1e3:+.1f}e-3, median {np.median(m) * 1e3:+.1f}e-3, "
                  f"95 % {np.quantile(m, .95) * 1e3:+.1f}e-3, highest {m.max() * 1e3:+.1f}e-3", flush=True)
            se8 = d.reshape(sets, 8).std(1, ddof=1) / 8 ** .5
            print(f"   |mean| <= 2 x its own spread/sqrt(8) in {int((abs(m) <= 2 * se8).sum())} of {sets} sets (no shot noise)")
    elif cmd == "exact":
        eps, f = float(sys.argv[3]), sys.argv[4]
        ops = arrow(runs, "A", 2, f)[0]
        c = np.cos(eps)                                  # 1 - 2 sin^2(eps / 2): what the twirl leaves of a coherence
        t = np.zeros((2,) * (2 * N), complex)
        t[(0,) * (2 * N)] = 1
        for o in ops:
            if o[0] == "u":
                t = act(act(t, o[2], o[1]), o[2].conj(), N + o[1])
            else:
                _, a, b = o
                cz_(cz_(t, a, b), N + a, N + b)
                for q in (a, b):
                    for i in (0, 1):
                        ix = [slice(None)] * (2 * N)
                        ix[q], ix[N + q] = i, 1 - i
                        t[tuple(ix)] *= c
        tr = np.trace(t.reshape(2 ** N, 2 ** N)).real
        print(f"exact mean over all twirls, eps {eps}, s2, {f}: P(all 0) = 1 - {(1 - t[(0,) * (2 * N)].real) * 1e3:.4f}e-3; trace {tr:.9f}", flush=True)


if __name__ == "__main__":
    main()
