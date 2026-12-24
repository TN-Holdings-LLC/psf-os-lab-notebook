"""Draft of 2026-12-07 (not declared): a health check of every coupler of a device, made of the project's own circuits.

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 3-1 (plan E-6 and E-1 in one).
The split night of 2026-12-04 (results/split-2026-12-04) showed one edge, 102-103, set apart from its neighbours by 16
CZ alone (<Z> of its ends from 0.9 at k = 0 to -0.26 at k = 16). This tool carries that circuit, part B of
gpu/split1014.py, to every working coupler of the device: both ends in superposition (sx), k CZ with barriers between
them, sx-dagger (rz(pi) sx rz(pi)), measured; ideal |00> for every even k; a delay of (K - k) x the edge's CZ length on
both ends before the CZ keeps every circuit as long as its k = K one. Many edges share one circuit: a group of edges
that are far enough apart (the spacing rule below), each edge on its own qubits, no gate between two edges.

  facts   DEV [--spacing 0|1]              how many circuits cover the device's working couplers
  build   DEV OUT [--k 0,16] [--spacing 1] [--shots 1000] [--max-seconds S]
  check   OUT DEV                          (also run at the end of build)
  score   OUT                              the words (below) from OUT/job/raw_counts.json
  fake    OUT [--seed N]                   writes made-up counts for a dry run of score (never a result)

The spacing rule [OWNER]: --spacing 1 (proposed): two edges in one circuit share no qubit and no qubit of one is
coupled to a qubit of the other (at least one qubit between them); --spacing 0: they only share no qubit (a matching).
The groups are made by a greedy colouring of the edges' conflict graph in a fixed order (the couplers sorted), so the
same device record always gives the same groups.

The reading (written before any data; 2 SE, binomial SEs, as the split night):
  - per edge, d = the mean over its two ends of <Z> at k = 0 minus at k = K, SE = the two ends' SEs in quadrature / 2
    (each end's SE the two circuits' binomial SEs in quadrature): FALLS WITH CZ when d > 2 SE, NO FALL SEEN otherwise;
  - beside, no word: NEGATIVE AT K when the ends' mean <Z> at k = K is below 0 by more than 2 of its SE (the mark of an
    error that adds up in one direction, as 102-103); the edges ranked by d.

Reads only the device record's couplers, failed lists and instruction lengths (Device.timing); no error number.
gpu/split1014.py and gpu/ohm_ruler_dd.py are imported read only.
"""
import argparse
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ohm_ruler_dd as D  # noqa: E402  (read only: durations_of, alap_times)
import split1014 as S  # noqa: E402  (read only: load_dev, cz_len, sxdg, sha256_file)

GATES = {"cz", "rz", "sx", "x", "delay", "measure", "barrier"}


def working_edges(dev):
    bad = set(dev.failed_qubits)
    return sorted(tuple(sorted(e)) for e in dev.working_couplers() if e[0] not in bad and e[1] not in bad)


def groups_of(dev, spacing):
    """Edges in groups that may share a circuit, by a greedy colouring of the conflict graph (fixed order)."""
    edges = working_edges(dev)
    adj = {}
    for a, b in dev.couplers:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    def near(e):
        s = set(e)
        if spacing:
            for q in e:
                s |= adj.get(q, set())
        return s

    groups, used = [], []          # used[i]: qubits blocked by group i
    for e in edges:
        for i, g in enumerate(groups):
            if not (set(e) & used[i]) and not (near(e) & {q for f in g for q in f}):
                g.append(e)
                used[i] |= near(e)
                break
        else:
            groups.append([e])
            used.append(set(near(e)))
    return groups


def circuit(dev, group, k, kmax):
    from qiskit import ClassicalRegister, QuantumCircuit
    from qiskit.circuit import Delay
    measured = [q for e in group for q in e]
    qc = QuantumCircuit(dev.num_qubits)
    qc.add_register(ClassicalRegister(len(measured), "meas"))
    for a, b in group:
        L = S.cz_len(dev, a, b)
        qc.sx(a)
        qc.sx(b)
        pad = (kmax - k) * L
        if pad:
            qc.append(Delay(pad, "dt"), [a])
            qc.append(Delay(pad, "dt"), [b])
        for _ in range(k):
            qc.barrier(a, b)
            qc.cz(a, b)
        qc.barrier(a, b)
        S.sxdg(qc, a)
        S.sxdg(qc, b)
    qc.barrier(*measured)
    for i, q in enumerate(measured):
        qc.measure(q, i)
    return qc, measured


