"""Shared parts of the three question drafts of 2026-12-07 g (not declared): return_night, size_night, arrow_night.

Workplace Claude, 2026-12-07; author The Architect. Home's instruction g of 2026-12-07 (the owner's decision at 14:53).
Read only of the device record's couplers, failed lists and instruction lengths; no error number.

  - tfim_step / tfim_u / tfim_u_dagger: a symmetric Trotter step of the transverse-field Ising chain
    H = J sum Z_i Z_{i+1} + h sum X_i (a real Hamiltonian): rx(h) on every qubit, rzz(2 J) on every bond, rx(h) on
    every qubit. Each factor is exp(-i A) with A real symmetric and the step is a palindrome, so the product U of
    identical steps has U^T = U and U-dagger = conj(U): U|s> and U-dagger|s> give the same probabilities for any
    computational state s (checked numerically by same_probabilities). U-dagger is written out as the reversed
    sequence with every angle negated, not by Qiskit's inverse().
  - chains: path_scan, a simple path of n working qubits on working couplers (a chain that may bend; the owner's
    decision of 2026-12-07 13:04 CET), searched from the bottom (arrangement A) or the top (arrangement B) of the
    qubit numbers, avoiding the edges dropped by an edge-scan score file (bad_edges_from); avoided_check, no CZ on a
    dropped edge. chain_scan (consecutive numbers only) is kept for the drafts' records.
  - length_dt: psf_os.compiled.schedule on the device record's instruction lengths.
  - the model numbers for "the existing theory": a global depolarising mix P = L P_exact + (1 - L) / 2^n with
    L = r^(2 N_cz), r the per-CZ retention of one end's <Z> read from the project's own split night of 2026-12-04
    (results/split-2026-12-04/split/score.json, edges 101-102 and 103-104; 102-103 left out as the outlier it was).
    A plain model, written so that "what the existing theory says" is a number before the data; never fitted to the
    data it is compared with.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hyp_common as H  # noqa: E402,F401  (read only)
import split1014 as S  # noqa: E402,F401  (read only)

J_DEFAULT, H_DEFAULT = 0.25, 0.25


def bonds_of(chain, block=None):
    """The chain's bonds (i, i + 1) by position; with block = b, the bonds between blocks of b qubits are left out."""
    return [i for i in range(len(chain) - 1) if block is None or (i + 1) % block]


def tfim_step(qc, chain, J, h, sign=1, block=None):
    for q in chain:
        qc.rx(sign * h, q)
    for i in bonds_of(chain, block):
        qc.rzz(sign * 2 * J, chain[i], chain[i + 1])
    for q in chain:
        qc.rx(sign * h, q)


def tfim_u(nq, chain, steps, J=J_DEFAULT, h=H_DEFAULT, block=None):
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(nq)
    for _ in range(steps):
        tfim_step(qc, chain, J, h, block=block)
    return qc


def tfim_u_dagger(nq, chain, steps, J=J_DEFAULT, h=H_DEFAULT, block=None):
    """The reversed sequence with every angle negated (the palindromic step reversed is itself)."""
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(nq)
    for _ in range(steps):
        for q in chain:
            qc.rx(-h, q)
        for i in reversed(bonds_of(chain, block)):
            qc.rzz(-2 * J, chain[i], chain[i + 1])
        for q in chain:
            qc.rx(-h, q)
    return qc


def on_chain(qc, chain):
    """The same circuit on qubits 0..n-1 (chain order), measures, barriers and delays left out; None when an
    operation acts on a qubit off the chain (the checks then FAIL, they do not stop)."""
    from qiskit import QuantumCircuit
    pos = {q: i for i, q in enumerate(chain)}
    small = QuantumCircuit(len(chain))
    for x in qc.data:
        if x.operation.name in ("barrier", "measure", "delay"):
            continue
        qs = [qc.find_bit(q).index for q in x.qubits]
        if any(q not in pos for q in qs):
            return None
        small.append(x.operation, [pos[q] for q in qs])
    return small


def probs(small):
    from qiskit.quantum_info import Statevector
    return Statevector(small).probabilities()


def same_probabilities(n, steps, J=J_DEFAULT, h=H_DEFAULT, start=0):
    """max |P(U|s>) - P(U-dagger|s>)| over every outcome, on a state vector (n qubits, start s as an integer)."""
    from qiskit import QuantumCircuit
    import numpy as np
    chain = list(range(n))
    a, b = QuantumCircuit(n), QuantumCircuit(n)
    for i in range(n):
        if (start >> i) & 1:
            a.x(i)
            b.x(i)
    a.compose(tfim_u(n, chain, steps, J, h), inplace=True)
    b.compose(tfim_u_dagger(n, chain, steps, J, h), inplace=True)
    return float(np.max(np.abs(probs(a) - probs(b))))


