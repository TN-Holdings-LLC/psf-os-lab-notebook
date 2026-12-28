"""First-order sensitivity of A, the twin and the mirror to one Pauli error, from the circuit's form (exploratory).

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-28)
Instruction: 00_今やること/home_1228/VSクロードへの指示_鏡とAの違いを式で切り分ける_2026-12-28.md.
Predictions fixed before running (not changed after):
  Q1 kappa from the first-order sensitivities is within 10% of the previous simulation's ln q_A / ln q_mirror at
     p = 0.005 (counted over every N x noise kind);
  Q2 S_twin / S_A in [0.9, 1.1] for every noise kind;  Q3 the mirror's sensitivity exceeds A's for every error kind
     (kappa < 1).

Circuits as in ../vs_sim_mirror/sim_mirror.py (XX chain, theta = pi/4, Neel start; user = ff_xx.circuit; floor =
psf_verify.build.floor.floor_of(user), ideal <Z> = +1; mirror = user, barrier, user.inverse(), ideal +1; twin =
psf_verify.build.twin.twin(user), the same function psf_os.twin re-exports). No measurements: exact statevectors.

Error locations l: after each CZ, on one of its two qubits; kinds P = X, Y, Z. For each (l, P) the circuit is run
with P inserted there (exactly, by an own numpy statevector) and the per-qubit <Z> is read.
  A:    r = sum z e / sum e^2 (e = the noiseless <Z> = ff_xx.z_exact), so r0 = 1 and S_A(l, P) = 1 - r(l, P).
  twin: the same with the twin's noiseless <Z>.
  mirror s = mean_i sqrt(max(0, F_i) max(0, M_i)), s0 = 1. Two forms are given:
    literal  (the instruction's definition): P at l in the mirror and, when l lies in the mirror's first half, at the
             same CZ of the floor too (the floor has the user's CZ in the same order); S = 1 - s.
    first order (used for kappa): the simulation put independent errors into the floor and the mirror circuits, and s
             is not linear in <Z>; to first order in p, d s = mean_i (dF_i + dM_i) / 2 at F = M = 1, so
             S_lin = sum over floor locations of mean_i (1 - F_i(l, P)) / 2 + sum over mirror locations of
             mean_i (1 - M_i(l, P)) / 2.
Per noise kind (summed over all locations of the circuit or circuits): Z = sum S(l, Z); XY = sum (S(l, X) + S(l, Y))/2;
dep = sum of the mean over X, Y, Z (two-qubit correlations ignored; the simulation's two-qubit depolarising p gives
each qubit a non-identity Pauli with probability 3p/4, which scales ln q but not kappa).
Then ln Q(steps) ~ -p S(steps); over steps 4, 8, 12 the slope of S against steps gives ln q ~ -p slope, and
kappa = slope_A / slope_mirror (p cancels). Per-step S(steps)/steps is also given.
Beside (not in the instruction): the sum of |S| (how much the signed sum cancels), and per qubit the summed change of
<Z_i> over the locations, so that an exponentiated per-qubit form can be set beside the simulation.
Usage: python sensitivity.py <notebook clone> <out json> [--n 12,14] [--workers 12]
"""
import argparse
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

THETA = math.pi / 4
STEPS = (4, 8, 12)
PAULI = {"X": np.array([[0, 1], [1, 0]], complex), "Y": np.array([[0, -1j], [1j, 0]], complex),
         "Z": np.array([[1, 0], [0, -1]], complex)}


# ---------- circuits ----------

def build(nb, N, steps):
    sys.path.insert(0, os.path.join(nb, "gpu"))
    import ff_xx as F
    from qiskit import QuantumCircuit
    from psf_verify.build.floor import floor_of
    from psf_verify.build.twin import twin, check_same_schedule
    u = F.circuit(N, steps, THETA, measure=False)
    tw = twin(u)
    assert check_same_schedule(u, tw)
    mir = QuantumCircuit(N)
    mir.compose(u, inplace=True)
    mir.barrier()
    mir.compose(u.inverse(), inplace=True)
    return dict(user=u, floor=floor_of(u), mirror=mir, twin=tw), [float(x) for x in F.z_exact(N, steps, THETA)]


def ops_of(qc):
    """The circuit as a list of ('d', diag vector) / ('m', 2x2, qubit) / ('cz', a, b) in order (barriers dropped)."""
    from qiskit.quantum_info import Operator
    out = []
    for ins in qc.data:
        name = ins.operation.name
        qs = [qc.find_bit(q).index for q in ins.qubits]
        if name == "barrier":
            continue
        if name == "cz":
            out.append(("cz", qs[0], qs[1]))
        elif name == "rz":
            t = float(ins.operation.params[0])
            out.append(("rz", qs[0], (np.exp(-0.5j * t), np.exp(0.5j * t))))
        elif len(qs) == 1:
            out.append(("m", qs[0], Operator(ins.operation).data))
        else:
            raise ValueError(name)
    return out