def name_of(g, k):
    return f"edges_g{g:02d}_k{k:02d}"


def check_circuit(qc, group, k, dev, spacing, du):
    """The checks of one circuit; returns {check: PASS | FAIL ...}."""
    from psf_os.job import delay_grid_problems
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    r = {}
    bad = sorted({x.operation.name for x in qc.data} - GATES)
    r["gates"] = "PASS" if not bad else f"FAIL {bad}"
    own = {q: e for e in group for q in e}
    per_edge = {e: [] for e in group}
    stray = []
    for x in qc.data:
        qs = [qc.find_bit(q).index for q in x.qubits]
        if x.operation.name == "barrier" and len(qs) == len(own):
            continue                                    # the closing barrier over every measured qubit
        es = {own.get(q) for q in qs}
        if None in es or len(es) != 1:
            stray.append((x.operation.name, qs))
            continue
        per_edge[es.pop()].append(x)
    r["edges_apart"] = "PASS" if not stray else f"FAIL {stray[:3]}"
    cz = {e: sum(1 for x in per_edge[e] if x.operation.name == "cz") for e in group}
    wrong = {e: n for e, n in cz.items() if n != k}
    r["cz_count"] = "PASS" if not wrong else f"FAIL {list(wrong.items())[:3]}"
    working = set(working_edges(dev))
    off = [e for e in group if e not in working]
    adj = {}
    for a, b in dev.couplers:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    close = []
    if spacing:
        for i, e in enumerate(group):
            for f in group[i + 1:]:
                if any(q2 in adj.get(q1, set()) for q1 in e for q2 in f):
                    close.append((e, f))
    r["placement"] = "PASS" if not off and not close else f"FAIL off {off[:2]} close {close[:2]}"
    grid = delay_grid_problems([qc], dev.timing)
    r["grid"] = "PASS" if not grid else f"FAIL {grid[:2]}"
    # without noise: each edge on its own two qubits gives |00> with probability 1
    probs = []
    for e in group:
        small = QuantumCircuit(2)
        for x in per_edge[e]:
            if x.operation.name in ("barrier", "delay", "measure"):
                continue
            small.append(x.operation, [e.index(qc.find_bit(q).index) for q in x.qubits])
        probs.append(Statevector(small).probabilities_dict().get("00", 0.0))
    r["ideal"] = "PASS" if all(abs(p - 1) < 1e-9 for p in probs) else f"FAIL min p {min(probs):.6f}"
    return r


def cmd_facts(a):
    dev = S.load_dev(a.dev)
    out = {}
    for sp in (0, 1):
        g = groups_of(dev, sp)
        out[f"spacing_{sp}"] = dict(circuits_per_k=len(g), edges=sum(len(x) for x in g),
                                    edges_per_circuit=[len(x) for x in g])
    out["working_edges"] = len(working_edges(dev))
    out["couplers"] = len(dev.couplers)
    print(json.dumps(out, indent=1))


