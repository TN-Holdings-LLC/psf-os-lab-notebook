"""DRAFT (not declared), 2026-12-14: a scan's avoid list with the readout rule (e) added.

usage: python tools/avoid_edges_e.py score LIST.json SCAN_EDGES_DIR READOUT_DIR [READOUT_DIR ...] OUT.json [--below 0.90]
("score" because it reads a job's counts, like tools/avoid_edges.py score; a rule-6 dry run skips it.)

LIST.json is a scan's avoid list as tools/avoid_edges.py made it (reasons a, b, c; for example
results/edge-repeat-F-2026-12-12/edges/avoid_edges.json); SCAN_EDGES_DIR is that scan's edges/ folder (its score.json
gives every scored edge). READOUT_DIR is a job folder holding a readout pair (records with role readout0 and readout1:
the small readout job of gpu/readout_pre.py, or a night's own readout pairs).

Rule (e) (the owner's decision of 2026-12-13: threshold 0.90): per qubit, P(0 | |0>) and P(1 | |1>), each the mean
over that qubit's readings in the readout pair(s) (tools/avoid_edges_v2.readout_shares, the home VS's draft of
2026-12-12, used unchanged, so the definition is that tool's); a scored edge is avoided for reason e when it touches
a qubit whose smaller share is below the threshold. Only qubits measured in the readout pair are judged.
The list's edges and reasons a, b, c are kept as they are; reason e is added to listed edges and new edges are added
with reason e alone. (c) and (e) were written after data were seen: for placing circuits only, never a word of a
declaration. No calibration number is read. The paths written into OUT.json are the arguments as given relative to
the notebook when they are inside it, else OUT/ and the folder's name only (no machine's path is recorded).
Author: The Architect (workplace, 2026-12-14; home's instruction of 2026-12-14, item 1).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import avoid_edges_v2 as V  # noqa: E402  (read only: readout_shares, edge_key)


def _where(p):
    ap = os.path.abspath(p)
    return os.path.relpath(ap, ROOT) if ap.startswith(ROOT + os.sep) else "OUT/" + os.path.basename(ap.rstrip(os.sep))


def make(list_path, scan_dir, readout_dirs, below):
    doc = json.load(open(list_path))
    sc = json.load(open(os.path.join(scan_dir, "score.json")))
    scored = [V.edge_key(r["edge"]) for r in sc["rows"]]
    ro = V.readout_shares(readout_dirs)
    low_e = sorted(q for q, v in ro.items()
                   if min(x for x in (v["p0_given_0"], v["p1_given_1"]) if x is not None) < below)
    items = {V.edge_key(i["edge"]): dict(i) for i in doc["edges"]}
    for e in scored:
        if set(e) & set(low_e):
            it = items.setdefault(e, dict(edge=f"{e[0]}-{e[1]}", qubits=list(e), reasons=[], low_qubits=[]))
            it["reasons"] = sorted(set(it["reasons"]) | {"e"})
            it["low_qubits_e"] = sorted(set(e) & set(low_e))
    edges = [items[k] for k in sorted(items)]
    out = dict(doc)
    out["source_list"] = _where(list_path)
    out["source_scan"] = _where(scan_dir)
    out["readout"] = [_where(d) for d in readout_dirs]
    out["rule"] = dict(doc.get("rule", {}), e=f"touches a qubit whose smaller readout share (P(0 | |0>), P(1 | |1>)) "
                                               f"is below {below}")
    out["note_e"] = ("(e) is a rule added after data were seen (owner, 2026-12-13): for placing circuits only, never a "
                     "word of a declaration")
    out["low_qubits_e"] = low_e
    out["readout_low"] = {str(q): ro[q] for q in low_e}
    out["readout_judged_qubits"] = len(ro)
    c = dict(doc.get("counts", {}))
    c.update(e=sum("e" in i["reasons"] for i in edges), edges=len(edges),
             e_only=sum(i["reasons"] == ["e"] for i in edges))
    out["counts"] = c
    out["edges"] = edges
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["score"])
    ap.add_argument("list")
    ap.add_argument("scan_dir")
    ap.add_argument("rest", nargs="+", help="READOUT_DIR [READOUT_DIR ...] OUT.json")
    ap.add_argument("--below", type=float, default=0.90)
    a = ap.parse_args()
    if len(a.rest) < 2:
        raise SystemExit("usage: score LIST.json SCAN_EDGES_DIR READOUT_DIR [READOUT_DIR ...] OUT.json")
    readout_dirs, out_path = a.rest[:-1], a.rest[-1]
    doc = make(a.list, a.scan_dir, readout_dirs, a.below)
    with open(out_path, "w", newline="\n") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    c = doc["counts"]
    print(f"avoid_edges_e: {c['edges']} edges avoided ((a) {c.get('a')}, (b) {c.get('b')}, (c) {c.get('c')}, "
          f"(e) {c['e']}, of them {c['e_only']} by (e) alone); readout below {a.below}: qubits {doc['low_qubits_e']} "
          f"(of {doc['readout_judged_qubits']} judged)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
