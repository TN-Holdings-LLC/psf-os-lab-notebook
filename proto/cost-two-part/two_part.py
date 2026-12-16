"""Models C (decay only) and T (decay and a Z turn eps on both qubits of every CZ): fit on the arrow night of
2026-12-09, predict the return night of 2026-12-10 (the choice and conditions K1, K2 are in README.md, committed before
this was run). Exact state vectors on a 12-qubit chain; records read only.

    python proto/cost-two-part/two_part.py [--out FILE] [--json FILE]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "gpu"))
sys.path.insert(0, os.path.join(ROOT, "notes", "coherent_cz_2026-12-17"))
import coherent_cz as CC                                    # noqa: E402  (the simulator of item 4)

N = 12
CHAIN = list(range(N))
R_GRID = np.round(np.arange(0.9900, 1.00001, 0.0001), 4)
E_GRID = np.round(np.arange(0.0, 0.20001, 0.005), 3)


class Dev:
    num_qubits = N


def ops_of(qc):
    import hyp_common as H
    qc = H.to_device(qc)
    out = []
    for x in qc.data:
        op = x.operation
        if op.name in ("barrier", "measure"):
            continue
        out.append((op.name, [qc.find_bit(q).index for q in x.qubits], [float(p) for p in op.params]))
    return out


def amp_index(bits):
    """return_night.prep writes bits as a key: its rightmost character is chain[0]."""
    return sum(int(b) << k for k, b in enumerate(reversed(bits)))


def run_from(ops, eps, index):
    """P(the basis state `index`) after ops from |0...0> with the Z turn eps on both qubits of every CZ."""
    psi = np.zeros(2 ** N, complex)
    psi[0] = 1
    for name, qs, ps in ops:
        if name == "rz":
            psi = CC.one(psi, CC.rz(ps[0]), qs[0])
        elif name == "sx":
            psi = CC.one(psi, CC.SX, qs[0])
        elif name == "x":
            psi = CC.one(psi, CC.X, qs[0])
        elif name == "cz":
            a, b = qs
            psi = CC.cz(psi, a, b)
            if eps:
                psi = CC.one(CC.one(psi, CC.rz(eps), a), CC.rz(eps), b)
        else:
            raise ValueError(name)
    return float(abs(psi[index]) ** 2)


def circuits():
    import arrow_night as AN
    import return_night as RN
    fit, pred = [], []
    sc = json.load(open(os.path.join(ROOT, "results", "arrow-night-2026-12-09", "arrow", "score.json")))
    for place in ("A", "B"):
        for s in (1, 2, 4):
            row = sc[f"{place}_s{s}"]
            se_each = row["se"] / np.sqrt(2)                  # D's SE is the two P's in quadrature; P's own SE:
            for f in ("F", "B"):
                p = row["p_F"] if f == "F" else row["p_B"]
                se = (p * (1 - p) / 4000) ** 0.5              # binomial, 4 000 shots (as the score's SE)
                ops = ops_of(AN.pair(Dev, CHAIN, s, f))
                fit.append(dict(name=f"arrow_{place}_s{s}_{f}", ops=ops, index=0, p=p, se=se, p_exact=1.0,
                                ncz=sum(1 for o in ops if o[0] == "cz"), se_d=se_each))
    rs = json.load(open(os.path.join(ROOT, "results", "return-night-2026-12-10", "ret", "score.json")))["rows"]
    starts = RN.starts_of(N)
    for nm, r in sorted(rs.items()):
        if r["steps"] == 0:
            continue
        bits = starts[r["start"]]
        ops = ops_of(RN.logical(Dev, CHAIN, bits, r["steps"]))
        pred.append(dict(name=nm, ops=ops, index=amp_index(bits), p=r["p"], se=r["se"], p_exact=r["p_exact"],
                         ncz=sum(1 for o in ops if o[0] == "cz")))
    return fit, pred


def model(p_coh, ncz, r):
    lam = r ** (2 * ncz)
    return lam * p_coh + (1 - lam) / 2 ** N


def chi2(rows, pc, r):
    return sum(((x["p"] - model(pc[i], x["ncz"], r)) / x["se"]) ** 2 for i, x in enumerate(rows))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    fit, pred = circuits()
    lines = []
    k1 = max(abs(run_from(x["ops"], 0.0, x["index"]) - x["p_exact"]) for x in fit + pred)
    lines.append(f"K1 eps = 0 against P_exact (arrow 1, return as recorded): largest difference {k1:.1e}: "
                 f"{'PASS' if k1 <= 1e-9 else 'FAIL'}")
    if k1 > 1e-9:
        print("\n".join(lines))
        return 1
    pc = {e: [run_from(x["ops"], e, x["index"]) for x in fit + pred] for e in E_GRID}
    nf = len(fit)
    best_c = min(R_GRID, key=lambda r: chi2(fit, pc[0.0][:nf], r))
    grid_t = [(chi2(fit, pc[e][:nf], r), r, e) for e in E_GRID for r in R_GRID]
    _, best_tr, best_te = min(grid_t)
    edge_c = best_c in (R_GRID[0], R_GRID[-1])
    edge_t = best_tr in (R_GRID[0], R_GRID[-1]) or best_te in (E_GRID[0], E_GRID[-1])
    lines.append(f"K2 fit C: r {best_c:.4f}{' (ON THE GRID EDGE)' if edge_c else ''}; fit T: r {best_tr:.4f}, eps "
                 f"{best_te:.3f}{' (ON THE GRID EDGE)' if edge_t else ''}: {'PASS' if not (edge_c or edge_t) else 'FAIL'}")
    out = dict(fit_C=dict(r=float(best_c)), fit_T=dict(r=float(best_tr), eps=float(best_te)), rows={})
    for label, rows, off in (("fit night (arrow 2026-12-09)", fit, 0), ("predicted night (return 2026-12-10)", pred, nf)):
        lines.append("")
        lines.append(label)
        for mname, r, e in (("C", best_c, 0.0), ("T", best_tr, best_te)):
            m = [model(pc[e][off + i], x["ncz"], r) for i, x in enumerate(rows)]
            d = [x["p"] - mm for x, mm in zip(rows, m)]
            c2 = sum((dd / x["se"]) ** 2 for dd, x in zip(d, rows))
            lines.append(f"  {mname}: chi-square {c2:.1f} over {len(rows)}; mean of P - model {np.mean(d):+.4f}; "
                         f"root mean square {np.sqrt(np.mean(np.square(d))):.4f}")
            for x, mm in zip(rows, m):
                out["rows"].setdefault(x["name"], dict(p=x["p"], se=x["se"], ncz=x["ncz"]))[mname] = mm
        lines.append("  per circuit: P (SE), C, T")
        for x in rows:
            o = out["rows"][x["name"]]
            lines.append(f"    {x['name']:22s} {x['p']:.4f} ({x['se']:.4f})  C {o['C']:.4f}  T {o['T']:.4f}")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
