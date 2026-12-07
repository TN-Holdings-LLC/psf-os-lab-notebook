"""Workplace VS (sono23, item 1): the t = 4 |0> mirror per physical qubit, by hand from the records (no TOQB tool):
manifest cells -> the cell of p2d_A{0,1,2}_t4_L_s00_mirror (no _dd), pubs -> its pub number, raw_counts rows -> counts,
<Z_i> = (n0 - n1) / shots with classical bit i = labels[i] of the run json (bitstrings: rightmost is bit 0).
Then the per-qubit lowest and mean over the three arms, arms below 0.3, and over the nights the low nights and the
longest run of low nights (low: lowest arm below 0.3).

  python vs_hand_mirrors.py EXTRACT_DIR OUT.csv
"""
import csv
import json
import os
import sys

root, out = sys.argv[1:3]
NIGHTS = ["ohm-ruler-night-2026-11-24", "ohm-ruler3-night-2026-11-25", "ohm-ruler4-night-2026-11-26",
          "ohm-ruler6-night-2026-12-01", "dd-night-2026-12-03b"]
QS = [101, 102, 103, 104, 110]
TAU = 0.3
rows, low = [], {q: [] for q in QS}
for night in NIGHTS:
    d = os.path.join(root, night)
    man = json.load(open(os.path.join(d, "manifest.json")))
    raw = {r["pub"]: r["counts"] for r in json.load(open(os.path.join(d, "raw_counts.json")))["rows"]}
    per = {q: [] for q in QS}
    for arm in ("A0", "A1", "A2"):
        name = f"p2d_{arm}_t4_L_s00_mirror"
        cells = [c["cell"] for c in man["cells"] if c["name"] == name]
        assert len(cells) == 1, (night, name, cells)
        pubs = [k for k, p in enumerate(man["pubs"]) if p["cell"] == cells[0]]
        assert len(pubs) == 1, (night, name, pubs)
        counts = raw[pubs[0]]
        labels = json.load(open(os.path.join(d, "runs", name + ".json")))["labels"]
        shots = sum(counts.values())
        keys = list(counts)
        assert all(len(k) == len(labels) and set(k) <= {"0", "1"} for k in keys), (night, name, keys[:2])
        for q in QS:
            i = labels.index(q)
            n1 = sum(v for k, v in counts.items() if k[-1 - i] == "1")
            per[q].append((shots - 2 * n1) / shots)
        rows_arm = dict(night=night, arm=arm, cell=cells[0], pub=pubs[0], shots=shots)
        rows.append(dict(rows_arm, **{f"z{q}": round(per[q][-1], 3) for q in QS}))
    rows.append(dict(night=night, arm="summary", cell="", pub="", shots="", **{
        f"z{q}": f"lowest {min(per[q]):.3f} mean {sum(per[q]) / 3:.3f} below {sum(x < TAU for x in per[q])}"
        for q in QS}))
    for q in QS:
        low[q].append(min(per[q]) < TAU)
with open(out, "w", newline="\n") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for r in rows:
    if r["arm"] == "summary":
        print(r["night"], {q: r[f"z{q}"] for q in QS})
for q in QS:
    best = cur = 0
    for x in low[q]:
        cur = cur + 1 if x else 0
        best = max(best, cur)
    print(f"q{q}: low nights {sum(low[q])} of {len(low[q])}, longest run {best}, still low at last night {low[q][-1]}")
