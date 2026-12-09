"""A far CZ through a row of helper qubits, by measurement (prototype D; home's instruction 2026-12-09 c).

Workplace Claude, 2026-12-09; author The Architect. A prototype, not adopted; no declared tool changes; no device.

The circuit, for two qubits a and b at chain distance d (positions 0 and d, the d - 1 qubits between them fresh in
|0>): Bell pairs on the helpers, Bell measurements between the pairs (entanglement swapping) so that a Bell pair joins
the helper next to a and the helper next to b; then the non-local CZ of Eisert et al. (2000): CX from a to its helper,
that helper measured in Z; CZ from the far helper to b; the far helper measured in X. Every two-qubit gate is a CZ
between chain neighbours (CX = h CZ h on the target, h written rz sx rz), d CZ in all, in at most 3 CZ layers
whatever d is, and d - 1 measurements. No gate acts on a helper after it is measured, and the corrections are only
    Z on a  when the XOR of the X-type outcomes is 1,      Z on b  when the XOR of the Z-type outcomes is 1,
applied after everything else. So:
  - for a Z-basis reading of a and b, the corrections change no count (Z flips no bit): no feed-forward at all;
  - before later gates, the corrections can be carried as a Pauli frame (in software) through Clifford gates, or
    applied in real time. psf-os's feed-forward job (psf_os.feedforward) takes conditionals on one bit or a register
    value table, no expressions (IBM runs neither); a parity of k bits as a value table is 2^(k-1) tests.

verify: the measurements are deferred to the end (allowed: nothing acts on a measured helper afterwards), every
outcome string of the helpers is taken in turn on the state vector, the stated corrections are applied, and the state
of (spectator, a, b) is compared with CZ_ab applied to the same random input (a spectator entangled with a and b makes
the check see phases). Noiseless, small d.

  python proto/arm-isa/teleport_cz.py verify [--dmax 8]
  python proto/arm-isa/teleport_cz.py table EDGES_DIR [--dmax 12] [--json OUT.json]
      (the comparison with the swap route; the read-out error guess from the edge scan's own k = 0 readings)
"""
import argparse
import itertools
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
    qc.rz(math.pi / 2, q)
    qc.sx(q)
    qc.rz(math.pi / 2, q)


def _cx(qc, c, t):
    _h(qc, t)
    qc.cz(c, t)
    _h(qc, t)


def circuit(d, deferred=True):
    """(circuit, za_bits, zb_bits, x_measured). Positions: a = 0, helpers 1..d-1, b = d. With deferred=True the
    circuit holds no measurement (verify measures at the end); the helpers to be read in X get their h here, so every
    helper is then read in Z. za_bits / zb_bits: the helpers whose outcomes XOR into the Z correction on a / on b."""
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(d + 1)
    a, b = 0, d
    m = d - 1
    e = list(range(1, d))
    za, zb, xmeas = [], [], []
    if m == 0:
        qc.cz(a, b)
        return qc, za, zb, xmeas
    if m == 1:
        _cx(qc, a, e[0])
        qc.cz(e[0], b)
        _h(qc, e[0]); xmeas.append(e[0]); za.append(e[0])
        return qc, za, zb, xmeas
    # the helpers that form Bell pairs: all of them when m is even; all but the first when m is odd
    first = 0 if m % 2 == 0 else 1
    pair_h = e[first:]
    # layer 1: Bell pairs (h on the first of each pair, CX to the second); for odd m also CX a -> e1 (cat of a and e1)
    for i in range(0, len(pair_h), 2):
        _h(qc, pair_h[i])
        _cx(qc, pair_h[i], pair_h[i + 1])
    if first == 1:
        _cx(qc, a, e[0])
    # layer 2: Bell measurements between neighbouring pairs: CX(x -> y), h on x; x is X-type (Z on the far end's
    # partner -> Z on a), y is Z-type (X on the far end -> Z on b)
    for i in range(1, len(pair_h) - 1, 2):
        x, y = pair_h[i], pair_h[i + 1]
        _cx(qc, x, y)
        _h(qc, x); xmeas.append(x)
        za.append(x)
        zb.append(y)
    # joining a to the near end of the Bell pair: CX(a -> near) for even m, CX(e1 -> near) for odd m; near read in Z
    near, far = pair_h[0], pair_h[-1]
    _cx(qc, a if first == 0 else e[0], near)
    zb.append(near)
    if first == 1:   # e1 leaves the cat: read in X
        _h(qc, e[0]); xmeas.append(e[0]); za.append(e[0])
    # the far end acts on b, then is read in X
    qc.cz(far, b)
    _h(qc, far); xmeas.append(far); za.append(far)
    return qc, za, zb, xmeas


