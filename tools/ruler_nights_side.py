"""Ohm ruler nights side by side, per device (workplace VS, 2026-11-30; home instruction 1). Read only: it lays out
what each night's record already says and is no part of any verdict.

Per night (results/<night>, its scores folder being the one that holds scores3.json):
  cells.csv    one row per (night, cell): raw M and W ratios and words, uniformity word, direction words (rho_a;
               and rho_a' where the night has it), (de) against (d), the qubits left out at tau (from qubits.csv)
  rulers.csv   one row per (night, cell, ruler): d, its t width (t_se), se, words (t / 2 SE); the rulers of
               scores3.json and, where the night has them, (e), (de), (a') of scores4.json / scores5.json
  readout.csv  one row per (night, physical qubit): the readout's head and tail and their difference with its SE
               (nights with readout_beside: the fifth night on); the s00/s01 pair difference (the fourth night)
  summary.md   per pairing group (below): the nights' cell values side by side, and per (cell, ruler) the pooled d
               (d_pooled = sum d / n, d_pooled_se = sqrt(sum se^2) / n, d_pooled_over_se), the night difference over
               the shot error and analysis D's chi2 p (2026-12-01); at the group's end, with two nights or more,
               analysis D's two numbers: how many (cell, ruler) have p < 0.05 and the median night difference over
               the shot error, once over every row and once without the readout_differs rows (home decides which).
               Home's decisions of 2026-12-01: only the original rulers are counted (COUNTED_RULERS: (a) to (d),
               (d1), (e), (de), (a')); the tau and outside versions (b_out, b_tau, c_tau, d_tau, d1_tau) stay in the
               table (column counted = no), since on a night with no qubit left out they repeat the original's value.
               With three nights or more the night difference over the shot error is analysis D's SD of the nights'
               d (ddof 1) over the median of their se; with two nights it stays |d1 - d2| / sqrt(se1^2 + se2^2).
  pooled.csv   one row per (group, cell, ruler, source): nights, d_pooled, d_pooled_se, d_pooled_over_se,
               readout_differs (the column names of workplace Claude's sixth-night draft); from 2026-12-01 also
               night_diff_over_se (the ratio below) and chi2_p (analysis D's p) at full precision, so that nobody
               recomputes them from the 3-decimal d and se of rulers.csv (rounding can move a ratio across 1.96), and
               counted (yes / no: one of COUNTED_RULERS)

Pairing (home's rule of 2026-11-30b): nights on one device whose circuits other than the readout circuits (names
without "_readout") are the same set are paired: the fourth night (173 = 169 + 4 readout) and the fifth (175 = 169 + 6
readout). A night without readout circuits (the third night, 169) stays in a group of its own, as home decided.
Values made from the common circuits (raw M and W, rulers (a) to (d), (a'), direction, uniformity, qubits left out at
tau) are paired as they are. Values made from the readout circuits ((e), (de), (de) against (d), the readout columns)
are paired too, and marked readout_differs when the nights of the group sent different readout circuits.
A night without scores3.json (2026-11-24: scores.json, another layout) is listed as not read. Values are written to 3
decimals.

  python tools/ruler_nights_side.py results/NIGHT [results/NIGHT ...] --out DIR
"""
import argparse
import csv
import glob
import hashlib
import itertools
import json
import math
import os
import re
import sys

READOUT_RULERS = ("e", "de")                 # rulers made from the readout circuits
CELL_COLS = ["night", "device", "design", "group", "cell", "arm", "t", "K", "M_ratio", "M", "W_ratio", "W", "uniform",
             "direction_rho_a", "direction_rho_a_prime", "de_vs_d", "left_out_at_tau"]
RULER_COLS = ["night", "device", "design", "group", "cell", "arm", "t", "ruler", "source", "d", "t_se", "se", "word_t",
              "word_2se"]
POOLED_COLS = ["group", "cell", "ruler", "source", "nights", "d_pooled", "d_pooled_se", "d_pooled_over_se",
               "night_diff_over_se", "chi2_p", "counted", "readout_differs"]