def cmd_build(a):
    from qiskit import qpy
    from psf_os import job as J
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    ks = [int(x) for x in a.k.split(",")]
    if any(k % 2 for k in ks) or 0 not in ks:
        raise SystemExit("STOP: every k must be even, and k = 0 must be one of them")
    kmax = max(ks)
    groups = groups_of(dev, a.spacing)
    runs = os.path.join(a.out, "runs")
    os.makedirs(runs)
    for gi, g in enumerate(groups):
        for k in ks:
            qc, measured = circuit(dev, g, k, kmax)
            nm = name_of(gi, k)
            qf = os.path.join(runs, nm + ".qpy")
            with open(qf, "wb") as fh:
                qpy.dump([qc], fh)
            rec = dict(kind="edge_scan", draft="prereg/drafts-2026-12-07/edge_scan.md", psfos_role="user",
                       device=dev.name, group=gi, edges=[list(e) for e in g], k=k, k_max=kmax, measured=measured,
                       spacing=a.spacing, valid=True, shots=a.shots,
                       export=dict(qpy=nm + ".qpy", circuits=1, sha256=S.sha256_file(qf)))
            json.dump(rec, open(os.path.join(runs, nm + ".json"), "w"), indent=1)
    man = J.assemble(dev, runs, os.path.join(a.out, "job"), max_seconds=a.max_seconds,
                     extra=dict(edge_scan=dict(k=ks, spacing=a.spacing, groups=[[list(e) for e in g] for g in groups])))
    n = len(groups) * len(ks)
    formula = 2.6 + 0.000269 * n * a.shots
    dly = (man.get("delays") or {}).get("delay_seconds_per_shot") or 0.0
    est = dict(circuits=n, groups=len(groups), edges=sum(len(g) for g in groups), shots=a.shots, k=ks,
               spacing=a.spacing, seconds_formula=round(formula, 1),
               seconds_formula_plus_delays=round(formula + a.shots * dly, 1), psf_os_model=man["qpu_seconds_model"])
    json.dump(est, open(os.path.join(a.out, "estimate.json"), "w"), indent=1)
    print(f"edge_scan build: {est['edges']} edges in {len(groups)} groups (spacing {a.spacing}), k = {ks}: {n} circuits "
          f"x {a.shots} shots; formula {est['seconds_formula']} s, with the delays' term "
          f"{est['seconds_formula_plus_delays']} s; psf-os model {est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


def cmd_check(a):
    from qiskit import qpy
    dev = S.load_dev(a.dev)
    du = D.durations_of(dev)
    runs = os.path.join(a.out, "runs")
    recs = [json.load(open(os.path.join(runs, f))) for f in sorted(os.listdir(runs)) if f.endswith(".json")]
    res, lengths = {}, {}
    for r in recs:
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        g = [tuple(e) for e in r["edges"]]
        nm = name_of(r["group"], r["k"])
        res[nm] = check_circuit(qc, g, r["k"], dev, r["spacing"], du)
        lengths[nm] = int(D.alap_times(qc, du)[2])
    # every working edge once per k; every circuit of a group as long as its k = K one
    ks = sorted({r["k"] for r in recs})
    cover = {k: sorted(tuple(e) for r in recs if r["k"] == k for e in r["edges"]) for k in ks}
    want = working_edges(dev)
    cover_ok = all(cover[k] == want for k in ks)
    kmax = max(ks)
    same = {nm: lengths[nm] == lengths[name_of(int(nm[7:9]), kmax)] for nm in lengths}
    for nm in res:
        res[nm]["same_length"] = "PASS" if same[nm] else \
            f"FAIL {lengths[nm]} dt, k = {kmax}: {lengths[name_of(int(nm[7:9]), kmax)]} dt"
        res[nm]["ok"] = all(v == "PASS" for v in res[nm].values())
    json.dump(dict(results=res, lengths_dt=lengths, covers_every_working_edge=cover_ok),
              open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [nm for nm, v in res.items() if not v["ok"]]
    for nm in fails:
        print(f"FAIL {nm}: " + ", ".join(f"{k} {v}" for k, v in res[nm].items() if v not in ("PASS", True, False)))
    print(f"edge_scan check: {len(res) - len(fails)} of {len(res)} PASS; every working edge once per k: {cover_ok}")
    ok = not fails and cover_ok
    print("edge_scan check ALL PASS" if ok else "edge_scan check FAILED")
    return 0 if ok else 1


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    ks = sorted({r["k"] for r in recs.values()})
    kmax = max(ks)
    by_edge = {}
    for nm, r in recs.items():
        for e in r["edges"]:
            by_edge.setdefault(tuple(e), {})[r["k"]] = nm
    rows = []
    raw = []      # 2026-12-25 (the owner's decision (a) of 2026-12-24): the same numbers unrounded, in score_raw.json
    for e in sorted(by_edge):
        n0, nK = by_edge[e][0], by_edge[e][kmax]
        ds, es, zK, sK = [], [], [], []
        for q in e:
            za, sa = S._z(cnt[n0], recs[n0]["measured"], q)
            zb, sb = S._z(cnt[nK], recs[nK]["measured"], q)
            ds.append(za - zb)
            es.append((sa ** 2 + sb ** 2) ** 0.5)
            zK.append(zb)
            sK.append(sb)
        d, se = sum(ds) / 2, (es[0] ** 2 + es[1] ** 2) ** 0.5 / 2
        mK, seK = sum(zK) / 2, (sK[0] ** 2 + sK[1] ** 2) ** 0.5 / 2
        rows.append(dict(edge=f"{e[0]}-{e[1]}", d=round(d, 4), se=round(se, 4),
                         word="FALLS WITH CZ" if d > 2 * se else "NO FALL SEEN",
                         mean_z_at_kmax=round(mK, 4), negative_at_kmax=bool(mK < -2 * seK)))
        raw.append(dict(edge=f"{e[0]}-{e[1]}", a=int(e[0]), b=int(e[1]), d_raw=d, se_raw=se,
                        mean_z_at_kmax_raw=mK, se_mean_z_at_kmax_raw=seK))
    rows.sort(key=lambda r: -r["d"])
    out = dict(k=ks, edges=len(rows), falls=sum(r["word"] == "FALLS WITH CZ" for r in rows),
               negative_at_kmax=[r["edge"] for r in rows if r["negative_at_kmax"]], rows=rows)
    json.dump(out, open(os.path.join(a.out, "score.json"), "w"), indent=1)
    lines = [f"edge_scan score: {len(rows)} edges, k = 0 against k = {kmax}; FALLS WITH CZ on {out['falls']}; "
             f"beside, NEGATIVE AT K on {len(out['negative_at_kmax'])}: {out['negative_at_kmax']}",
             "edge, d (SE), word, mean <Z> at K (ranked by d)"]
    lines += [f"  {r['edge']}: {r['d']:+.4f} ({r['se']:.4f}) {r['word']}, {r['mean_z_at_kmax']:+.4f}"
              + (" NEGATIVE AT K" if r["negative_at_kmax"] else "") for r in rows]
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    raw.sort(key=lambda r: (-r["d_raw"], r["a"], r["b"]))
    json.dump(dict(k=ks, kmax=kmax, edges=len(raw),
                   note="score.json's d, se and mean <Z> at K before rounding; rows by d_raw descending, ties by (a, b)",
                   rows=raw), open(os.path.join(a.out, "score_raw.json"), "w"), indent=1)
    print("\n".join(lines[:12]))
    return 0


def cmd_fake(a):
    """Made-up counts for a dry run of score (never a result): every edge keeps a share f^k of each end's <Z>, f from a
    fixed spread, one edge (the first) losing far more and going negative, as 102-103 did."""
    runs = os.path.join(a.out, "runs")
    man = json.load(open(os.path.join(a.out, "job", "manifest.json")))
    rng = random.Random(a.seed)
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    edges = sorted({tuple(e) for r in recs.values() for e in r["edges"]})
    f_of = {e: 1 - rng.uniform(0.0, 0.006) for e in edges}
    bad = edges[0]
    rows = []
    for i, p in enumerate(man["pubs"]):
        nm = man["cells"][p["cell"]]["name"]
        r = recs[nm]
        shots = r["shots"]
        n = len(r["measured"])
        counts = {}
        for _ in range(shots):
            bits = ["0"] * n
            for j, q in enumerate(r["measured"]):
                e = next(tuple(x) for x in r["edges"] if q in x)
                z0 = 0.9
                z = z0 * (f_of[e] ** r["k"]) if e != bad else z0 * (1 - 0.08 * r["k"])
                if rng.random() < (1 - z) / 2:
                    bits[j] = "1"
            key = "".join(reversed(bits))
            counts[key] = counts.get(key, 0) + 1
        rows.append(dict(pub=i, counts=counts))
    json.dump(dict(fetched="FAKE (made-up counts for a dry run of score; never a result)", job_id="FAKE",
                   status="FAKE", rows=rows), open(os.path.join(a.out, "job", "raw_counts.json"), "w"))
    print(f"edge_scan fake: made-up counts written; the edge made to go negative is {bad[0]}-{bad[1]}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("facts")
    f.add_argument("dev")
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--k", default="0,16")
    b.add_argument("--spacing", type=int, default=1, choices=(0, 1))
    b.add_argument("--shots", type=int, default=1000)
    b.add_argument("--max-seconds", type=float, default=60)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    s = sub.add_parser("score")
    s.add_argument("out")
    k = sub.add_parser("fake")
    k.add_argument("out")
    k.add_argument("--seed", type=int, default=20261207)
    a = ap.parse_args()
    return {"facts": cmd_facts, "build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
