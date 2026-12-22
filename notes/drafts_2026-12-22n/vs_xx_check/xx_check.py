"""XX chain (N = 33, theta = pi/4), 4, 8 and 12 steps: the per-qubit <Z> before measurement, by own code.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-22)

Own code only (none of gpu/ffxx91.py, gpu/hub_check.py, psf-os). qiskit only reads the QPY file.
Method 1: free fermions (Jordan-Wigner) from the compiled gate list.
Method 2: an MPS of the compiled gate list (no fermion assumption), numpy on CPU.
Check of method 1: state vectors of windows of the same circuits (N = 18 and 20).
Usage:
  python xx_check.py compute <in folder> <out folder>   # does not read vt_answers.json
  python xx_check.py compare <in folder> <out folder>   # the last step
"""
import json
import math
import os
import sys
import time

import numpy as np

MAIN = ("p2d_N33_th0785_s04", "p2d_N33_th0785_s08", "p2d_N33_th0785_s12")
SX = np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]]) / 2
XM = np.array([[0, 1], [1, 0]], complex)
CZ4 = np.diag([1, 1, 1, -1]).astype(complex)


def rz(t):
    return np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])


def one(op):
    """One-qubit matrix; ("m", matrix, [q]) carries a matrix (the frame change put in for a dropped block)."""
    return op[1] if op[0] == "m" else rz(op[1]) if op[0] == "rz" else SX if op[0] == "sx" else XM


# ---------- reading the circuit ----------

def read(in_dir, name):
    from qiskit import qpy
    with open(os.path.join(in_dir, "runs", name + ".qpy"), "rb") as f:
        qc = qpy.load(f)[0]
    run = json.load(open(os.path.join(in_dir, "runs", name + ".json")))
    ops, meas = [], {}
    for ins in qc.data:
        nm = ins.operation.name
        qs = [qc.find_bit(q).index for q in ins.qubits]
        if nm == "barrier":
            continue
        if nm == "measure":
            meas[qs[0]] = qc.find_bit(ins.clbits[0]).index
            continue
        if nm not in ("rz", "sx", "x", "cz"):
            raise ValueError(nm)
        ops.append((nm, float(ins.operation.params[0]) if nm == "rz" else None, qs))
    return run, ops, meas


def chain_order(run):
    """Labels along the path made by the run's edges; physical qubits from the mapping."""
    adj = {}
    for a, b in run["edges"]:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    ends = [q for q, v in adj.items() if len(v) == 1]
    assert len(ends) == 2 and all(len(v) <= 2 for v in adj.values())
    path, prev = [min(ends)], None
    while len(path) < len(adj):
        nxt = [q for q in adj[path[-1]] if q != prev]
        prev = path[-1]
        path.append(nxt[0])
    return path, [run["mapping"][str(l)] for l in path]


def blocks_of(ops, pos):
    """Group the gate list into two-qubit blocks: the CZs on one bond with the one-qubit gates up to them.

    One-qubit gates before a qubit's first CZ go into its first block; those after its last CZ go into its
    last block (nothing else acts on that qubit afterwards). Returns pre ({}), blocks [(i, i+1, ops)], post ({})."""
    pend = {q: [] for q in pos}
    blocks, last = [], {}
    for op in ops:
        if op[0] != "cz":
            pend[op[2][0]].append(op)
            continue
        a, b = sorted(op[2], key=lambda q: pos[q])
        assert pos[b] - pos[a] == 1, "CZ between non-neighbours on the chain"
        k = last.get(a)
        if k is not None and k == last.get(b) and blocks[k][0] == pos[a]:
            blocks[k][2].extend(pend[a] + pend[b] + [op])
        else:
            blocks.append((pos[a], pos[b], pend[a] + pend[b] + [op]))
            last[a] = last[b] = len(blocks) - 1
        pend[a], pend[b] = [], []
    for q, gl in pend.items():
        if gl:
            blocks[last[q]][2].extend(gl)
    return {}, blocks, {q: [] for q in pos}