def bad_edges_from(score_file, drop_top, reasons="a,b"):
    """Edges to avoid from an edge_scan score.json: NEGATIVE AT K, and the top share drop_top of the edges by d.
    Also takes tools/avoid_edges.py's list (results/<scan>/avoid_edges.json; workplace 2026-12-08): then the edges
    carrying one of the given reasons are avoided (default a and b, the three questions' rule; drop_top is not used,
    the list's own rule b is recorded instead)."""
    if not score_file:
        return set(), dict(source=None)
    sc = json.load(open(score_file))
    if "rows" not in sc and isinstance(sc.get("edges"), list):
        want = set(reasons.split(","))
        bad = {tuple(sorted(e["qubits"])) for e in sc["edges"] if want & set(e["reasons"])}
        return bad, dict(source=os.path.relpath(os.path.abspath(score_file), ROOT), reasons=sorted(want),
                         rule={k: v for k, v in sc["rule"].items() if k in want}, dropped=len(bad),
                         edges=sorted([list(e) for e in bad]))
    rows = sorted(sc["rows"], key=lambda r: -r["d"])
    k = int(round(len(rows) * drop_top))
    bad = {tuple(sorted(int(x) for x in r["edge"].split("-"))) for r in rows[:k]}
    bad |= {tuple(sorted(int(x) for x in e.split("-"))) for e in sc.get("negative_at_kmax", [])}
    return bad, dict(source=os.path.relpath(os.path.abspath(score_file), ROOT), drop_top=drop_top, dropped=len(bad),
                     edges=sorted([list(e) for e in bad]))


def chain_scan(dev, n, bad=frozenset(), from_top=False, avoid_qubits=frozenset()):
    """The first run q..q+n-1 of working qubits on working couplers not in bad, scanning q upward (A) or downward (B)."""
    failed = set(dev.failed_qubits) | set(avoid_qubits)
    work = dev.working_couplers()
    starts = range(dev.num_qubits - n, -1, -1) if from_top else range(dev.num_qubits - n + 1)
    for q in starts:
        qs = list(range(q, q + n))
        if any(x in failed for x in qs):
            continue
        bonds = [tuple(sorted((qs[i], qs[i + 1]))) for i in range(n - 1)]
        if all(b in work and b not in bad for b in bonds):
            return qs
    return None


def path_scan(dev, n, bad=frozenset(), from_top=False, avoid_qubits=frozenset(), limit=2_000_000):
    """A chain that may bend: a simple path of n working qubits on working couplers not in bad, found by a depth-first
    search in a fixed order, start qubits and neighbours upward (A) or both downward (B). The same record and the same
    bad edges always give the same path. None when there is none; SystemExit when the search passes limit steps.
    (Owner's decision 2026-12-07 13:04 CET: chains may bend, so that the avoided edges leave two places.)"""
    failed = set(dev.failed_qubits) | set(avoid_qubits)
    adj = {}
    for a, b in dev.working_couplers():
        e = tuple(sorted((a, b)))
        if e in bad or a in failed or b in failed:
            continue
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    order = sorted(adj, reverse=from_top)
    steps = 0
    for s in order:
        stack = [(s, (s,))]
        while stack:
            v, p = stack.pop()
            steps += 1
            if steps > limit:
                raise SystemExit(f"STOP: the path search passed {limit} steps")
            if len(p) == n:
                return list(p)
            seen = set(p)
            # pushed in reverse so that the first neighbour in the fixed order is tried first
            for w in sorted(adj[v], reverse=not from_top):
                if w not in seen:
                    stack.append((w, p + (w,)))
    return None


def cz_pairs(qc):
    """The qubit pairs that take a CZ in qc (sorted pairs)."""
    out = set()
    for x in qc.data:
        if x.operation.name == "cz":
            out.add(tuple(sorted(qc.find_bit(q).index for q in x.qubits)))
    return out


def avoided_check(qc, avoided):
    """PASS when no CZ of qc acts on an avoided edge (avoided: a list of [a, b])."""
    hit = sorted(cz_pairs(qc) & {tuple(sorted(e)) for e in avoided})
    return "PASS" if not hit else f"FAIL CZ on avoided edges {hit[:4]}"


def length_dt(qc, dev):
    from psf_os.compiled import schedule
    s = schedule(qc, dev.timing)
    return None if s is None or "missing" in s else s["length_dt"]


def retention_from_split_night():
    """(low, high) per-CZ retention of one end's <Z>, from the split night's SQ-B (101-102, 103-104), k = 0 to 16."""
    sc = json.load(open(os.path.join(ROOT, "results", "split-2026-12-04", "split", "score.json")))
    out = []
    for e in ("101-102", "103-104"):
        z = sc["SQ_B"][e]["z_by_k"]
        z0, z16 = sum(z["0"]) / 2, sum(z["16"]) / 2
        out.append((z16 / z0) ** (1 / 16))
    return min(out), max(out)


def model_p(p_exact, n, n_cz, r):
    lam = r ** (2 * n_cz)
    return lam * p_exact + (1 - lam) / 2 ** n