def counts(d):
    qc, za, zb, _ = circuit(d)
    import layers as Ly
    lay = Ly.from_circuit(qc)
    return {"d": d, "cz": sum(1 for x in qc.data if x.operation.name == "cz"), "cz_layers": len(lay.layers),
            "measurements": d - 1, "za_bits": len(za), "zb_bits": len(zb),
            "value_table_tests": (2 ** (len(za) - 1) if za else 0) + (2 ** (len(zb) - 1) if zb else 0)}


def verify(d, seed=0):
    """Max over helper outcomes of |<target|result>| deviation (1 - overlap), the outcomes taken, and the CZ count."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    rng = np.random.default_rng(seed)
    qc, za, zb, _ = circuit(d)
    n = d + 2                       # chain 0..d and a spectator at index d+1
    s_q = d + 1
    prep = QuantumCircuit(n)
    for q in (0, d, s_q):
        prep.ry(float(rng.uniform(0, math.pi)), q)
        prep.rz(float(rng.uniform(0, 2 * math.pi)), q)
    prep.cz(0, s_q)                 # entangle the spectator with a and b (any entangling gates; these are not chain CZ)
    prep.cx(s_q, d)
    prep.ry(float(rng.uniform(0, math.pi)), s_q)
    full = QuantumCircuit(n)
    full.compose(qc, qubits=list(range(d + 1)), inplace=True)
    psi = Statevector(prep).evolve(full).data.reshape([2] * n)     # axis k is qubit n-1-k
    target = QuantumCircuit(n)
    target.cz(0, d)
    tgt = Statevector(prep).evolve(target).data.reshape([2] * n)
    helpers = list(range(1, d))
    keep = [0, d, s_q]
    # target restricted to the helpers in |0> (they start in |0> and the target does not touch them)
    idx0 = [slice(None)] * n
    for h in helpers:
        idx0[n - 1 - h] = 0
    tgt_k = tgt[tuple(idx0)].reshape(-1)
    worst, taken = 0.0, 0
    for out in itertools.product((0, 1), repeat=len(helpers)):
        idx = [slice(None)] * n
        for h, v in zip(helpers, out):
            idx[n - 1 - h] = v
        branch = psi[tuple(idx)].copy()   # remaining axes: qubits in keep, in decreasing index order
        p = float(np.vdot(branch, branch).real)
        if p < 1e-12:
            continue
        taken += 1
        ov = dict(zip(helpers, out))
        fa = sum(ov[h] for h in za) % 2
        fb = sum(ov[h] for h in zb) % 2
        # apply Z on a (qubit 0) and on b (qubit d): axes of branch are qubits sorted decreasing: s_q, d, 0
        order = sorted(keep, reverse=True)
        b3 = branch.reshape([2] * len(keep))
        for q, f in ((0, fa), (d, fb)):
            if f:
                ax = order.index(q)
                sl = [slice(None)] * len(keep)
                sl[ax] = 1
                b3[tuple(sl)] *= -1
        res = b3.reshape(-1) / math.sqrt(p)
        dev = 1 - abs(np.vdot(tgt_k, res))
        worst = max(worst, dev)
    ncz = sum(1 for x in qc.data if x.operation.name == "cz")
    return {"d": d, "worst_one_minus_overlap": worst, "outcomes_taken": taken, "cz": ncz}


def readout_guess(edges_dir):
    """Per qubit (1 - mean <Z> at k = 0) / 2 from the edge scan's own k = 0 readings (sx, delay, sx-dagger, measure:
    ideal |0>): a read-out error with the delay's loss in it, so above the read-out alone. Returns quartiles."""
    import split1014 as S
    cnt = S._counts_by_name(edges_dir)
    z0 = {}
    runs = os.path.join(edges_dir, "runs")
    for f in sorted(os.listdir(runs)):
        if not f.endswith(".json"):
            continue
        r = json.load(open(os.path.join(runs, f)))
        if r["k"] != 0:
            continue
        for e in r["edges"]:
            for q in e:
                z0.setdefault(q, []).append(S._z(cnt[f[:-5]], r["measured"], q)[0])
    eps = sorted((1 - sum(v) / len(v)) / 2 for v in z0.values())
    q = lambda p: float(np.quantile(eps, p))
    return {"qubits": len(eps), "q25": q(0.25), "median": q(0.5), "q75": q(0.75)}


