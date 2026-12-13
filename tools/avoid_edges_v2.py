#!/usr/bin/env python3
"""Draft (not declared, not in the notebook): the edges to avoid, tools/avoid_edges.py's rules (a), (b), (c) unchanged,
and two more rules, (d) and (e), each shown over several thresholds so that the owner can choose one.

usage: python avoid_edges_v2.py EDGES_DIR OUT.json [--drop-top 0.25] [--z0-below 0.5]
           [--current CURRENT_AVOID.json] [--readout SIZE_DIR ...]
           [--end-drop 0.3,0.5,0.8,1.0] [--readout-below 0.95,0.90,0.85,0.80]

(a) NEGATIVE AT K in the scan's score.json.
(b) the top --drop-top share of the scored edges by score.json's d (as written), ties by the edge's qubit numbers;
    round(share x edges) of them.
(c) the edge touches a qubit whose mean <Z> over its k = 0 readings is below --z0-below.
(d) one end alone: the edge's ends are read one by one, each end's drop of <Z> from k = 0 to k = 16; the edge is
    avoided when the larger of the two drops exceeds the threshold and 2 SE of that end (binomial SEs of the two
    circuits in quadrature). The scan's own word reads the mean of the two ends, which hides an end that falls when
    the other rises (82-83 on ibm_fez, 2026-12-07).
(e) readout: from a job's readout pair (every qubit prepared |0> and every qubit prepared |1>, measured at once), a
    qubit's share read as prepared is P(0 | |0>) and P(1 | |1>), each the mean over that qubit's readings; the edge
    is avoided when it touches a qubit whose smaller share is below the threshold. Only qubits that sat on a chain of
    that job are known; the others are not judged.
(c), (d) and (e) are rules written after the data were seen. They are for placing circuits only, never a word of a
declaration. No calibration number is read: only the scan's and the readout pair's counts.
Author: The Architect <love.os.architect@proton.me> (home VS draft, 2026-12-12)
"""
import argparse
import json
import math
import os


def edge_key(e):
    a, b = sorted(int(x) for x in (e.split("-") if isinstance(e, str) else e))
    return a, b


def counts_by_name(job_dir):
    man = json.load(open(os.path.join(job_dir, "manifest.json")))
    raw = json.load(open(os.path.join(job_dir, "raw_counts.json")))
    cell = {c["cell"]: c["name"] for c in man["cells"]}
    return {cell[man["pubs"][int(r["pub"])]["cell"]]: r["counts"] for r in raw["rows"]}


def z_of(counts, measured, q):
    """<Z> = P0 - P1 of physical qubit q and its binomial SE; classical bit j holds measured[j], rightmost = bit 0."""
    j = measured.index(q)
    n = sum(counts.values())
    n1 = sum(v for key, v in counts.items() if key.replace(" ", "")[-1 - j] == "1")
    z = (n - 2 * n1) / n
    return z, math.sqrt((1 - z * z) / n)


def scan(edges_dir):
    """Per edge, each end's <Z> and SE at every k (from runs/ and job/)."""
    cnt = counts_by_name(os.path.join(edges_dir, "job"))
    out, z0 = {}, {}
    runs = os.path.join(edges_dir, "runs")
    for f in sorted(os.listdir(runs)):
        if not f.endswith(".json"):
            continue
        r = json.load(open(os.path.join(runs, f)))
        meas = r["measured"] if isinstance(r["measured"], list) else json.loads(r["measured"])
        edges = r["edges"] if isinstance(r["edges"], list) else json.loads(r["edges"])
        for e in edges:
            a, b = int(e[0]), int(e[1])
            out.setdefault(edge_key((a, b)), {})[int(r["k"])] = {a: z_of(cnt[f[:-5]], meas, a),
                                                                  b: z_of(cnt[f[:-5]], meas, b)}
            if int(r["k"]) == 0:
                for q in (a, b):
                    z0.setdefault(q, []).append(z_of(cnt[f[:-5]], meas, q)[0])
    return out, z0