READ_COLS = ["night", "device", "design", "group", "physical", "e_head", "e_tail", "tail_minus_head", "tail_minus_head_se",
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
    design, common, readout_circuits = None, (), ()
    if os.path.exists(man):
        m = json.load(open(man))
        cname = {c["cell"]: c["name"] for c in m.get("cells", [])}
        names = [cname.get(p["cell"], str(p["cell"])) for p in m["pubs"]]
        design = len(names)
        common = tuple(sorted(n for n in names if "_readout" not in n))
        readout_circuits = tuple(sorted(n for n in names if "_readout" in n))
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
    return dict(night=name, device=device, design=design, common=common, readout_circuits=readout_circuits,
                cells=cells, rulers=rulers, readout=readout)


def group_key(n):
    """Nights with readout circuits pair when their other circuits are the same set; a night without readout
    circuits stays apart."""
    gates = hashlib.sha256("\n".join(n["common"]).encode()).hexdigest()[:8]
    return (n["device"], gates, bool(n["readout_circuits"]))


def label_groups(nights):
    """Writes n['group'] (a short label) on every read night and returns {key: [nights]} in a fixed order."""
    groups = {}
    for n in nights:
        if "not_read" not in n:
            groups.setdefault(group_key(n), []).append(n)
    for (dev, gates, ro), ns in groups.items():
        label = f"{dev}:{len(ns[0]['common'])}{'+readout' if ro else ''}:{gates}"
        for n in ns:
            n["group"] = label
            for r in n["cells"] + n["rulers"] + n["readout"]:
                r["group"] = label
    return dict(sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][2], kv[0][1])))


LEVEL = 0.05
COUNTED_RULERS = ("a", "b", "c", "d", "d1", "e", "de", "a_prime")   # home, 2026-12-01: the original rulers only
# home, 2026-12-01: a beside note under the counting, from notes/dry7_2026-12-01/ (not a threshold, not a test)
NOISE_ONLY_NOTE = ("Guide for shot noise alone (beside; not a threshold and not a test; notes/dry7_2026-12-01/): two "
                   "noise-free runs of the seventh night's job, read as two nights, set on average about 0.6 of the 9 "
                   "cells beyond the shot error, none in about half the pairs; the rows come in blocks of 6 to 8, since "
                   "every counted ruler of a cell shares the raw W's shot noise.")


def chi2_sf(x, k):
    """Upper tail of the chi-square distribution (regularised incomplete gamma), as in analysis D
    (notes/synthesis_2026-11-28/spread_d.py)."""
    a, x2 = k / 2.0, x / 2.0
    if x2 <= 0:
        return 1.0
    if x2 < a + 1:
        s = term = 1.0 / a
        n = 0
        while abs(term) > 1e-16 * abs(s):
            n += 1
            term *= x2 / (a + n)
            s += term
        return 1.0 - s * math.exp(-x2 + a * math.log(x2) - math.lgamma(a))
    b, c, d = x2 + 1 - a, 1e300, 1 / (x2 + 1 - a)
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1 / d if d != 0 else 1e300
        c = b + an / c
        h *= d * c
    return math.exp(-x2 + a * math.log(x2) - math.lgamma(a)) * h


