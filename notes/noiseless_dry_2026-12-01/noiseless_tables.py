"""Tables of the noiseless dry runs of the seventh night's sent circuits (workplace VS, 2026-12-01; home's item A;
author The Architect). Read only. Per run: scores3_s{seed}.json and scores5_s{seed}.json (score5, tau 0.3).

1. Per ruler and t: the share of DIFFERS (t quantile; and 2 SE) over runs x cells.
2. The runs taken two at a time (runs 1-2, 3-4, ...): per pair, analysis D's counting over the original rulers
   (a), (b), (c), (d), (d1), (e), (de), (a'): how many (cell, ruler) have p < 0.05 (chi2 of (d1 - d2)^2 /
   (se1^2 + se2^2), one degree of freedom) and the median |d1 - d2| / sqrt(se1^2 + se2^2): "the noise-only yardstick"
   for two nights.
3. The seventh night's own record set beside: the same counts of (1).

  python noiseless_tables.py OUT_DIR RECORD_OR7_DIR
"""
import collections
import glob
import json
import math
import os
import re
import sys

COUNTED = ("a", "b", "c", "d", "d1", "e", "de", "a_prime")


def rulers(s3, s5):
    """{(cell, ruler): dict(d, se, t, 2se)} from one run's scores3 and scores5."""
    out = {}
    for cell, c in s3["cells"].items():
        for r, v in c["rulers"].items():
            out[(cell, r)] = v
        for r, v in s5["cells"].get(cell, {}).items():
            if isinstance(v, dict) and "words" in v:
                out[(cell, r)] = v
    return out


def t_of(cell):
    return int(re.search(r"_t(\d+)_", cell).group(1))


def main():
    out, rec = sys.argv[1:3]
    runs = []
    for f3 in sorted(glob.glob(os.path.join(out, "scores3_s*.json"))):
        seed = re.search(r"_s(\d+)\.json$", f3).group(1)
        s3, s5 = json.load(open(f3)), json.load(open(os.path.join(out, f"scores5_s{seed}.json")))
        runs.append((seed, rulers(s3, s5)))
    lines = [f"# Noiseless dry runs of the seventh night's sent circuits: {len(runs)} runs (shot seeds only differ)", "",
             "Aer matrix-product state, no noise, the circuits as sent on 2026-11-30 (or7, 175); the ring sentinel (40",
             "qubits) given all-zero counts as in every dry run; scored by score5 with the night's answers, tau 0.3.", "",
             "## 1. DIFFERS share per ruler and t (runs x cells; t quantile / 2 SE)", "",
             "| ruler | t | cells | DIFFERS (t) | DIFFERS (2 SE) | counted |", "|---|---|---|---|---|---|"]
    agg = collections.defaultdict(lambda: [0, 0, 0])
    for _, rs in runs:
        for (cell, r), v in rs.items():
            a = agg[(r, t_of(cell))]
            a[0] += 1
            a[1] += v["words"]["t"] == "DIFFERS"
            a[2] += v["words"]["2se"] == "DIFFERS"
    tot = collections.defaultdict(lambda: [0, 0, 0])
    for (r, t), (n, d1, d2) in sorted(agg.items()):
        lines.append(f"| {r} | {t} | {n} | {d1} ({100 * d1 / n:.0f}%) | {d2} ({100 * d2 / n:.0f}%) | "
                     f"{'yes' if r in COUNTED else ''} |")
        if r in COUNTED:
            for k, x in enumerate((n, d1, d2)):
                tot[t][k] += x
    lines += ["", "Counted rulers together:", ""]
    for t, (n, d1, d2) in sorted(tot.items()):
        lines.append(f"- t = {t}: {d1} of {n} DIFFERS by the t quantile ({100 * d1 / n:.1f}%), {d2} by 2 SE "
                     f"({100 * d2 / n:.1f}%)")
    lines += ["", "## 2. Two runs at a time (analysis D's counting over the counted rulers)", "",
              "| pair | (cell, ruler) | p < 0.05 | median difference / shot error |", "|---|---|---|---|"]
    allz, allp = [], []
    for i in range(0, len(runs) - 1, 2):
        (sa, ra), (sb, rb) = runs[i], runs[i + 1]
        zs, ps = [], []
        for key in sorted(set(ra) & set(rb)):
            if key[1] not in COUNTED:
                continue
            a, b = ra[key], rb[key]
            if a.get("se") is None or b.get("se") is None or not (a["se"] or b["se"]):
                continue
            z = abs(a["d"] - b["d"]) / math.sqrt(a["se"] ** 2 + b["se"] ** 2)
            zs.append(z)
            ps.append(math.erfc(z / math.sqrt(2)))
        zs_sorted = sorted(zs)
        m = len(zs_sorted)
        med = zs_sorted[m // 2] if m % 2 else (zs_sorted[m // 2 - 1] + zs_sorted[m // 2]) / 2
        nb = sum(p < 0.05 for p in ps)
        allz += zs
        allp += ps
        lines.append(f"| runs {i + 1}-{i + 2} | {m} | {nb} | {med:.2f} |")
    if allz:
        s = sorted(allz)
        med = s[len(s) // 2] if len(s) % 2 else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2
        nb = sum(p < 0.05 for p in allp)
        lines += ["", f"Over every pair: {nb} of {len(allz)} ({100 * nb / len(allz):.1f}%) with p < 0.05; median "
                      f"{med:.2f} (with only shot noise, about 5% and 0.67 are expected for a correct SE)."]
    # 3. the night itself
    s3 = json.load(open(os.path.join(rec, "scores3.json")))
    s5 = json.load(open(os.path.join(rec, "scores5.json")))
    rs = rulers(s3, s5)
    lines += ["", "## 3. The night itself (2026-11-30, kingston), counted rulers", ""]
    nt = collections.defaultdict(lambda: [0, 0])
    for (cell, r), v in rs.items():
        if r in COUNTED:
            nt[t_of(cell)][0] += 1
            nt[t_of(cell)][1] += v["words"]["t"] == "DIFFERS"
    for t, (n, d) in sorted(nt.items()):
        lines.append(f"- t = {t}: {d} of {n} DIFFERS by the t quantile")
    # 4. per cell: is the SE the spread of d over runs? (ruler (d); without noise every ruler of a cell reads alike)
    import statistics as st
    lines += ["", "## 4. Per cell, ruler (d): the spread of d over the runs against its SE", "",
              "| cell | mean d | SD of d over runs | mean SE | SD / SE |", "|---|---|---|---|---|"]
    for cell in sorted({c for _, rs in runs for (c, r) in rs if r == "d"}, key=lambda c: (t_of(c), c)):
        vs = [rs[(cell, "d")] for _, rs in runs if (cell, "d") in rs]
        d, se = [v["d"] for v in vs], [v["se"] for v in vs]
        lines.append(f"| {cell} | {st.mean(d):+.3f} | {st.stdev(d):.3f} | {st.mean(se):.3f} | "
                     f"{st.stdev(d) / st.mean(se):.2f} |")
    sys.stdout.buffer.write(("\n".join(lines) + "\n").encode("utf-8"))      # LF on every platform


if __name__ == "__main__":
    main()