def table(dmax, edges_dir, r_range=None):
    import newq_common as N
    r_lo, r_hi = r_range or N.retention_from_split_night()
    ro = readout_guess(edges_dir)
    rows = []
    for d in range(1, dmax + 1):
        c = counts(d)
        sw = 3 * (d - 1) + 1            # swap a over to b's neighbour, then CZ (a ends next to b)
        sw_back = 6 * (d - 1) + 1       # and back again
        row = dict(c)
        row["swap_cz"] = sw
        row["swap_cz_back"] = sw_back
        row["swap_L"] = [r_lo ** (2 * sw), r_hi ** (2 * sw)]
        row["swap_back_L"] = [r_lo ** (2 * sw_back), r_hi ** (2 * sw_back)]
        cz_L = [r_lo ** (2 * c["cz"]), r_hi ** (2 * c["cz"])]
        # each measurement error flips a correction: a factor (1 - 2 eps) per helper read (guess, not measured)
        m = c["measurements"]
        row["teleport_L"] = [cz_L[0] * (1 - 2 * ro["q75"]) ** m, cz_L[1] * (1 - 2 * ro["q25"]) ** m]
        row["teleport_L_median_eps"] = [cz_L[0] * (1 - 2 * ro["median"]) ** m, cz_L[1] * (1 - 2 * ro["median"]) ** m]
        rows.append(row)
    return rows, (r_lo, r_hi), ro


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verify")
    v.add_argument("--dmax", type=int, default=8)
    t = sub.add_parser("table")
    t.add_argument("edges_dir")
    t.add_argument("--dmax", type=int, default=12)
    t.add_argument("--json")
    a = ap.parse_args(argv)
    if a.cmd == "verify":
        ok = True
        for d in range(1, a.dmax + 1):
            for seed in (1, 2, 3):
                r = verify(d, seed)
                good = r["worst_one_minus_overlap"] < 1e-9 and r["cz"] == d
                ok &= good
            c = counts(d)
            print(f"verify d={d}: 3 random inputs, {r['outcomes_taken']} helper outcomes each; worst 1 - overlap "
                  f"{r['worst_one_minus_overlap']:.1e}; CZ {r['cz']} in {c['cz_layers']} CZ layers, {d - 1} measurements: "
                  f"{'PASS' if good else 'FAIL'}")
        print("verify ALL PASS" if ok else "verify FAIL")
        return 0 if ok else 1
    rows, (r_lo, r_hi), ro = table(a.dmax, a.edges_dir)
    import cost
    print(f"far CZ at chain distance d; model L = r^(2 N_cz), r {cost.r_text(r_lo, r_hi)} (the split night, unrounded). Read-out error "
          f"guess eps from the edge scan's own k = 0 readings ({ro['qubits']} qubits): quartiles {ro['q25']:.3f} / "
          f"{ro['median']:.3f} / {ro['q75']:.3f} (with the delay's loss in it). Teleport: L x (1 - 2 eps)^(d-1), "
          "a guess (not measured): mid-circuit read-out and the waiting for it are not in it.")
    print("| d | swap: CZ (one way) | L | swap and back: CZ | L | teleport: CZ | CZ layers | measurements | L x read-out (eps q75..q25) | value-table tests |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['d']} | {r['swap_cz']} | {r['swap_L'][0]:.2f}..{r['swap_L'][1]:.2f} | {r['swap_cz_back']} | "
              f"{r['swap_back_L'][0]:.2f}..{r['swap_back_L'][1]:.2f} | {r['cz']} | {r['cz_layers']} | {r['measurements']} | "
              f"{r['teleport_L'][0]:.2f}..{r['teleport_L'][1]:.2f} | {r['value_table_tests']} |")
    if a.json:
        json.dump({"r": [r_lo, r_hi], "readout_guess": ro, "rows": rows}, open(a.json, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
