"""The edges to avoid after the edge scan of 2026-12-07 (the owner's decision of 2026-12-07, 12:54 CET).

usage: python tools/avoid_edges.py [score] EDGES_DIR OUT.json [--drop-top 0.25] [--z0-below 0.5]
       ("score" may lead: a device procedure's dry run (tools/procedure_dry.py) then skips the line, which needs the
       night's counts; the same files either way.)
       (EDGES_DIR = results/edge-scan-2026-12-07/edges; OUT = results/edge-scan-2026-12-07/avoid_edges.json)

An edge is avoided for one or more reasons:
  (a) NEGATIVE AT K in the scan's score.json;
  (b) among the top share --drop-top of the scored edges by d (the scan's d as score.json writes it, 4 decimals,
      sorted from the largest, ties broken by the edge's qubit numbers; the number taken is round(share x edges), the
      rule of gpu/newq_common.bad_edges_from); since 2026-12-25 (the owner's decision (a) of 2026-12-24), when the scan
      folder holds score_raw.json (written by gpu/edge_scan.py score from that day on), by its unrounded d_raw
      instead, ties again by the qubit numbers; a folder without it ranks as before;
  (c) it touches a qubit whose own <Z> in the k = 0 circuits (sx, the wait, sx-dagger; ideal +1) is below
      --z0-below, as the mean over that qubit's k = 0 readings (one per scanned edge it is on; read here from runs/
      and job/raw_counts.json with split1014's reader). Every scanned edge touching such a qubit is avoided, whatever
      its own word.
(c) is a rule added after the data were seen. It is for placing circuits only, never a word of a declaration; the
output says so. No calibration number is read. The same input gives the same output (sorted, no time stamp).
Author: The Architect (workplace, 2026-12-08; home's instruction of 2026-12-08, item 1).
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gpu"))
import split1014 as S  # noqa: E402  (read only)


def edge_key(e):
    a, b = sorted(int(x) for x in (e.split("-") if isinstance(e, str) else e))
    return a, b


def main(edges_dir, out, drop_top, z0_below):
    sc = json.load(open(os.path.join(edges_dir, "score.json")))
    # ranked by score.json's d as written (4 decimals), ties broken by the edge's qubit numbers (workplace VS, return 32)
    rows = sorted(sc["rows"], key=lambda r: (-r["d"], edge_key(r["edge"])))
    raw_path = os.path.join(edges_dir, "score_raw.json")
    by = "d"
    if os.path.exists(raw_path):     # 2026-12-25: rank reason b by the unrounded d where the scan wrote it
        d_raw = {edge_key(r["edge"]): r["d_raw"] for r in json.load(open(raw_path))["rows"]}
        rows = sorted(sc["rows"], key=lambda r: (-d_raw[edge_key(r["edge"])], edge_key(r["edge"])))
        by = "d unrounded (score_raw.json)"
    scored = {edge_key(r["edge"]) for r in rows}
    reasons = {}
    for e in sc.get("negative_at_kmax", []):
        reasons.setdefault(edge_key(e), set()).add("a")
    k = int(round(len(rows) * drop_top))
    for r in rows[:k]:
        reasons.setdefault(edge_key(r["edge"]), set()).add("b")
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
    low = sorted(q for q, v in z0.items() if sum(v) / len(v) < z0_below)
    for e in scored:
        if set(e) & set(low):
            reasons.setdefault(e, set()).add("c")
    items = [dict(edge=f"{a}-{b}", qubits=[a, b], reasons=sorted(rs),
                  low_qubits=sorted(set((a, b)) & set(low))) for (a, b), rs in sorted(reasons.items())]
    doc = dict(
        source=os.path.relpath(os.path.abspath(edges_dir), ROOT),
        rule=dict(a="NEGATIVE AT K in score.json",
                  b=f"the top {drop_top} of the {len(rows)} scored edges by {by} ({k} edges)",
                  c=f"touches a qubit whose mean <Z> over its k = 0 readings is below {z0_below}"),
        note_c="(c) is a rule added after the data were seen: for placing circuits only, never a word of a declaration",
        low_qubits=low,
        low_qubits_z0={str(q): [round(x, 4) for x in z0[q]] for q in low},
        counts=dict(a=sum("a" in i["reasons"] for i in items), b=sum("b" in i["reasons"] for i in items),
                    c=sum("c" in i["reasons"] for i in items), edges=len(items), scored=len(rows)),
        edges=items)
    with open(out, "w", newline="\n") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    c = doc["counts"]
    print(f"avoid_edges: {c['edges']} of {c['scored']} scored edges avoided; (a) {c['a']}, (b) {c['b']}, (c) {c['c']} "
          f"(an edge may carry more than one reason); low qubits {low}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "score":
        del sys.argv[1]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edges_dir")
    ap.add_argument("out")
    ap.add_argument("--drop-top", type=float, default=0.25)
    ap.add_argument("--z0-below", type=float, default=0.5)
    a = ap.parse_args()
    sys.exit(main(a.edges_dir, a.out, a.drop_top, a.z0_below))
