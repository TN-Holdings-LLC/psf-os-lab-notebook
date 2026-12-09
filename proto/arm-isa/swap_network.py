"""All-to-all ZZ interactions on a chain, by a swap network (prototype C; home's instruction 2026-12-09 c).

Workplace Claude, 2026-12-09; author The Architect. A prototype, not adopted; no declared tool changes. Placement by
formula only (the chain from gpu/newq_common.path_scan); no search-type router and no comparison with one.

The target: U = prod over all pairs i < j of rzz(theta_ij) on n logical qubits (the complete graph's ZZ; one QAOA
stage is this followed by rx on every qubit, which does not care where a qubit sits).
The network: n brick layers on the chain's n positions, odd and even bonds in turn. On a bond holding logical u and v
it applies rzz(theta_uv) and then SWAP as one fused gate,
    SWAP . rzz(theta) = CX(a,b) CX(b,a) rz_b(theta) CX(a,b)       (applied right to left)
which is 3 CX, so 3 CZ (CX = h CZ h on the target): the interaction costs no CZ beyond the SWAP. After the n layers
every pair has met once (n(n-1)/2 fused gates, 3 n(n-1)/2 CZ, 3 n CZ layers) and the order of the logical qubits on
the chain is reversed: the read-out undoes it by renumbering (logical u is read at position n-1-u).

  python proto/arm-isa/swap_network.py table [--n 4..16] [--json OUT.json]
  python proto/arm-isa/swap_network.py verify [--nmax 10]
  python proto/arm-isa/swap_network.py build DEV_FOLDER N OUT.qpy [--avoid AVOID.json] [--seed S]   (on the device's chain)
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "gpu"))


def _h(qc, q):
    """h in the device's one-qubit basis: rz(pi/2) sx rz(pi/2) (h up to a global phase)."""
    qc.rz(math.pi / 2, q)
    qc.sx(q)
    qc.rz(math.pi / 2, q)


def fused_zz_swap(qc, a, b, theta):
    """SWAP . rzz(theta) on qubits a, b with 3 CZ (h on the CX targets, written as rz sx rz)."""
    _h(qc, b); qc.cz(a, b); _h(qc, b)      # CX(a,b)
    qc.rz(theta, b)
    _h(qc, a); qc.cz(a, b); _h(qc, a)      # CX(b,a)
    _h(qc, b); qc.cz(a, b); _h(qc, b)      # CX(a,b)


def network(n, thetas, positions=None, width=None):
    """The swap network for the angles thetas[(u, v)] (u < v), on the chain positions (default 0..n-1).
    Returns (circuit, final): final[p] is the logical qubit at chain position p after the network."""
    from qiskit import QuantumCircuit
    pos = list(positions) if positions is not None else list(range(n))
    qc = QuantumCircuit(width if width is not None else (max(pos) + 1))
    at = list(range(n))   # at[p] = logical qubit at position p
    for layer in range(n):
        for p in range(layer % 2, n - 1, 2):
            u, v = at[p], at[p + 1]
            th = thetas[(min(u, v), max(u, v))]
            fused_zz_swap(qc, pos[p], pos[p + 1], th)
            at[p], at[p + 1] = v, u
    return qc, at


def counts(n):
    pairs = n * (n - 1) // 2
    return {"n": n, "fused_gates": pairs, "cz": 3 * pairs, "cz_layers": 3 * n if n > 1 else 0,
            "brick_layers": n}


def reference(n, thetas):
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(n)
    for (u, v), th in sorted(thetas.items()):
        qc.rzz(th, u, v)
    return qc


def random_thetas(n, rng):
    return {(u, v): float(rng.uniform(-math.pi, math.pi)) for u in range(n) for v in range(u + 1, n)}


