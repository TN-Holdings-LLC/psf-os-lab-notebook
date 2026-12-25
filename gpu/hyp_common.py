"""Shared parts of the three hypothesis drafts of 2026-12-07 (not declared): echo_night, demon_night, wall_night.

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 6. Read only of the device
record's couplers, failed lists and instruction lengths (Device.timing); no error number.

  - chain_of(dev, n): the first run of n consecutive physical qubits q, q+1, ..., q+n-1 (scanning q from 0) whose
    qubits are working and whose couplers (q+i, q+i+1) are all working: a fixed rule from the record alone.
  - to_device(qc): the circuit in the device's gates (cz, rz, sx, x, with measure, barrier, delay and if_else) by
    Qiskit's BasisTranslator alone: no optimisation pass runs, so nothing cancels (U followed by U-dagger stays).
  - records and job: one circuit per record in OUT/runs, then psf_os.job.assemble (as split1014).
  - the checks every draft shares: the gate set, the planned CZ count, the time grid, the planned qubits.
  - counts helpers and made-up counts for dry runs of score (never a result).
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import split1014 as S  # noqa: E402  (read only: load_dev, sha256_file, _counts_by_name)

GATES = {"cz", "rz", "sx", "x", "delay", "measure", "barrier", "if_else"}


def working_pairs(dev):
    """The record's couplers less its failed couplers, both as sorted pairs: a coupler is one undirected edge, however
    the record wrote it (2026-12-23 draft, the rule of gpu/demon_place.py since 2026-12-22j)."""
    return {tuple(sorted(e)) for e in dev.couplers} - {tuple(sorted(e)) for e in dev.failed_couplers}


def chain_of(dev, n):
    bad = set(dev.failed_qubits)
    work = working_pairs(dev)
    for q in range(dev.num_qubits - n + 1):
        qs = list(range(q, q + n))
        if any(x in bad for x in qs):
            continue
        if all(tuple(sorted((qs[i], qs[i + 1]))) in work for i in range(n - 1)):
            return qs
    raise SystemExit(f"STOP: no run of {n} consecutive working qubits on working couplers in the record")


def avoid_list(path, reasons="a,b,c"):
    """The avoided edges of tools/avoid_edges.py's list (results/<scan>/avoid_edges.json) with one of the given
    reasons, as sorted pairs; and a record of where they came from. (Workplace 2026-12-08: the echo, demon and wall
    drafts use a, b and c, the owner's rule of 2026-12-07 12:54 CET; c was added after the data, for placement only.)"""
    if not path:
        return set(), None
    doc = json.load(open(path))
    want = set(reasons.split(","))
    bad = {tuple(sorted(e["qubits"])) for e in doc["edges"] if want & set(e["reasons"])}
    return bad, dict(source=os.path.relpath(os.path.abspath(path), os.path.dirname(HERE)), reasons=sorted(want),
                     note_c=doc.get("note_c"), avoided=sorted([list(e) for e in bad]))


def chain_avoiding(dev, n, bad, start=0):
    """chain_of's rule (the first run of n consecutive working qubits on working couplers, scanning upward) with no
    bond on an avoided edge, the scan beginning at qubit start (default 0; the owner's decision of 2026-12-08 puts the
    wall and echo at 84..95 with start 84). chain_of itself is unchanged."""
    fail = set(dev.failed_qubits)
    work = working_pairs(dev)
    for q in range(start, dev.num_qubits - n + 1):
        qs = list(range(q, q + n))
        if any(x in fail for x in qs):
            continue
        bonds = [tuple(sorted((qs[i], qs[i + 1]))) for i in range(n - 1)]
        if all(b in work and b not in bad for b in bonds):
            return qs
    raise SystemExit(f"STOP: no run of {n} consecutive working qubits whose bonds avoid the listed edges")


def avoided_cz_check(qc, avoided):
    """PASS when no CZ of qc acts on an avoided edge (avoided: list of [a, b]; empty or None passes)."""
    pairs = set()
    for x in qc.data:
        if x.operation.name == "cz":
            pairs.add(tuple(sorted(qc.find_bit(q).index for q in x.qubits)))
    hit = sorted(pairs & {tuple(sorted(e)) for e in (avoided or [])})
    return "PASS" if not hit else f"FAIL CZ on avoided edges {hit[:4]}"


_LOGICAL = {}   # 2026-12-25 (fix 4): id of a compiled circuit -> (that circuit, its logical circuit), for write_records


def to_device(qc):
    from qiskit.circuit.equivalence_library import SessionEquivalenceLibrary
    from qiskit.transpiler import PassManager
    from qiskit.transpiler.passes import BasisTranslator
    pm = PassManager([BasisTranslator(SessionEquivalenceLibrary, ["cz", "rz", "sx", "x", "measure", "barrier",
                                                                   "delay", "if_else"])])
    out = pm.run(qc)
    _LOGICAL[id(out)] = (out, qc)
    return out


def count_ops_deep(qc):
    """Operation counts including the bodies of if_else blocks."""
    out = {}
    for x in qc.data:
        out[x.operation.name] = out.get(x.operation.name, 0) + 1
        for blk in getattr(x.operation, "blocks", ()):
            for k, v in count_ops_deep(blk).items():
                out[k] = out.get(k, 0) + v
    return out


def write_records(dev, out, items, kind, draft, shots, extra_rec=None):
    """items: [(name, circuit, record fields)]. Writes OUT/runs and returns the names."""
    from qiskit import qpy
    runs = os.path.join(out, "runs")
    os.makedirs(runs)
    for name, qc, fields in items:
        qf = os.path.join(runs, name + ".qpy")
        with open(qf, "wb") as fh:
            qpy.dump([qc], fh)
        rec = dict(kind=kind, draft=draft, psfos_role="user", device=dev.name, valid=True, shots=shots,
                   export=dict(qpy=name + ".qpy", circuits=1, sha256=S.sha256_file(qf)))
        rec.update(fields)
        rec.update(extra_rec or {})
        json.dump(rec, open(os.path.join(runs, name + ".json"), "w"), indent=1)
    # 2026-12-25 (fix 4): the logical circuits of those made by to_device, in OUT/logical/ (never in runs/)
    import logical_keep
    logical_keep.write(out, [(name, _LOGICAL[id(qc)][1]) for name, qc, _ in items
                             if id(qc) in _LOGICAL and _LOGICAL[id(qc)][0] is qc])
    return [i[0] for i in items]


def assemble(dev, out, shots, n, extra, max_seconds=120):
    from psf_os import job as J
    man = J.assemble(dev, os.path.join(out, "runs"), os.path.join(out, "job"), max_seconds=max_seconds, extra=extra)
    formula = 2.6 + 0.000269 * n * shots
    dly = (man.get("delays") or {}).get("delay_seconds_per_shot") or 0.0
    est = dict(circuits=n, shots=shots, seconds_formula=round(formula, 1),
               seconds_formula_plus_delays=round(formula + shots * dly, 1), psf_os_model=man["qpu_seconds_model"])
    json.dump(est, open(os.path.join(out, "estimate.json"), "w"), indent=1)
    return est


def common_checks(qc, dev, planned_qubits, cz_planned):
    from psf_os.job import delay_grid_problems
    ops = count_ops_deep(qc)
    r = {}
    bad = sorted(set(ops) - GATES)
    r["gates"] = "PASS" if not bad else f"FAIL {bad}"
    r["cz_count"] = "PASS" if ops.get("cz", 0) == cz_planned else f"FAIL {ops.get('cz', 0)} CZ, planned {cz_planned}"
    grid = delay_grid_problems([qc], dev.timing)
    r["grid"] = "PASS" if not grid else f"FAIL {grid[:2]}"
    used = set()
    pairs = set()

    def walk(c, qmap):
        for x in c.data:
            qs = [qmap[c.find_bit(q).index] for q in x.qubits]
            if x.operation.name != "barrier":
                used.update(qs)
            if x.operation.name == "cz":
                pairs.add(tuple(sorted(qs)))
            for blk in getattr(x.operation, "blocks", ()):
                walk(blk, {blk.find_bit(bq).index: qs[i] for i, bq in enumerate(blk.qubits)})
    walk(qc, {i: i for i in range(qc.num_qubits)})
    work = working_pairs(dev)
    off = sorted(used - set(planned_qubits)) + [p for p in pairs if p not in work]
    r["qubits"] = "PASS" if not off else f"FAIL {off[:4]}"
    return r


def z_of(counts, measured, q):
    return S._z(counts, measured, q)


def p_all_zero(counts, measured, qs):
    """P(every qubit of qs reads 0) and its binomial SE; clbit k holds measured[k] (rightmost character = clbit 0)."""
    idx = [measured.index(q) for q in qs]
    n = sum(counts.values())
    k = sum(v for key, v in counts.items() if all(key[len(key) - 1 - i] == "0" for i in idx))
    p = k / n
    return p, (p * (1 - p) / n) ** 0.5


def fake_counts(out, z_of_qubit, seed):
    """Made-up counts for a dry run of score (never a result): every measured qubit independent, with <Z> given by
    z_of_qubit(record, qubit). Written over OUT/job/raw_counts.json with FAKE in every header field."""
    rng = random.Random(seed)
    runs = os.path.join(out, "runs")
    man = json.load(open(os.path.join(out, "job", "manifest.json")))
    rows = []
    for i, p in enumerate(man["pubs"]):
        nm = man["cells"][p["cell"]]["name"]
        r = json.load(open(os.path.join(runs, nm + ".json")))
        meas = r["measured"]
        counts = {}
        for _ in range(r["shots"]):
            bits = ["1" if rng.random() < (1 - z_of_qubit(r, q)) / 2 else "0" for q in meas]
            key = "".join(reversed(bits))
            counts[key] = counts.get(key, 0) + 1
        rows.append(dict(pub=i, counts=counts))
    json.dump(dict(fetched="FAKE (made-up counts for a dry run of score; never a result)", job_id="FAKE",
                   status="FAKE", rows=rows), open(os.path.join(out, "job", "raw_counts.json"), "w"))
