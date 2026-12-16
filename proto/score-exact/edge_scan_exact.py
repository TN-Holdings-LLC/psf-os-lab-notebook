"""score_exact.json beside an edge scan's score.json: the unrounded d and SE and the word (prototype; conditions X1 to
X5 in README.md, committed before this was run). gpu/edge_scan.py is read, not changed; score.json is never written.

    python proto/score-exact/edge_scan_exact.py write FOLDER      # FOLDER: a scored edge-scan folder (runs, job)
    python proto/score-exact/edge_scan_exact.py check FOLDER      # compares with the recorded score.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "gpu"))

RULE = "FALLS WITH CZ when d > 2 SE, else NO FALL SEEN (gpu/edge_scan.py score)"


def word_of(d, se):
    return "FALLS WITH CZ" if d > 2 * se else "NO FALL SEEN"


def edge_from_values(edge, za_zb_sa_sb, mk_sk):
    """One row from the two ends' (z at k = 0, z at K, their SEs), as gpu/edge_scan.py score computes it."""
    ds = [za - zb for za, zb, _, _ in za_zb_sa_sb]
    es = [(sa ** 2 + sb ** 2) ** 0.5 for _, _, sa, sb in za_zb_sa_sb]
    d, se = sum(ds) / 2, (es[0] ** 2 + es[1] ** 2) ** 0.5 / 2
    (zK, sK) = mk_sk
    mK, seK = sum(zK) / 2, (sK[0] ** 2 + sK[1] ** 2) ** 0.5 / 2
    return row(edge, d, se, mK, seK)


def row(edge, d, se, mK, seK):
    return dict(edge=edge, d=round(d, 4), se=round(se, 4), word=word_of(d, se), mean_z_at_kmax=round(mK, 4),
                negative_at_kmax=bool(mK < -2 * seK), d_exact=d, se_exact=se, two_se_exact=2 * se,
                mean_z_at_kmax_exact=mK, se_mean_z_at_kmax_exact=seK)


def rows_of(out):
    import split1014 as S
    cnt = S._counts_by_name(out)
    runs = os.path.join(out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    ks = sorted({r["k"] for r in recs.values()})
    kmax = max(ks)
    by_edge = {}
    for nm, r in recs.items():
        for e in r["edges"]:
            by_edge.setdefault(tuple(e), {})[r["k"]] = nm
    rows = []
    for e in sorted(by_edge):
        if 0 not in by_edge[e] or kmax not in by_edge[e]:
            raise ValueError(f"edge {e}: no circuit at k = 0 or k = {kmax}")
        n0, nK = by_edge[e][0], by_edge[e][kmax]
        for nm in (n0, nK):
            if nm not in cnt:
                raise ValueError(f"edge {e}: no counts for {nm}")
        vals, zK, sK = [], [], []
        for q in e:
            za, sa = S._z(cnt[n0], recs[n0]["measured"], q)
            zb, sb = S._z(cnt[nK], recs[nK]["measured"], q)
            vals.append((za, zb, sa, sb))
            zK.append(zb)
            sK.append(sb)
        rows.append(edge_from_values(f"{e[0]}-{e[1]}", vals, (zK, sK)))
    rows.sort(key=lambda r: -r["d"])                      # the recorded rule: ranked by the rounded d
    return ks, rows


def cmd_write(a):
    ks, rows = rows_of(a.folder)
    doc = dict(k=ks, edges=len(rows), word_rule=RULE, rounded="d, se and mean_z_at_kmax rounded to 4 places as in "
               "score.json; the *_exact fields unrounded", ranked_by="the rounded d, as score.json", rows=rows)
    path = os.path.join(a.folder, "score_exact.json")
    if os.path.exists(path):
        raise SystemExit(f"STOP: {path} exists")
    json.dump(doc, open(path, "w"), indent=1)
    print(f"score_exact: {len(rows)} edges written to {os.path.basename(path)}")
    return 0


def compare(folder, drop_top=0.25):
    rec = json.load(open(os.path.join(folder, "score.json")))
    _, rows = rows_of(folder)
    keys = ("edge", "d", "se", "word", "mean_z_at_kmax", "negative_at_kmax")
    x1 = [i for i, (r, s) in enumerate(zip(rows, rec["rows"])) if any(r[k] != s[k] for k in keys)]
    x1 = x1 or ([] if len(rows) == len(rec["rows"]) else ["row count"])
    x2 = [r["edge"] for r in rows if word_of(r["d_exact"], r["se_exact"]) != r["word"]]
    from_rounded = [r["edge"] for r in rows if word_of(r["d"], r["se"]) != r["word"]]
    exact_order = sorted(rows, key=lambda r: -r["d_exact"])
    pos_r = {r["edge"]: i for i, r in enumerate(rows)}
    pos_e = {r["edge"]: i for i, r in enumerate(exact_order)}
    moved = [r["edge"] for r in rows if pos_r[r["edge"]] != pos_e[r["edge"]]]
    unexplained = []
    for i in range(len(exact_order) - 1):            # every inversion between neighbours in the exact order
        a, b = exact_order[i], exact_order[i + 1]
        if pos_r[a["edge"]] > pos_r[b["edge"]] and a["d"] != b["d"]:
            unexplained.append((a["edge"], b["edge"]))
    k = int(round(len(rows) * drop_top))
    top_r = {r["edge"] for r in rows[:k]}
    top_e = {r["edge"] for r in exact_order[:k]}
    return dict(x1_mismatch=x1, x2_mismatch=x2, word_from_rounded_differs=from_rounded, moved=moved,
                unexplained=unexplained, top_k=k, top_changes=sorted(top_r ^ top_e),
                ties_at_cut=[r["edge"] for r in rows if r["d"] == rows[k - 1]["d"]] if k else [])


def cmd_check(a):
    c = compare(a.folder)
    print(json.dumps(c, indent=1))
    return 0 if not (c["x1_mismatch"] or c["x2_mismatch"] or c["unexplained"]) else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nm in ("write", "check"):
        p = sub.add_parser(nm)
        p.add_argument("folder")
    a = ap.parse_args(argv)
    return {"write": cmd_write, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
