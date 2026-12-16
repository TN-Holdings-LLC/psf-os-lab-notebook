"""R1 to R5 on the avoid-pays night of 2026-12-14 (records read only).

    python proto/readout/compare_avoid_pays.py [--out FILE]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "gpu"))
import readout as R                                         # noqa: E402

NIGHT = os.path.join(ROOT, "results", "avoid-pays-2026-12-14")
PRE = os.path.join(NIGHT, "pre")
LIST = os.path.join(ROOT, "results", "edge-repeat-F-2026-12-12", "edges", "avoid_edges.json")
SCAN = os.path.join(ROOT, "results", "edge-repeat-F-2026-12-12", "edges")
DEV = os.path.join(NIGHT, "fetch_in_main", "ibm_fez", "dev")
LOW = [25, 81, 83, 102, 113, 148]


def walk_paths(o, out):
    if isinstance(o, dict):
        for v in o.values():
            walk_paths(v, out)
    elif isinstance(o, list):
        for v in o:
            walk_paths(v, out)
    elif isinstance(o, str) and (o.startswith("/") or ":\\" in o or o.startswith("../")):
        out.append(o)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    import avoid_pays as AP
    import split1014 as S
    lines, ok = [], True

    ro = R.shares([PRE])
    low = R.low_qubits(ro, 0.90)
    rec = json.load(open(os.path.join(PRE, "readout.json")))
    rq = rec["qubits"]
    worst = 0.0
    for q, v in ro.items():
        r = rq[str(q)]
        for k in ("p0_given_0", "p1_given_1"):
            worst = max(worst, abs(v[k] - r[k]))
    r1 = low == LOW and worst <= 1e-12 and len(ro) == len(rq)
    ok &= r1
    lines.append(f"R1 low qubits {low} (recorded {rec['low_qubits']}); {len(ro)} qubits judged; largest share "
                 f"difference against pre/readout.json {worst:.1e}: {'PASS' if r1 else 'FAIL'}")

    mine = R.make_list(LIST, SCAN, [PRE], 0.90)
    recl = json.load(open(os.path.join(NIGHT, "avoid_edges_e.json")))
    key = lambda e: (tuple(e["qubits"]), tuple(e["reasons"]), tuple(e.get("low_qubits_e", [])))  # noqa: E731
    same_edges = sorted(map(key, mine["edges"])) == sorted(map(key, recl["edges"]))
    full_same = mine["edges"] == recl["edges"]
    diff_fields = sorted(k for k in set(mine) | set(recl) if mine.get(k) != recl.get(k))
    r2 = same_edges and full_same and mine["readout_low"] == recl["readout_low"] and \
        set(diff_fields) <= set(R.PATH_FIELDS)
    ok &= r2
    lines.append(f"R2 {len(mine['edges'])} edges (recorded {len(recl['edges'])}); edges, reasons and low_qubits_e "
                 f"equal: {same_edges}; every edge entry equal: {full_same}; readout_low equal: "
                 f"{mine['readout_low'] == recl['readout_low']}; fields that differ: {diff_fields}: {'PASS' if r2 else 'FAIL'}")
    for k in diff_fields:
        lines.append(f"    {k}: recorded {'(a path outside the notebook)' if walk_paths(recl.get(k), []) else recl.get(k)}"
                     f" -> prototype {mine.get(k)}")

    dev = S.load_dev(DEV)
    man = json.load(open(os.path.join(NIGHT, "pays", "job", "manifest.json")))
    recG = [man["avoid_pays"]["chains"][f"G{i}"]["chain"] for i in range(3)]
    listed = {tuple(sorted(e["qubits"])) for e in mine["edges"] if {"a", "b", "c", "e"} & set(e["reasons"])}
    G = AP.g_chains(dev, 12, listed, 3)
    r3 = G == recG
    ok &= r3
    lines.append(f"R3 G chains with the prototype's list (a, b, c, e) equal the recorded G0, G1, G2: "
                 f"{'PASS' if r3 else 'FAIL'}")
    for g in G:
        lines.append(f"    {g}")

    listed_abc = {tuple(sorted(e["qubits"])) for e in mine["edges"] if {"a", "b", "c"} & set(e["reasons"])}
    G4 = AP.g_chains(R.exclude(dev, low), 12, listed_abc, 3)
    held = sorted(set(q for g in G4 for q in g) & set(low))
    r4 = not held
    lines.append(f"R4 with exclude (low qubits marked failed) and reasons a, b, c only: low qubits in the chains "
                 f"{held or 'none'}: {'PASS' if r4 else 'FAIL'}; the same as the recorded G chains: {G4 == recG}")
    for g in G4:
        lines.append(f"    {g}")
    ok &= r4

    paths = walk_paths({k: mine[k] for k in R.PATH_FIELDS if k in mine}, [])
    r5 = not paths
    ok &= r5
    lines.append(f"R5 absolute or outside paths in the prototype's list: {paths or 'none'}: {'PASS' if r5 else 'FAIL'} "
                 "(the tests are in test_readout.py)")
    lines.append(f"R1 to R5: {'PASS' if ok else 'FAIL'}")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