def block_matrix(bops, qa, qb):
    """4x4 unitary, basis index 2 * bit(qa) + bit(qb)."""
    u = np.eye(4, dtype=complex).reshape(2, 2, 4)
    for op in bops:
        if op[0] == "cz":
            u = (CZ4 @ u.reshape(4, 4)).reshape(2, 2, 4)
        elif op[2][0] == qa:
            u = np.einsum("ij,jkc->ikc", one(op), u)
        else:
            u = np.einsum("ij,kjc->kic", one(op), u)
    return u.reshape(4, 4)


def prod(gl):
    m = np.eye(2, dtype=complex)
    for op in gl:
        m = one(op) @ m
    return m


# ---------- method 1: free fermions ----------

def split_block(u):
    """For a number-keeping block: phase, 1-particle 2x2 (modes i, j = basis 10, 01), off-sector size, |11> vs det."""
    ph = u[0, 0]
    off = max(abs(u[x, y]) for x in range(4) for y in range(4)
              if (x in (1, 2)) != (y in (1, 2)) or {x, y} == {0, 3})
    g = np.array([[u[2, 2], u[2, 1]], [u[1, 2], u[1, 1]]]) / ph if abs(ph) > 1e-12 else np.full((2, 2), np.nan)
    return g, float(off), float(abs(u[3, 3] / ph - np.linalg.det(g))) if abs(ph) > 1e-12 else np.inf


def cliffords():
    """The 24 one-qubit Cliffords up to phase, identity first."""
    H = np.array([[1, 1], [1, -1]], complex) / math.sqrt(2)
    S = np.diag([1, 1j])
    out, todo = [np.eye(2, dtype=complex)], [np.eye(2, dtype=complex)]
    while todo:
        m = todo.pop(0)
        for g in (H, S):
            c = g @ m
            if not any(abs(abs(np.trace(c.conj().T @ o)) - 2) < 1e-9 for o in out):
                out.append(c)
                todo.append(c)
    assert len(out) == 24
    return out


CL = cliffords()
FLIP = [np.eye(2, dtype=complex), XM]


def frames(chain_phys, blocks):
    """Assumption (the 'which gate is XX+YY' rule): there are one-qubit Clifford frames between blocks such that
    every block, seen in its frames, is a number-keeping two-qubit gate whose |11> phase is the determinant of its
    1-particle part (exp(-i theta (XX+YY)/2) with Z rotations is one). Input frames are I or X (X: starts
    occupied); the frame after a qubit's last block must be I or X up to a diagonal Clifford (Z is read the same,
    or with the sign turned). Greedy in gate order; every block's residual is reported."""
    n = len(chain_phys)
    last_use = {}
    for k, (i, j, _) in enumerate(blocks):
        last_use[i] = last_use[j] = k
    fr = [None] * n
    occ, gs, worst, choices, fset = [], [], dict(number=0.0, det=0.0), [], []
    diag_like = [c for c in CL if abs(c[0, 1]) < 1e-9 or abs(c[0, 0]) < 1e-9]
    for k, (i, j, bops) in enumerate(blocks):
        u = block_matrix(bops, chain_phys[i], chain_phys[j])
        fin = [[fr[i]] if fr[i] is not None else FLIP, [fr[j]] if fr[j] is not None else FLIP]
        fout = [diag_like if last_use[i] == k else CL, diag_like if last_use[j] == k else CL]
        best, nvalid = None, 0
        for fa in fin[0]:
            for fb in fin[1]:
                uf = u @ np.kron(fa, fb)
                for ga in fout[0]:
                    for gb in fout[1]:
                        m = np.kron(ga, gb).conj().T @ uf
                        g, off, dd = split_block(m)
                        sc = off + min(dd, 9)
                        nvalid += sc < 1e-9
                        if best is None or sc < best[0]:
                            best = (sc, g, off, dd, fa, fb, ga, gb)
        sc, g, off, dd, fa, fb, ga, gb = best
        choices.append(nvalid)
        for q, f in ((i, fa), (j, fb)):
            if fr[q] is None and abs(f[0, 0]) < 1e-9:
                occ.append(q)
        fr[i], fr[j] = ga, gb
        fset.append((fa, fb, ga, gb))
        worst["number"] = max(worst["number"], off)
        worst["det"] = max(worst["det"], dd)
        gs.append((i, j, g))
    sign = [(-1 if abs(f[0, 0]) < 1e-9 else 1) if f is not None else 1 for f in fr]
    frames.last = fset
    return sorted(occ), gs, sign, worst, choices