def verify(n, seed=0):
    """Max |amplitude difference| between the network (read with the renumbering) and the direct product, from a
    random product state; plus whether every pair met once and the CZ count is 3 n(n-1)/2."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    rng = np.random.default_rng(seed)
    th = random_thetas(n, rng)
    prep = QuantumCircuit(n)
    for q in range(n):
        prep.ry(float(rng.uniform(0, math.pi)), q)
        prep.rz(float(rng.uniform(0, 2 * math.pi)), q)
    net, final = network(n, th)
    ref = reference(n, th)
    s_net = Statevector(prep.compose(net))
    s_ref = Statevector(prep.compose(ref))
    # chain position p holds logical final[p]: permute the reference so that its qubit final[p] sits at p
    perm = [0] * n
    for p, u in enumerate(final):
        perm[p] = u
    s_ref_moved = s_ref.data.reshape([2] * n)  # axes are qubits n-1..0 (little endian)
    axes = [n - 1 - perm[n - 1 - k] for k in range(n)]
    s_ref_moved = np.transpose(s_ref_moved, axes).reshape(-1)
    # a global phase is allowed (rzz and the fused gate agree exactly, but h-based CX keep it exact as well)
    ov = np.vdot(s_ref_moved, s_net.data)
    diff = float(np.max(np.abs(s_net.data - ov / abs(ov) * s_ref_moved)))
    ncz = sum(1 for x in net.data if x.operation.name == "cz")
    met = set()
    at = list(range(n))
    for layer in range(n):
        for p in range(layer % 2, n - 1, 2):
            met.add(tuple(sorted((at[p], at[p + 1]))))
            at[p], at[p + 1] = at[p + 1], at[p]
    return {"n": n, "max_amp_diff": diff, "cz": ncz, "cz_formula": 3 * n * (n - 1) // 2,
            "pairs_met": len(met), "pairs": n * (n - 1) // 2, "reversed": final == list(range(n))[::-1]}


def table(ns, r_range=None):
    import newq_common as N
    import cost
    r_lo, r_hi = r_range or N.retention_from_split_night()
    rows = []
    for n in ns:
        c = counts(n)
        c["retention_low"] = cost.retention(c["cz"], r_lo)
        c["retention_high"] = cost.retention(c["cz"], r_hi)
        c["one_qubit_cz"] = 3 * (n - 1) if n > 1 else 0   # each logical qubit takes part in n-1 fused gates
        c["one_position_cz"] = 3 * n if n > 2 else 3 * (n - 1)   # an inner chain position is in a brick every layer
        c["one_qubit_low"] = r_lo ** c["one_qubit_cz"]
        c["one_qubit_high"] = r_hi ** c["one_qubit_cz"]
        rows.append(c)
    return rows, (r_lo, r_hi)


def build_on_device(dev_path, n, out, avoid=None, seed=0):
    """The network on the device's chain (path_scan avoiding the given edges), on the full device width, with a
    measurement of every chain qubit; returns (circuit, chain, final)."""
    import newq_common as N
    import split1014 as S
    from qiskit import qpy
    dev = S.load_dev(dev_path)
    bad = set()
    if avoid:
        bad = {tuple(sorted(e["qubits"] if isinstance(e, dict) else e)) for e in json.load(open(avoid))["edges"]}
    chain = N.path_scan(dev, n, bad=frozenset(bad))
    if chain is None:
        raise SystemExit(f"STOP: no chain of {n} on this record")
    th = random_thetas(n, np.random.default_rng(seed))
    qc, final = network(n, th, positions=chain, width=dev.num_qubits)
    from qiskit import ClassicalRegister
    cr = ClassicalRegister(n, "c")
    qc.add_register(cr)
    for p, q in enumerate(chain):
        qc.measure(q, cr[p])
    with open(out, "wb") as f:
        qpy.dump(qc, f)
    return qc, chain, final


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("table")
    t.add_argument("--n", default="4..16")
    t.add_argument("--json")
    v = sub.add_parser("verify")
    v.add_argument("--nmax", type=int, default=10)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("n", type=int)
    b.add_argument("out")
    b.add_argument("--avoid")
    b.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    if a.cmd == "table":
        lo, hi = (int(x) for x in a.n.split(".."))
        rows, (r_lo, r_hi) = table(range(lo, hi + 1))
        import cost
        print(f"swap network, all-to-all ZZ on a chain; model L = r^(2 N_cz), r {cost.r_text(r_lo, r_hi)} "
              "(the split night, unrounded); one logical qubit: r^(CZ it takes part in)")
        print("| n | fused gates | CZ | CZ layers | L (whole register) | CZ on one logical qubit | r^that | CZ on an inner position |")
        print("|---|---|---|---|---|---|---|---|")
        for c in rows:
            print(f"| {c['n']} | {c['fused_gates']} | {c['cz']} | {c['cz_layers']} | "
                  f"{c['retention_low']:.2f}..{c['retention_high']:.2f} | {c['one_qubit_cz']} | "
                  f"{c['one_qubit_low']:.2f}..{c['one_qubit_high']:.2f} | {c['one_position_cz']} |")
        if a.json:
            json.dump({"r": [r_lo, r_hi], "rows": rows}, open(a.json, "w"), indent=1)
        return 0
    if a.cmd == "verify":
        ok = True
        for n in range(2, a.nmax + 1):
            r = verify(n, seed=n)
            good = r["max_amp_diff"] < 1e-9 and r["cz"] == r["cz_formula"] and r["pairs_met"] == r["pairs"] and r["reversed"]
            ok &= good
            print(f"verify n={n}: max amplitude difference {r['max_amp_diff']:.1e}; CZ {r['cz']} (formula {r['cz_formula']}); "
                  f"pairs met {r['pairs_met']} of {r['pairs']}; order reversed {r['reversed']}: {'PASS' if good else 'FAIL'}")
        print("verify ALL PASS" if ok else "verify FAIL")
        return 0 if ok else 1
    qc, chain, final = build_on_device(a.dev, a.n, a.out, a.avoid, a.seed)
    print(f"build: n={a.n} on the chain {chain}; {sum(1 for x in qc.data if x.operation.name == 'cz')} CZ; "
          f"logical qubit at each chain position after the network: {final}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
