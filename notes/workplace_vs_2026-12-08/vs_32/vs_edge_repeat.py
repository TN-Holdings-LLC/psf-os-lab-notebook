"""VS その32 item 1: ER-1 (case c) and ER-2 (threshold 0.5) without tools/edge_repeat.py.
  python vs_edge_repeat.py EARLIER_SCORE_JSON LATER_SCORE_JSON
Reads only the two score.json files (rows: edge, d). Common edges = edges in both. Top = the 43 (= round(0.25 x
common)) largest d among the common edges. Ties at the 43rd/44th place are printed (d is kept to 4 places there).
ER-1 (c): every edge negative at k on the earlier night is in the later top. ER-2: k = |earlier top & later top|,
p = k / 43, SE = sqrt(p (1 - p) / 43); plain p >= 0.5, with 2 SE p - 2 SE >= 0.5."""
import json, math, sys
s1, s2 = (json.load(open(f)) for f in sys.argv[1:3])
d1 = {r["edge"]: r["d"] for r in s1["rows"]}; d2 = {r["edge"]: r["d"] for r in s2["rows"]}
common = sorted(set(d1) & set(d2))
n = int(round(0.25 * len(common)))
print(f"edges: earlier {len(d1)}, later {len(d2)}, common {len(common)}; top {n}")
def top(d, tag):
    r = sorted(common, key=lambda e: (-d[e], e))
    print(f"  {tag}: 43rd {r[n-1]} d {d[r[n-1]]:+.3f}, 44th {r[n]} d {d[r[n]]:+.3f}, "
          f"{'TIE at the boundary' if d[r[n-1]] == d[r[n]] else 'no tie at the boundary'}")
    return set(r[:n]), {e: i + 1 for i, e in enumerate(r)}
t1, rk1 = top(d1, "earlier"); t2, rk2 = top(d2, "later")
neg = [r["edge"] for r in s1["rows"] if r.get("negative_at_kmax")]
print(f"earlier negative at k: {neg}")
for e in ("27-28", "63-64", "102-103"):
    print(f"  {e}: in earlier list {e in neg}; later d {d2[e]:+.3f}, later rank {rk2[e]} of {len(common)}, "
          f"in later top {e in t2}")
print(f"ER-1 (c): {'HOLDS' if neg and all(e in t2 for e in neg) else 'FAILS'}")
k = len(t1 & t2); p = k / n; se = math.sqrt(p * (1 - p) / n)
print(f"ER-2: k {k} of {n}, p {p:.3f}, SE {se:.3f}, p - 2 SE {p - 2 * se:.3f}; "
      f"plain (p >= 0.5) {'HOLDS' if p >= 0.5 else 'FAILS'}; with 2 SE {'HOLDS' if p - 2 * se >= 0.5 else 'FAILS'}")
print(f"  kept: {sorted(t1 & t2, key=lambda e: [int(x) for x in e.split('-')])}")