def fermion(chain_phys, pre, blocks, post):
    n = len(chain_phys)
    occ, gs, sign, worst, choices = frames(chain_phys, blocks)
    w = np.eye(n, dtype=complex)
    for i, j, g in gs:
        w[[i, j], :] = g @ w[[i, j], :]
    nocc = (np.abs(w[:, occ]) ** 2).sum(axis=1)
    hop = [float(abs(g[0, 1])) for _, _, g in gs]
    worst["valid_choices_min"] = int(min(choices))
    return [float(sg * (1 - 2 * x)) for sg, x in zip(sign, nocc)], occ, worst, hop


# ---------- state vector, for windows ----------

def statevector(sub, ops):
    """Plain state vector of a flat gate list on the qubits sub (in this order)."""
    n = len(sub)
    idx = {q: i for i, q in enumerate(sub)}
    psi = np.zeros([2] * n, complex)
    psi[(0,) * n] = 1
    for op in ops:
        if op[0] == "cz":
            sl = [slice(None)] * n
            sl[idx[op[2][0]]], sl[idx[op[2][1]]] = 1, 1
            psi[tuple(sl)] *= -1
        else:
            i = idx[op[2][0]]
            psi = np.moveaxis(np.tensordot(one(op), np.moveaxis(psi, i, 0), axes=1), 0, i)
    p = np.abs(psi) ** 2
    return [float(np.moveaxis(p, i, 0)[0].sum() - np.moveaxis(p, i, 0)[1].sum()) for i in range(n)]


def window(chain_phys, blocks, fset, lo, hi):
    """The same circuit on positions lo..hi-1: blocks inside kept as compiled; a block across the edge is replaced,
    on its inside qubit, by its frame change G F^dagger only (the logical gate left out)."""
    sub = chain_phys[lo:hi]
    ops = []
    for (i, j, bops), (fa, fb, ga, gb) in zip(blocks, fset):
        if lo <= i and j < hi:
            ops.extend(bops)
        elif lo <= i < hi:
            ops.append(("m", ga @ fa.conj().T, [chain_phys[i]]))
        elif lo <= j < hi:
            ops.append(("m", gb @ fb.conj().T, [chain_phys[j]]))
    return sub, ops


# ---------- method 2: MPS ----------

def mps(chain_phys, pre, blocks, post, tol=1e-12, chimax=4096, limit=None, tag=""):
    n = len(chain_phys)
    A = [(prod(pre.get(q, [])) @ np.array([1, 0], complex)).reshape(1, 2, 1) for q in chain_phys]
    c, chi, disc = 0, 1, 0.0

    def move(c, t):
        while c < t:
            l, d, r = A[c].shape
            qm, rm = np.linalg.qr(A[c].reshape(l * d, r))
            A[c] = qm.reshape(l, d, -1)
            A[c + 1] = np.tensordot(rm, A[c + 1], axes=1)
            c += 1
        while c > t:
            l, d, r = A[c].shape
            qm, rm = np.linalg.qr(A[c].reshape(l, d * r).T)
            A[c] = qm.T.reshape(-1, d, r)
            A[c - 1] = np.tensordot(A[c - 1], rm.T, axes=1)
            c -= 1
        return c

    t0 = time.time()
    for nb, (i, j, bops) in enumerate(blocks):
        if nb % 32 == 0:
            print(f"  {tag} block {nb}/{len(blocks)} chi {chi} {time.time() - t0:.0f} s", flush=True)
        if limit and time.time() - t0 > limit:
            return None, chi, disc
        u = block_matrix(bops, chain_phys[i], chain_phys[j]).reshape(2, 2, 2, 2)
        c = move(c, i)
        th = np.tensordot(A[i], A[j], axes=1)                    # l, s, t, r
        th = np.einsum("abst,lstr->labr", u, th)
        l, _, _, r = th.shape
        uu, s, vv = np.linalg.svd(th.reshape(l * 2, 2 * r), full_matrices=False)
        w2 = s ** 2 / (s ** 2).sum()
        tail = np.cumsum(w2[::-1])[::-1]                         # weight from k on
        keep = max(1, min(chimax, int((tail > tol).sum())))
        disc += float(tail[keep]) if keep < len(s) else 0.0
        s = s[:keep] / np.linalg.norm(s[:keep])
        A[i] = uu[:, :keep].reshape(l, 2, keep)
        A[j] = (s[:, None] * vv[:keep]).reshape(keep, 2, r)
        c, chi = j, max(chi, keep)
    for q, gl in post.items():
        k = chain_phys.index(q)
        A[k] = np.einsum("ij,ljr->lir", prod(gl), A[k])
    z = []
    c = move(c, 0)
    for k in range(n):
        c = move(c, k)
        p = (np.abs(A[k]) ** 2).sum(axis=(0, 2))
        z.append(float((p[0] - p[1]) / p.sum()))
    return z, chi, disc


