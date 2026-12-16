"""The qubits low over several nights, and the Q list of edges touching them (prototype; the rule and conditions are
in README.md, committed before this was run). Placement only, never a word.

    python proto/avoid-qubit-first/qubit_first.py DEV_DIR OUT.json [--min-nights 2]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "gpu"))

SETS = [("2026-12-07", "results/edge-scan-2026-12-07/avoid_edges.json", "low_qubits", "c"),
        ("2026-12-12", "results/edge-repeat-F-2026-12-12/edges/avoid_edges.json", "low_qubits", "c"),
        ("2026-12-14", "results/avoid-pays-2026-12-14/avoid_edges_e.json", "low_qubits_e", "e")]


def nightly():
    return {night: (set(json.load(open(os.path.join(ROOT, path)))[field]), path, reason)
            for night, path, field, reason in SETS}


def low_over_nights(min_nights=2):
    sets = nightly()
    count = {}
    for night, (qs, _, _) in sets.items():
        for q in qs:
            count.setdefault(q, []).append(night)
    return {q: v for q, v in sorted(count.items()) if len(v) >= min_nights}, sets


def q_list(dev, low):
    work = dev.working_couplers()
    edges = sorted(tuple(sorted(e)) for e in work if set(e) & set(low))
    return [dict(edge=f"{a}-{b}", qubits=[a, b], reasons=["q"], low_qubits_q=sorted({a, b} & set(low)))
            for a, b in edges]


def make(dev, min_nights=2):
    low, sets = low_over_nights(min_nights)
    edges = q_list(dev, low)
    return dict(rule=dict(q=f"touches a qubit low in at least {min_nights} of the nightly sets"),
                note="made after data were seen: for placing circuits only, never a word of a declaration",
                nights={n: dict(source=p, reason=r, qubits=sorted(qs)) for n, (qs, p, r) in sets.items()},
                low_qubits_q={str(q): v for q, v in low.items()}, counts=dict(edges=len(edges), q=len(edges)),
                edges=edges)


def main(argv=None):
    import split1014 as S
    ap = argparse.ArgumentParser()
    ap.add_argument("dev")
    ap.add_argument("out")
    ap.add_argument("--min-nights", type=int, default=2)
    a = ap.parse_args(argv)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    doc = make(S.load_dev(a.dev), a.min_nights)
    json.dump(doc, open(a.out, "w"), indent=1)
    for n, v in doc["nights"].items():
        print(f"{n} ({v['reason']}): {v['qubits']}")
    print(f"low over several nights: " + ", ".join(f"{q} ({', '.join(v)})" for q, v in doc["low_qubits_q"].items()))
    print(f"Q list: {len(doc['edges'])} edges")
    return 0


if __name__ == "__main__":
    sys.exit(main())