# ---------- own statevector ----------

class SV:
    def __init__(self, N):
        self.N = N
        idx = np.arange(2 ** N)
        self.bit = [((idx >> q) & 1).astype(bool) for q in range(N)]
        self.zsign = np.array([1 - 2 * ((idx >> q) & 1) for q in range(N)], float)

    def apply(self, psi, op):
        kind = op[0]
        if kind == "cz":
            psi = psi.copy()
            psi[self.bit[op[1]] & self.bit[op[2]]] *= -1
            return psi
        if kind == "rz":
            q, (a, b) = op[1], op[2]
            return psi * np.where(self.bit[q], b, a)
        q, U = op[1], op[2]
        v = psi.reshape(2 ** (self.N - 1 - q), 2, 2 ** q)
        return np.einsum("ab,ibj->iaj", U, v).reshape(-1)

    def pauli(self, psi, q, P):
        return self.apply(psi, ("m", q, PAULI[P]))

    def z(self, psi):
        return self.zsign @ (np.abs(psi) ** 2)


_G = {}


def _init(N, ops):
    _G["sv"], _G["ops"] = SV(N), ops


def _chunk(args):
    """z after each error (P on each qubit of each CZ in cz_idx); forward-simulate to each CZ, then branch."""
    cz_idx = args
    sv, ops = _G["sv"], _G["ops"]
    psi = np.zeros(2 ** sv.N, complex)
    psi[0] = 1
    pos, res = 0, {}
    for k in cz_idx:
        while pos <= k:
            psi = sv.apply(psi, ops[pos])
            pos += 1
        a, b = ops[k][1], ops[k][2]
        for q in (a, b):
            for P in "XYZ":
                phi = sv.pauli(psi, q, P)
                for op in ops[k + 1:]:
                    phi = sv.apply(phi, op)
                res[(k, q, P)] = sv.z(phi)
    return res


def all_errors(N, ops, workers):
    """{(op index of the CZ, qubit, P): z vector} for every location of the circuit, and the noiseless z."""
    sv = SV(N)
    psi = np.zeros(2 ** N, complex)
    psi[0] = 1
    for op in ops:
        psi = sv.apply(psi, op)
    z0 = sv.z(psi)
    czs = [i for i, op in enumerate(ops) if op[0] == "cz"]
    # interleave so the chunks cost about the same (late CZs are cheap, early ones dear)
    chunks = [czs[w::workers] for w in range(workers)]
    with Pool(workers, initializer=_init, initargs=(N, ops)) as pool:
        parts = pool.map(_chunk, chunks)
    res = {}
    for p in parts:
        res.update(p)
    return z0, czs, res


# ---------- sensitivities ----------