def readout_shares(size_dirs):
    """Per qubit: mean P(0 | |0>) over its readout0 readings and mean P(1 | |1>) over its readout1 readings."""
    p0, p1 = {}, {}
    for d in size_dirs:
        cnt = counts_by_name(os.path.join(d, "job"))
        runs = os.path.join(d, "runs")
        for f in sorted(os.listdir(runs)):
            if not f.endswith(".json"):
                continue
            r = json.load(open(os.path.join(runs, f)))
            role = r.get("role")
            if role not in ("readout0", "readout1"):
                continue
            meas = r["measured"]
            for q in meas:
                z = z_of(cnt[f[:-5]], meas, q)[0]
                share0 = (1 + z) / 2
                (p0 if role == "readout0" else p1).setdefault(q, []).append(share0 if role == "readout0" else 1 - share0)
    qs = sorted(set(p0) | set(p1))
    return {q: dict(p0_given_0=sum(p0[q]) / len(p0[q]) if q in p0 else None,
                    p1_given_1=sum(p1[q]) / len(p1[q]) if q in p1 else None,
                    readings=[len(p0.get(q, [])), len(p1.get(q, []))]) for q in qs}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edges_dir")
    ap.add_argument("out")
    ap.add_argument("--drop-top", type=float, default=0.25)
    ap.add_argument("--z0-below", type=float, default=0.5)
    ap.add_argument("--current", help="the current avoid_edges.json, to check (a)(b)(c) and to show what is added")
    ap.add_argument("--readout", nargs="*", default=[], help="job folders holding a readout pair (rule e)")
    ap.add_argument("--end-drop", default="0.3,0.5,0.8,1.0")
    ap.add_argument("--readout-below", default="0.95,0.90,0.85,0.80")
    a = ap.parse_args()

    sc = json.load(open(os.path.join(a.edges_dir, "score.json")))
    rows = sorted(sc["rows"], key=lambda r: (-r["d"], edge_key(r["edge"])))
    scored = [edge_key(r["edge"]) for r in rows]
    reasons = {}
    for e in sc.get("negative_at_kmax", []):
        reasons.setdefault(edge_key(e), set()).add("a")
    k = int(round(len(rows) * a.drop_top))
    for r in rows[:k]:
        reasons.setdefault(edge_key(r["edge"]), set()).add("b")
    per_edge, z0 = scan(a.edges_dir)
    low = sorted(q for q, v in z0.items() if sum(v) / len(v) < a.z0_below)
    for e in scored:
        if set(e) & set(low):
            reasons.setdefault(e, set()).add("c")
    abc = {f"{x}-{y}": sorted(rs) for (x, y), rs in sorted(reasons.items())}

    check = None
    if a.current:
        cur = json.load(open(a.current))
        cur_map = {i["edge"]: sorted(i["reasons"]) for i in cur["edges"]}
        check = dict(same_edges_and_reasons=cur_map == abc, only_v2=sorted(set(abc) - set(cur_map)),
                     only_current=sorted(set(cur_map) - set(abc)), same_low_qubits=cur.get("low_qubits") == low)
    base = set(abc)

    # (d): each end on its own
    ends = {}
    kmax = max(max(v) for v in per_edge.values())
    for e in scored:
        v = per_edge[e]
        rec = {}
        for q in e:
            z0_, s0 = v[0][q]
            zk, sk = v[kmax][q]
            rec[str(q)] = dict(z_k0=z0_, z_kmax=zk, drop=z0_ - zk, se=math.sqrt(s0 ** 2 + sk ** 2))
        worst = max(rec.values(), key=lambda x: x["drop"])
        mean_drop = sum(x["drop"] for x in rec.values()) / 2
        ends[f"{e[0]}-{e[1]}"] = dict(ends=rec, larger_end_drop=worst["drop"], larger_end_se=worst["se"],
                                      mean_drop=mean_drop)
    sweep_d = {}
    for t in [float(x) for x in a.end_drop.split(",")]:
        hit = sorted((e for e, r in ends.items() if r["larger_end_drop"] > t and r["larger_end_drop"] > 2 * r["larger_end_se"]),
                     key=edge_key)
        added = [e for e in hit if e not in base]
        sweep_d[str(t)] = dict(edges=len(hit), added=added, added_count=len(added),
                               added_qubits=sorted({q for e in added for q in edge_key(e)}))

    # (e): readout
    ro = readout_shares(a.readout) if a.readout else {}
    sweep_e = {}
    for t in [float(x) for x in a.readout_below.split(",")]:
        badq = sorted(q for q, v in ro.items() if min(x for x in (v["p0_given_0"], v["p1_given_1"]) if x is not None) < t)
        hit = sorted((f"{x}-{y}" for x, y in scored if {x, y} & set(badq)), key=edge_key)
        added = [e for e in hit if e not in base]
        sweep_e[str(t)] = dict(bad_qubits=badq, edges=len(hit), added=added, added_count=len(added))

    doc = dict(note="draft; (c), (d), (e) were written after the data were seen; for placing circuits only, never a word "
                    "of a declaration; no calibration number read",
               edges_dir=a.edges_dir, readout_dirs=a.readout, scored=len(rows),
               abc=dict(edges=abc, counts=dict(a=sum("a" in r for r in abc.values()), b=sum("b" in r for r in abc.values()),
                                               c=sum("c" in r for r in abc.values()), edges=len(abc)),
                        low_qubits=low, check_against_current=check),
               d_sweep=sweep_d, e_sweep=sweep_e, ends=ends,
               readout={str(q): v for q, v in ro.items()})
    with open(a.out, "w", newline="\n", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    print(f"(a)(b)(c): {len(abc)} edges; same as current: {None if check is None else check['same_edges_and_reasons']}")
    for t, v in sweep_d.items():
        print(f"(d) end drop > {t}: {v['edges']} edges, {v['added_count']} not in (a)(b)(c): {v['added']}")
    for t, v in sweep_e.items():
        print(f"(e) readout below {t}: qubits {v['bad_qubits']}; {v['edges']} edges, {v['added_count']} added: {v['added']}")


if __name__ == "__main__":
    main()
