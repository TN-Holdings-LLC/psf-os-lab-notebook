"""Read a repeated edge scan against an earlier one (draft of 2026-12-08 b; gpu/edge_scan.py is used unchanged).

usage: python tools/edge_repeat.py score EARLIER_EDGES_DIR LATER_EDGES_DIR [--share 0.25] [--thresholds 0.4,0.5,0.6]
       [--z0-below 0.5] [--out OUT.json]

("score": it needs the later night's counts, so a dry run of the device procedure (tools/procedure_dry.py) skips
it as it skips the other score lines.) Both folders are edge_scan.py outputs (score.json, runs/, job/raw_counts.json). Only edges scored on both nights count.
  - ER-1: each edge NEGATIVE AT K on the earlier night, with its word on the later night (FALLS WITH CZ or not); and
    ER-1 as chosen by the owner (2026-12-08, case c): HOLDS when every such edge is in the later night's top share by d.
  - ER-2: T = the earlier night's top share of the common edges by d (round(share x common) edges, the rule of
    tools/avoid_edges.py; d as score.json writes it, 4 decimals, ties broken by the edge's qubit numbers); k = how many of T are in the later night's top share of the same common edges.
    p = k / |T|, SE = sqrt(p (1 - p) / |T|) (binomial over the |T| edges; it treats them as independent, which they are
    not quite: they share qubits). By chance alone p would be about the share (0.25). Printed for every threshold t of
    --thresholds: "STAYS" when p - t > 2 SE, "DOES NOT STAY" when t - p > 2 SE, "NOT DECIDED" otherwise (the owner
    picks one t before the data); beside, the same against chance. At the owner's threshold 0.5 two readings are
    printed, "plain" (p >= 0.5) and "with 2 SE" (p - 2 SE >= 0.5), for the declaration to name one.
  - Beside, no word: the qubits whose mean <Z> at k = 0 is below --z0-below on each night, and the ones on both.
No calibration number is read. Author: The Architect (workplace, 2026-12-08; home's instruction b, item B).
"""
import argparse
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gpu"))
import split1014 as S  # noqa: E402  (read only)


def low_qubits(d, below):
    cnt = S._counts_by_name(d)
    z0 = {}
    for f in sorted(os.listdir(os.path.join(d, "runs"))):
        if not f.endswith(".json"):
            continue
        r = json.load(open(os.path.join(d, "runs", f)))
        if r["k"] != 0:
            continue
        for e in r["edges"]:
            for q in e:
                z0.setdefault(q, []).append(S._z(cnt[f[:-5]], r["measured"], q)[0])
    return sorted(q for q, v in z0.items() if sum(v) / len(v) < below)


def word(p, se, t):
    if p - t > 2 * se:
        return "STAYS"
    if t - p > 2 * se:
        return "DOES NOT STAY"
    return "NOT DECIDED"


def main(a):
    e1 = json.load(open(os.path.join(a.earlier, "score.json")))
    e2 = json.load(open(os.path.join(a.later, "score.json")))
    r1 = {r["edge"]: r for r in e1["rows"]}
    r2 = {r["edge"]: r for r in e2["rows"]}
    common = sorted(set(r1) & set(r2))
    out, lines = dict(common_edges=len(common), earlier=e1["edges"], later=e2["edges"]), []
    er1 = {e: dict(later_word=r2[e]["word"] if e in r2 else "NOT SCORED", later_d=r2[e]["d"] if e in r2 else None)
           for e in e1.get("negative_at_kmax", [])}
    out["ER1"] = er1
    lines.append(f"edge_repeat: {len(common)} edges scored on both nights ({e1['edges']} earlier, {e2['edges']} later)")
    for e, v in er1.items():
        lines.append(f"  ER-1 {e}: later {v['later_word']}" + (f", d {v['later_d']:+.3f}" if v["later_d"] is not None
                                                                 else ""))
    k = int(round(len(common) * a.share))
    # ranked by score.json's d as written (4 decimals); ties broken by the edge's qubit numbers (workplace VS, return 32)
    tie = lambda e: tuple(int(x) for x in e.split("-"))  # noqa: E731
    top1 = set(sorted(common, key=lambda e: (-r1[e]["d"], tie(e)))[:k])
    top2 = set(sorted(common, key=lambda e: (-r2[e]["d"], tie(e)))[:k])
    # ER-1 as the owner chose it (2026-12-08, case c): every earlier NEGATIVE AT K edge in the later top share
    in_top = {e: (e in top2) for e in er1}
    out["ER1_c"] = dict(in_later_top=in_top, word="HOLDS" if er1 and all(in_top.values()) else "FAILS")
    lines.append("  ER-1 (c, all in the later top share): " + ", ".join(f"{e} {'in' if v else 'not in'}"
                                                                      for e, v in in_top.items())
                 + f": {out['ER1_c']['word']}")
    hit = len(top1 & top2)
    p = hit / k
    se = math.sqrt(p * (1 - p) / k)
    thr = [float(x) for x in a.thresholds.split(",")]
    out["ER2"] = dict(top=k, kept=hit, p=p, se=se, words={str(t): word(p, se, t) for t in thr},
                      against_chance=word(p, se, a.share), kept_edges=sorted(top1 & top2),
                      at_0_5=dict(plain="HOLDS" if p >= 0.5 else "FAILS",
                                  two_se="HOLDS" if p - 2 * se >= 0.5 else "FAILS"))
    lines.append(f"  ER-2: {hit} of the earlier top {k} are in the later top {k}: p {p:.3f} (SE {se:.3f}); "
                 + "; ".join(f"t {t}: {word(p, se, t)}" for t in thr) + f"; beside, against chance {a.share}: "
                 f"{word(p, se, a.share)}")
    lines.append(f"  ER-2 at the owner's threshold 0.5: plain (p >= 0.5) {out['ER2']['at_0_5']['plain']}; "
                 f"with 2 SE (p - 2 SE >= 0.5) {out['ER2']['at_0_5']['two_se']}")
    l1, l2 = low_qubits(a.earlier, a.z0_below), low_qubits(a.later, a.z0_below)
    out["beside_low_qubits"] = dict(earlier=l1, later=l2, both=sorted(set(l1) & set(l2)))
    lines.append(f"  beside: qubits below {a.z0_below} at k = 0: earlier {l1}, later {l2}, both {sorted(set(l1) & set(l2))}")
    if a.out:
        with open(a.out, "w", newline="\n") as fh:
            json.dump(out, fh, indent=1)
            fh.write("\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["score"])
    ap.add_argument("earlier")
    ap.add_argument("later")
    ap.add_argument("--share", type=float, default=0.25)
    ap.add_argument("--thresholds", default="0.4,0.5,0.6")
    ap.add_argument("--z0-below", type=float, default=0.5)
    ap.add_argument("--out", default=None)
    sys.exit(main(ap.parse_args()))