def spread(rows):
    """For one (cell, ruler) over the group's nights: the pooled d (d_pooled = sum d / n, d_pooled_se =
    sqrt(sum se^2) / n, d_pooled_over_se) and analysis D's counting: chi2 = sum (d - weighted mean)^2 / se^2 with
    n - 1 degrees of freedom and its p (two nights: chi2 = (|d1 - d2| / sqrt(se1^2 + se2^2))^2), and ratio, the night
    difference over the shot error (two nights: |d1 - d2| / sqrt(se1^2 + se2^2); three or more: analysis D's SD of
    the d (ddof 1) over the median se, as spread_d.py, home's decision of 2026-12-01)."""
    rows = [r for r in rows if r["d"] is not None]
    n = len(rows)
    out = dict(d_pooled=None, d_pooled_se=None, d_pooled_over_se=None, chi2=None, df=None, p=None, ratio=None)
    if not n:
        return out
    out["d_pooled"] = sum(r["d"] for r in rows) / n
    ses = [r["se"] for r in rows]
    if any(s is None for s in ses):
        return out
    out["d_pooled_se"] = math.sqrt(sum(s ** 2 for s in ses)) / n
    out["d_pooled_over_se"] = out["d_pooled"] / out["d_pooled_se"] if out["d_pooled_se"] else None
    if n < 2 or any(s <= 0 for s in ses):
        return out
    w = [1 / s ** 2 for s in ses]
    mean = sum(wi * r["d"] for wi, r in zip(w, rows)) / sum(w)
    chi2 = sum((r["d"] - mean) ** 2 / s ** 2 for r, s in zip(rows, ses))
    if n == 2:
        ratio = abs(rows[0]["d"] - rows[1]["d"]) / math.sqrt(ses[0] ** 2 + ses[1] ** 2)
    else:
        mu = sum(r["d"] for r in rows) / n
        sd = math.sqrt(sum((r["d"] - mu) ** 2 for r in rows) / (n - 1))
        ss = sorted(ses)
        med = ss[n // 2] if n % 2 else (ss[n // 2 - 1] + ss[n // 2]) / 2
        ratio = sd / med
    out.update(chi2=chi2, df=n - 1, p=chi2_sf(chi2, n - 1), ratio=ratio)
    return out


def counts_line(rows):
    """Analysis D's two numbers over a group's rows: how many (cell, ruler) have p < 0.05, and the median ratio.
    Only the original rulers (COUNTED_RULERS) are counted."""
    have = [r for r in rows if r["p"] is not None and r["ruler"] in COUNTED_RULERS]
    if not have:
        return None
    ratios = sorted(r["ratio"] for r in have)
    m = len(ratios)
    med = ratios[m // 2] if m % 2 else (ratios[m // 2 - 1] + ratios[m // 2]) / 2
    return dict(rows=m, beyond=sum(r["p"] < LEVEL for r in have), median_ratio=med)


def summary(nights):
    """Per pairing group: per (cell, ruler, source) the mean d, the largest |d_i - d_j| / sqrt(se_i^2 + se_j^2) over
    pairs of nights, and readout_differs on the rulers made from the readout circuits when the group's nights sent
    different readout circuits."""
    out = []
    for key, ns in label_groups(nights).items():
        dev = key[0]
        differs = len({n["readout_circuits"] for n in ns}) > 1
        by = {}
        for n in ns:
            for r in n["rulers"]:
                if r["d"] is not None:
                    src = "scores3" if r["source"] == "scores3" else "scores4/5"     # the fourth night's scores4 = the fifth's scores5
                    by.setdefault((r["cell"], r["ruler"], src), {})[n["night"]] = r
        rows = []
        for (cell, ruler, src), per in sorted(by.items()):
            ds = [r["d"] for r in per.values()]
            z = None
            for a, b in itertools.combinations(per.values(), 2):
                if a["se"] is not None and b["se"] is not None and (a["se"] or b["se"]):
                    v = abs(a["d"] - b["d"]) / math.sqrt(a["se"] ** 2 + b["se"] ** 2)
                    z = v if z is None else max(z, v)
            row = dict(cell=cell, ruler=ruler, source=src, nights=len(per), mean_d=sum(ds) / len(ds), z=z,
                       readout_differs=differs and ruler in READOUT_RULERS)
            row.update(spread(per.values()))
            rows.append(row)
        cells = {}
        for n in ns:
            for c in n["cells"]:
                cells.setdefault(c["cell"], []).append(c)
        out.append(dict(device=dev, group=ns[0]["group"], designs=sorted({n["design"] for n in ns}),
                        readout_circuits={n["night"]: len(n["readout_circuits"]) for n in ns},
                        readout_differs=differs, nights=sorted(n["night"] for n in ns), rows=rows, cells=cells))
    return out


def summary_md(groups, not_read):
    lines = ["# Ohm ruler nights side by side (read only; no verdict)", ""]
    for g in groups:
        ro = ", ".join(f"{k} {v}" for k, v in sorted(g["readout_circuits"].items()))
        lines += [f"## {g['group']}: {', '.join(g['nights'])}", "",
                  f"Circuits per night: {', '.join(str(d) for d in g['designs'])}; readout circuits: {ro}"
                  + ("; **readout_differs** on the values made from the readout circuits." if g["readout_differs"] else "."),
                  ""]
        if len(g["nights"]) < 2:
            lines += ["One night in this group: no difference between nights yet.", ""]
        lines += ["| cell | night | M ratio | W ratio | uniform | direction (rho_a) | direction (rho_a') | (de) vs (d) | "
                  "left out at tau |", "|---|---|---|---|---|---|---|---|---|"]
        for cell, cs in sorted(g["cells"].items()):
            for c in sorted(cs, key=lambda c: c["night"]):
                dvd = c["de_vs_d"] + (" (readout_differs)" if g["readout_differs"] and c["de_vs_d"] else "")
                lines.append(f"| {cell} | {c['night']} | {_r3(c['M_ratio'])} | {_r3(c['W_ratio'])} | {c['uniform']} | "
                             f"{c['direction_rho_a']} | {c['direction_rho_a_prime']} | {dvd} | {c['left_out_at_tau']} |")
        lines += ["", "| cell | ruler | source | nights | d_pooled | d_pooled_se | d_pooled_over_se | "
                  "night difference / shot error | chi2 p | readout_differs | counted |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        f2 = lambda x: "" if x is None else f"{x:.2f}"
        for r in g["rows"]:
            lines.append(f"| {r['cell']} | {r['ruler']} | {r['source']} | {r['nights']} | {_r3(r['d_pooled'])} | "
                         f"{_r3(r['d_pooled_se'])} | {f2(r['d_pooled_over_se'])} | {f2(r['ratio'])} | {_r3(r['p'])} | "
                         f"{'yes' if r['readout_differs'] else ''} | {'yes' if r['ruler'] in COUNTED_RULERS else 'no'} |")
        lines.append("")
        if len(g["nights"]) >= 2:
            every, unmarked = counts_line(g["rows"]), counts_line([r for r in g["rows"] if not r["readout_differs"]])
            lines += ["Analysis D's counting over this group (chi2 with nights - 1 degrees of freedom; the original "
                      "rulers only, counted = yes; no verdict):", ""]
            for name, c in (("every row", every), ("rows without readout_differs", unmarked)):
                if c:
                    lines.append(f"- {name}: {c['beyond']} of {c['rows']} (cell, ruler) with the night difference "
                                 f"beyond the shot error (p < {LEVEL}); median night difference / shot error "
                                 f"{c['median_ratio']:.2f}.")
            lines += ["", NOISE_ONLY_NOTE]
            lines.append("")
    if not_read:
        lines += ["## Not read", ""] + [f"- {n['night']}: {n['not_read']}" for n in not_read] + [""]
    return "\n".join(lines) + "\n"


def _full(x):
    """A ratio or p written unrounded (6 significant digits): they are compared with 1.96 / 0.05, not quoted."""
    return "" if x is None else f"{x:.6g}"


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
    groups = summary(nights)
    write_csv(os.path.join(a.out, "cells.csv"), CELL_COLS, [r for n in ok for r in n["cells"]], {"M_ratio", "W_ratio"})
    write_csv(os.path.join(a.out, "rulers.csv"), RULER_COLS, [r for n in ok for r in n["rulers"]], {"d", "t_se", "se"})
    write_csv(os.path.join(a.out, "readout.csv"), READ_COLS, [r for n in ok for r in n["readout"]],
              {"e_head", "e_tail", "tail_minus_head", "tail_minus_head_se", "tail_minus_head_over_se", "pair_difference"})
    write_csv(os.path.join(a.out, "pooled.csv"), POOLED_COLS,
              [dict(r, group=g["group"], night_diff_over_se=_full(r["ratio"]), chi2_p=_full(r["p"]),
                    counted="yes" if r["ruler"] in COUNTED_RULERS else "no") for g in groups for r in g["rows"]],
              {"d_pooled", "d_pooled_se", "d_pooled_over_se"})
    open(os.path.join(a.out, "summary.md"), "w", encoding="utf-8").write(
        summary_md(groups, [n for n in nights if "not_read" in n]))
    print(f"ruler_nights_side: {len(ok)} nights read, {len(nights) - len(ok)} not read; "
          f"{sum(len(n['rulers']) for n in ok)} ruler rows; {len(groups)} pairing groups -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
