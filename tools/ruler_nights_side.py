"""Ohm ruler nights side by side, per device (workplace VS, 2026-11-30; home instruction 1). Read only: it lays out
what each night's record already says and is no part of any verdict.

Per night (results/<night>, its scores folder being the one that holds scores3.json):
  cells.csv    one row per (night, cell): raw M and W ratios and words, uniformity word, direction words (rho_a;
               and rho_a' where the night has it), (de) against (d), the qubits left out at tau (from qubits.csv)
  rulers.csv   one row per (night, cell, ruler): d, its t width (t_se), se, words (t / 2 SE); the rulers of
               scores3.json and, where the night has them, (e), (de), (a') of scores4.json / scores5.json
  readout.csv  one row per (night, physical qubit): the readout's head and tail and their difference with its SE
               (nights with readout_beside: the fifth night on); the s00/s01 pair difference (the fourth night)
  summary.md   per (device, design) with two nights or more: per (cell, ruler) the mean of d over the nights and
               the largest difference between two nights over its shot error sqrt(se1^2 + se2^2)

A night's design is its job's circuit count (manifest pubs): 175 the fifth night's, 173 the fourth's, 169 the third's.
Nights of another design keep their rows; the summary only pairs nights of one design. A night without scores3.json
(2026-11-24: scores.json, another layout) is listed as not read. Values are written to 3 decimals.

  python tools/ruler_nights_side.py results/NIGHT [results/NIGHT ...] --out DIR
"""
import argparse
import csv
import glob
import itertools
import json
import math
import os
import re
import sys

CELL_COLS = ["night", "device", "design", "cell", "arm", "t", "K", "M_ratio", "M", "W_ratio", "W", "uniform",
             "direction_rho_a", "direction_rho_a_prime", "de_vs_d", "left_out_at_tau"]
RULER_COLS = ["night", "device", "design", "cell", "arm", "t", "ruler", "source", "d", "t_se", "se", "word_t",
              "word_2se"]
READ_COLS = ["night", "device", "design", "physical", "e_head", "e_tail", "tail_minus_head", "tail_minus_head_se",
             "tail_minus_head_over_se", "pair_difference"]


def _r3(x):
    return "" if x is None else f"{x:.3f}"


def scores_dir(night):
    found = sorted(os.path.dirname(p) for p in glob.glob(os.path.join(night, "*", "scores3.json")))
    return found[0] if found else None


def _cell_parts(key):
    m = re.match(r"(A\d+)_t(\d+)_", key)
    return (m.group(1), int(m.group(2))) if m else ("", None)


def read_night(night):
    """{'night', 'device', 'design', 'cells', 'rulers', 'readout'} or {'night', 'not_read': why}."""
    name = os.path.basename(os.path.normpath(night))
    sd = scores_dir(night)
    if sd is None:
        return dict(night=name, not_read="no scores3.json (another record layout)")
    s3 = json.load(open(os.path.join(sd, "scores3.json")))
    later = sorted(glob.glob(os.path.join(sd, "scores[45].json")))
    sl = json.load(open(later[-1])) if later else {}
    src_l = os.path.basename(later[-1]).split(".")[0] if later else ""
    man = os.path.join(sd, "job", "manifest.json")
    design = len(json.load(open(man))["pubs"]) if os.path.exists(man) else None
    device = s3.get("device") or sl.get("device", "")
    left = {}
    qcsv = os.path.join(night, "qubits.csv")
    if os.path.exists(qcsv):
        for r in csv.DictReader(open(qcsv, encoding="utf-8")):
            if str(r.get("left_out_at_tau", "")).strip().lower() == "true":
                left.setdefault((r["arm"], int(r["t"])), []).append(int(r["physical"]))
    cells, rulers = [], []
    for key, c in s3["cells"].items():
        arm, t = _cell_parts(key)
        cl = sl.get("cells", {}).get(key, {})
        d3 = s3.get("direction", {}).get(key) or {}
        dl = sl.get("direction", {}).get(key) or {}
        cells.append(dict(night=name, device=device, design=design, cell=key, arm=arm, t=t, K=c.get("K"),
                          M_ratio=c.get("M_ratio"), M=c.get("M", ""), W_ratio=c.get("W_ratio"), W=c.get("W", ""),
                          uniform=(s3.get("uniform", {}).get(key) or {}).get("word", ""),
                          direction_rho_a=d3.get("word", ""),
                          direction_rho_a_prime=(dl.get("judged_a_prime") or {}).get("word", ""),
                          de_vs_d=cl.get("de_vs_d", ""),
                          left_out_at_tau=" ".join(str(q) for q in sorted(left.get((arm, t), [])))))
        for src, block in (("scores3", c.get("rulers", {})), (src_l, {k: v for k, v in cl.items() if isinstance(v, dict)})):
            for rname, v in block.items():
                if not isinstance(v, dict) or "words" not in v:
                    continue
                rulers.append(dict(night=name, device=device, design=design, cell=key, arm=arm, t=t, ruler=rname,
                                   source=src, d=v.get("d"), t_se=v.get("t_se"), se=v.get("se"),
                                   word_t=v["words"].get("t", ""), word_2se=v["words"].get("2se", "")))
    readout = []
    for q, v in (sl.get("readout_beside") or {}).items():
        se = v.get("tail_minus_head_se")
        readout.append(dict(night=name, device=device, design=design, physical=int(q), e_head=v.get("e_head"),
                            e_tail=v.get("e_tail"), tail_minus_head=v.get("tail_minus_head"), tail_minus_head_se=se,
                            tail_minus_head_over_se=(v["tail_minus_head"] / se) if se else None, pair_difference=None))
    for q, v in (sl.get("readout_pairs") or {}).items():
        readout.append(dict(night=name, device=device, design=design, physical=int(q), e_head=None, e_tail=None,
                            tail_minus_head=None, tail_minus_head_se=None, tail_minus_head_over_se=None,
                            pair_difference=v.get("difference")))
    return dict(night=name, device=device, design=design, cells=cells, rulers=rulers, readout=readout)