def per_location(N, steps, nb, workers):
    cs, e = build(nb, N, steps)
    ops = {k: ops_of(c) for k, c in cs.items()}
    Z = {k: all_errors(N, ops[k], workers) for k in ("user", "twin", "floor", "mirror")}
    e = np.array(e)
    zu0, czu, ru = Z["user"]
    zt0, czt, rt = Z["twin"]
    zf0, czf, rf = Z["floor"]
    zm0, czm, rm = Z["mirror"]
    checks = dict(user_vs_exact=float(np.max(np.abs(zu0 - e))), floor_ideal=float(np.max(np.abs(zf0 - 1))),
                  mirror_ideal=float(np.max(np.abs(zm0 - 1))), cz=dict(user=len(czu), twin=len(czt), floor=len(czf), mirror=len(czm)),
                  twin_cz_same_as_user=[ops["user"][i][1:3] for i in czu] == [ops["twin"][i][1:3] for i in czt],
                  floor_cz_same_as_user=[ops["user"][i][1:3] for i in czu] == [ops["floor"][i][1:3] for i in czf])
    et = zt0

    def rA(z):
        return float(z @ e / (e @ e))

    def rT(z):
        return float(z @ et / (et @ et))

    def s_of(F, M):
        return float(np.mean(np.sqrt(np.maximum(0, F) * np.maximum(0, M))))
    loc = {"A": {}, "twin": {}, "mirror_literal": {}, "mirror_first_order": {}}
    for P in "XYZ":
        loc["A"][P] = [1 - rA(ru[(k, q, P)]) for k in czu for q in ops["user"][k][1:3]]
        loc["twin"][P] = [1 - rT(rt[(k, q, P)]) for k in czt for q in ops["twin"][k][1:3]]
        lit = []
        for j, k in enumerate(czm):
            for q in ops["mirror"][k][1:3]:
                M = rm[(k, q, P)]
                F = rf[(czf[j], q, P)] if j < len(czf) else zf0
                lit.append(1 - s_of(F, M))
        loc["mirror_literal"][P] = lit
        loc["mirror_first_order"][P] = ([float(np.mean(1 - rf[(k, q, P)]) / 2) for k in czf for q in ops["floor"][k][1:3]]
                                        + [float(np.mean(1 - rm[(k, q, P)]) / 2) for k in czm for q in ops["mirror"][k][1:3]])
    tot = {}
    for Q, d in loc.items():
        sx, sy, sz = (float(np.sum(d[P])) for P in "XYZ")
        ax, ay, az = (float(np.sum(np.abs(d[P]))) for P in "XYZ")
        tot[Q] = dict(X=sx, Y=sy, Z=sz, noise_Z=sz, noise_XY=(sx + sy) / 2, noise_dep=(sx + sy + sz) / 3,
                      abs=dict(X=ax, Y=ay, Z=az))
    # beside: per qubit, sum over locations of (noiseless <Z_i> - <Z_i> with the error), for each circuit and P
    per_qubit = {}
    for role, (z0, czs, rr) in (("user", Z["user"]), ("twin", Z["twin"]), ("floor", Z["floor"]), ("mirror", Z["mirror"])):
        per_qubit[role] = {P: [float(v) for v in sum(z0 - rr[(k, q, P)] for k in czs for q in ops[role][k][1:3])] for P in "XYZ"}
    # beside: the mirror's two halves, first order (where the mirror's extra sensitivity sits)
    nf = len(czf) * 2
    half = {}
    for P in "XYZ":
        v = loc["mirror_first_order"][P]
        nm1 = len(czf) * 2
        half[P] = dict(floor=float(np.sum(v[:nf])), mirror_first_half=float(np.sum(v[nf:nf + nm1])),
                       mirror_second_half=float(np.sum(v[nf + nm1:])))
    return dict(checks=checks, totals=tot, mirror_parts=half, locations=len(loc["A"]["Z"]), per_qubit_dz=per_qubit,
                exact_user=[float(x) for x in e], exact_twin=[float(x) for x in et])


def slope(vals):
    x = np.array(STEPS, float)
    return float(np.polyfit(x, np.array([vals[s] for s in STEPS], float), 1)[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nb")
    ap.add_argument("out")
    ap.add_argument("--n", default="12,14")
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    res = dict(theta=THETA, steps=list(STEPS), by_N={})
    t0 = time.time()
    for N in map(int, a.n.split(",")):
        byS = {}
        for s in STEPS:
            byS[s] = per_location(N, s, a.nb, a.workers)
            c = byS[s]["checks"]
            print(f"N {N} steps {s}: {byS[s]['locations']} user locations; checks {c}  ({time.time() - t0:.0f} s)", flush=True)
        kinds = ("noise_Z", "noise_XY", "noise_dep", "X", "Y", "Z")
        summ = {}
        for kd in kinds:
            sl = {Q: slope({s: byS[s]["totals"][Q][kd] for s in STEPS}) for Q in ("A", "twin", "mirror_literal", "mirror_first_order")}
            per = {s: {Q: byS[s]["totals"][Q][kd] / s for Q in ("A", "twin", "mirror_literal", "mirror_first_order")} for s in STEPS}
            summ[kd] = dict(slope=sl, per_step=per, kappa=sl["A"] / sl["mirror_first_order"],
                            kappa_literal=sl["A"] / sl["mirror_literal"], twin_over_A=sl["twin"] / sl["A"],
                            kappa_per_steps={s: per[s]["A"] / per[s]["mirror_first_order"] for s in STEPS},
                            twin_over_A_per_steps={s: per[s]["twin"] / per[s]["A"] for s in STEPS})
            print(f"  N {N} {kd:9s}: slope A {sl['A']:.3f} twin {sl['twin']:.3f} mirror {sl['mirror_first_order']:.3f} "
                  f"(literal {sl['mirror_literal']:.3f}) | kappa {summ[kd]['kappa']:.4f} (literal {summ[kd]['kappa_literal']:.4f}) "
                  f"twin/A {summ[kd]['twin_over_A']:.4f}", flush=True)
        res["by_N"][str(N)] = dict(by_steps={str(s): v for s, v in byS.items()}, summary=summ)
    res["seconds"] = time.time() - t0
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