def compute(in_dir, out_dir):
    out, L = {}, []
    for name in [m for m in MAIN if m[-3:] in os.environ.get("XX_ONLY", "s04 s08 s12")]:
        run, ops, meas = read(in_dir, name)
        labels, phys = chain_order(run)
        pos = {q: i for i, q in enumerate(phys)}
        assert set(phys) == set(meas) and len(phys) == 33
        pre, blocks, post = blocks_of(ops, pos)
        per_bond = {}
        for i, j, b in blocks:
            per_bond.setdefault(i, []).append(sum(o[0] == "cz" for o in b))
        z1, occ, worst, hop = fermion(phys, pre, blocks, post)
        rec = dict(labels=labels, physical=phys, clbit=[meas[q] for q in phys], occupied_positions=occ,
                   blocks=len(blocks), cz_per_block=sorted({k for v in per_bond.values() for k in v}),
                   blocks_per_bond=sorted({len(v) for v in per_bond.values()}), fermion_checks=worst,
                   hop_abs=[min(hop), max(hop)], z_fermion=z1)
        L.append(f"{name}: chain labels {labels[0]}..{labels[-1]} (33), {len(blocks)} blocks, CZ per block {rec['cz_per_block']}, "
                 f"blocks per bond {rec['blocks_per_bond']}; occupied at start (positions) {occ}")
        L.append(f"  fermion checks: number not kept {worst['number']:.1e}, |11> phase vs det {worst['det']:.1e}, "
                 f"fewest valid frame choices in a block {worst['valid_choices_min']}; "
                 f"|hop| {min(hop):.6f}..{max(hop):.6f}")
        # windows
        wl = []
        fset = frames.last
        for lo, hi in ((0, 18), (15, 33), (6, 26)):
            sub, wops = window(phys, blocks, fset, lo, hi)
            spos = {q: k for k, q in enumerate(sub)}
            zf = fermion(sub, *blocks_of(wops, spos))[0]
            zs = statevector(sub, wops)
            wl.append(dict(window=[lo, hi], n=hi - lo, max_diff=max(abs(a - b) for a, b in zip(zf, zs))))
        rec["windows"] = wl
        L.append("  windows (fermion vs state vector): " + ", ".join(f"positions {w['window'][0]}..{w['window'][1] - 1} "
                                                                       f"(N {w['n']}) {w['max_diff']:.1e}" for w in wl))
        if os.environ.get("XX_MPS"):
            t0 = time.time()
            tol = float(os.environ.get("XX_TOL", "1e-12"))
            z2, chi, disc = mps(phys, pre, blocks, post, tol=tol, limit=float(os.environ["XX_MPS"]), tag=name)
            rec.update(z_mps=z2, mps_tol=tol, mps_chi_max=chi, mps_discarded=disc, mps_seconds=time.time() - t0)
            if z2 is None:
                L.append(f"  MPS: not finished within {os.environ['XX_MPS']} s (chi reached {chi})")
            else:
                rec["fermion_vs_mps"] = max(abs(a - b) for a, b in zip(z1, z2))
                L.append(f"  MPS (tol {tol:g}): chi max {chi}, discarded weight sum {disc:.1e}, {rec['mps_seconds']:.1f} s; "
                         f"max |fermion - MPS| {rec['fermion_vs_mps']:.1e}")
        L.append("  <Z> by position: " + " ".join(f"{x:+.6f}" for x in z1))
        out[name] = rec
        print("\n".join(L[-5:]), flush=True)
    os.makedirs(out_dir, exist_ok=True)
    sfx = os.environ.get("XX_SUFFIX", "")
    json.dump(out, open(os.path.join(out_dir, f"xx_own{sfx}.json"), "w"), indent=1)
    open(os.path.join(out_dir, f"xx_own{sfx}_out.txt"), "w").write("\n".join(L) + "\n")