def summary(nights):
    """Per (device, design) with >= 2 nights: per (cell, ruler, source) the mean d and the largest |d_i - d_j| /
    sqrt(se_i^2 + se_j^2) over pairs of nights."""
    groups = {}
    for n in nights:
        if "not_read" not in n:
            groups.setdefault((n["device"], n["design"]), []).append(n)
    out = []
    for (dev, des), ns in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1] or 0)):
        by = {}
        for n in ns:
            for r in n["rulers"]:
                if r["d"] is not None:
                    by.setdefault((r["cell"], r["ruler"], r["source"]), {})[n["night"]] = r
        rows = []
        for (cell, ruler, src), per in sorted(by.items()):
            ds = [r["d"] for r in per.values()]
            z = None
            for a, b in itertools.combinations(per.values(), 2):
                if a["se"] is not None and b["se"] is not None and (a["se"] or b["se"]):
                    v = abs(a["d"] - b["d"]) / math.sqrt(a["se"] ** 2 + b["se"] ** 2)
                    z = v if z is None else max(z, v)
            rows.append(dict(cell=cell, ruler=ruler, source=src, nights=len(per), mean_d=sum(ds) / len(ds), z=z))
        out.append(dict(device=dev, design=des, nights=sorted(n["night"] for n in ns), rows=rows))
    return out


def summary_md(groups, not_read):
    lines = ["# Ohm ruler nights side by side (read only; no verdict)", ""]
    for g in groups:
        lines += [f"## {g['device']}, design {g['design']} circuits: {', '.join(g['nights'])}", ""]
        if len(g["nights"]) < 2:
            lines += ["One night of this design: no difference between nights yet.", ""]
        lines += ["| cell | ruler | source | nights | mean d | largest night difference / shot error |",
                  "|---|---|---|---|---|---|"]
        for r in g["rows"]:
            z = "" if r["z"] is None else f"{r['z']:.2f}"
            lines.append(f"| {r['cell']} | {r['ruler']} | {r['source']} | {r['nights']} | {_r3(r['mean_d'])} | {z} |")
        lines.append("")
    if not_read:
        lines += ["## Not read", ""] + [f"- {n['night']}: {n['not_read']}" for n in not_read] + [""]
    return "\n".join(lines) + "\n"


def write_csv(path, cols, rows, floats):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: (_r3(r.get(k)) if k in floats else ("" if r.get(k) is None else r.get(k))) for k in cols})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nights", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    nights = [read_night(n) for n in a.nights]
    ok = [n for n in nights if "not_read" not in n]
    write_csv(os.path.join(a.out, "cells.csv"), CELL_COLS, [r for n in ok for r in n["cells"]], {"M_ratio", "W_ratio"})
    write_csv(os.path.join(a.out, "rulers.csv"), RULER_COLS, [r for n in ok for r in n["rulers"]], {"d", "t_se", "se"})
    write_csv(os.path.join(a.out, "readout.csv"), READ_COLS, [r for n in ok for r in n["readout"]],
              {"e_head", "e_tail", "tail_minus_head", "tail_minus_head_se", "tail_minus_head_over_se", "pair_difference"})
    groups = summary(nights)
    open(os.path.join(a.out, "summary.md"), "w", encoding="utf-8").write(
        summary_md(groups, [n for n in nights if "not_read" in n]))
    print(f"ruler_nights_side: {len(ok)} nights read, {len(nights) - len(ok)} not read; "
          f"{sum(len(n['rulers']) for n in ok)} ruler rows; {len(groups)} (device, design) groups -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