def compare(in_dir, out_dir):
    """Own numbers (method 1; method 2 where it finished) against the record's vt_answers.json, by label."""
    vt = json.load(open(os.path.join(in_dir, "vt_answers.json")))
    own = json.load(open(os.path.join(out_dir, "xx_own.json")))
    mps = {}                                        # per circuit, the finished MPS with the smallest discarded weight
    def take(k, v):
        if k not in mps or v["mps_discarded"] < mps[k]["mps_discarded"]:
            mps[k] = v
    for f in sorted(os.listdir(out_dir)):
        if f.startswith("xx_own_mps") and f.endswith(".json"):
            for k, v in json.load(open(os.path.join(out_dir, f))).items():
                if v.get("z_mps"):
                    take(k, v)
    pod = os.path.join(out_dir, "..", "pod", "out")
    for f in sorted(os.listdir(pod)) if os.path.isdir(pod) else []:
        if f.endswith(".json"):
            v = json.load(open(os.path.join(pod, f)))
            take(f.split("_tol")[0], dict(labels=v["labels"], z_mps=v["z"], mps_tol=v["tol"], mps_chi_max=v["chi_max"],
                                          mps_discarded=v["discarded"], where=f"pod {v['gpu']}"))
    out, L = {}, []
    L.append("circuit   qubits  max |method 1 - record| (label)   max |MPS - record| (tol, chi)")
    for name in MAIN:
        tag = name[len("p2d_"):]
        r, rec = own[name], vt[tag]
        same_set = sorted(map(int, rec)) == sorted(r["labels"])
        d1 = {l: abs(z - rec[str(l)]) for l, z in zip(r["labels"], r["z_fermion"])}
        worst = max(d1, key=d1.get)
        line = dict(labels_same=same_set, max_method1=d1[worst], at_label=worst, per_label=d1)
        txt = f"{tag}  {len(rec)} {'same labels' if same_set else 'LABELS DIFFER'}  {d1[worst]:.1e} ({worst})"
        if name in mps:
            m = mps[name]
            d2 = max(abs(z - rec[str(l)]) for l, z in zip(m["labels"], m["z_mps"]))
            line.update(max_mps=d2, mps_tol=m.get("mps_tol", 1e-12), mps_chi=m["mps_chi_max"])
            line["mps_discarded"] = m["mps_discarded"]
            txt += f"   {d2:.1e} (tol {line['mps_tol']:g}, chi {m['mps_chi_max']}, discarded {m['mps_discarded']:.1e}, {m.get('where', 'local CPU')})"
        else:
            txt += "   (MPS not finished)"
        out[tag] = line
        L.append(txt)
    big = [(t, l, d) for t, v in out.items() for l, d in v["per_label"].items() if d > 1e-6]
    L.append(f"differences above 1e-6 (method 1): {big or 'none'}")
    os.makedirs(out_dir, exist_ok=True)
    json.dump(out, open(os.path.join(out_dir, "compare.json"), "w"), indent=1)
    open(os.path.join(out_dir, "compare_out.txt"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"compute": compute, "compare": compare}[sys.argv[1]](*sys.argv[2:4])
