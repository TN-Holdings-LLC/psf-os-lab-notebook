#!/usr/bin/env python3
# Second hand on the fez edge scan repeat of 2026-12-12 (prereg/edge_scan_repeat_2026-12-09.md, ER-1 and ER-2), home VS.
# Reads only edges/job/manifest.json, edges/job/raw_counts.json and edges/runs/*.json of the night, and the
# 2026-12-07 scan's edges/score.json for its top quarter; no code under gpu/ or tools/. The night's score.json,
# repeat.json and avoid_edges.json are read only at the end, to compare.
# Edge reading (as 2026-12-07): d = the drop of the mean of the two ends' <Z> from k = 0 to k = 16; SE = the two ends'
# SEs in quadrature / 2, each end's SE the two circuits' binomial SEs in quadrature; FALLS WITH CZ when d > 2 SE, NO
# FALL SEEN otherwise; NEGATIVE AT K when the mean at k = 16 lies below 0 by more than twice its own SE.
# Rankings: d as score.json writes it (4 decimals), from the largest, ties broken by the edge's qubit numbers; the top
# quarter = round(0.25 x edges). ER-1 (case c): 27-28, 63-64 and 102-103 all in the new top quarter. ER-2: p = share of
# the 2026-12-07 top quarter (43) in the new top quarter, SE = sqrt(p (1 - p) / 43); holds when p >= 0.5 (beside:
# p - 2 SE >= 0.5, and p - 2 SE against chance 0.25, and the words at 0.4 and 0.6).
# Avoid list: (a) NEGATIVE AT K; (b) the top quarter by d; (c) an edge touching a qubit whose mean <Z> over its k = 0
# readings is below 0.5.
# usage: python repeat_second_hand.py NIGHT_EDGES_DIR EARLIER_SCORE_JSON OUT.json
# Author: The Architect <love.os.architect@proton.me>
import json
import math
import os
import sys

E, EARLIER, OUT = sys.argv[1], sys.argv[2], sys.argv[3]


def as_list(v):
    return json.loads(v) if isinstance(v, str) else v


def key(e):
    a, b = sorted(int(x) for x in (e.split("-") if isinstance(e, str) else e))
    return a, b


man = json.load(open(os.path.join(E, "job", "manifest.json")))
raw = json.load(open(os.path.join(E, "job", "raw_counts.json")))
cell = {c["cell"]: c["name"] for c in man["cells"]}
names = [cell[p["cell"]] for p in man["pubs"]]
rows = {int(r["pub"]): r["counts"] for r in raw["rows"]}

Z, EDGES = {}, {}
for i, nm in enumerate(names):
    run = json.load(open(os.path.join(E, "runs", nm + ".json")))
    meas, k, g = as_list(run["measured"]), int(run["k"]), int(run["group"])
    counts = rows[i]
    n = sum(counts.values())
    zq = {}
    for j, q in enumerate(meas):
        ones = sum(c for kk, c in counts.items() if kk.replace(" ", "")[-1 - j] == "1")
        z = 1 - 2 * ones / n
        zq[int(q)] = (z, (1 - z * z) / n)
    Z[(g, k)] = zq
    EDGES.setdefault(g, [tuple(map(int, e)) for e in as_list(run["edges"])])

edges = {}
for g, es in EDGES.items():
    for a, b in es:
        z0, z16 = Z[(g, 0)], Z[(g, 16)]
        d = ((z0[a][0] + z0[b][0]) - (z16[a][0] + z16[b][0])) / 2
        se = math.sqrt(z0[a][1] + z16[a][1] + z0[b][1] + z16[b][1]) / 2
        m16 = (z16[a][0] + z16[b][0]) / 2
        se16 = math.sqrt(z16[a][1] + z16[b][1]) / 2
        edges[f"{a}-{b}"] = dict(d=d, se=se, word="FALLS WITH CZ" if d > 2 * se else "NO FALL SEEN",
                                 mean_z_at_kmax=m16, negative_at_kmax=m16 < -2 * se16, k0=(z0[a][0], z0[b][0]))


def top_quarter(dvals):
    """dvals: {edge: d as written (4 decimals)}; the top round(0.25 x n), ties by the edge's qubit numbers."""
    order = sorted(dvals, key=lambda e: (-dvals[e], key(e)))
    return order[:int(round(0.25 * len(order)))]


new_d = {e: round(r["d"], 4) for e, r in edges.items()}
earlier = json.load(open(EARLIER))
old_d = {r["edge"]: r["d"] for r in earlier["rows"]}
common = sorted(set(new_d) & set(old_d), key=key)
new_top = top_quarter({e: new_d[e] for e in common})
old_top = top_quarter({e: old_d[e] for e in common})

er1 = {e: e in new_top for e in ("27-28", "63-64", "102-103")}
kept = sorted(set(old_top) & set(new_top))
p = len(kept) / len(old_top)
se = math.sqrt(p * (1 - p) / len(old_top))
er2 = dict(top=len(old_top), kept=len(kept), p=p, se=se,
           words={str(t): ("STAYS" if p >= t else "DOES NOT STAY") for t in (0.4, 0.5, 0.6)},
           against_chance="STAYS" if p - 2 * se > 0.25 else "DOES NOT STAY",
           at_0_5=dict(plain="HOLDS" if p >= 0.5 else "DOES NOT HOLD",
                       two_se="HOLDS" if p - 2 * se >= 0.5 else "DOES NOT HOLD"),
           kept_edges=sorted(kept))

# k = 0 means per qubit (one reading per scanned edge it is on), this night and 2026-12-07's low list from its scan
z0 = {}
for e, r in edges.items():
    a, b = key(e)
    z0.setdefault(a, []).append(r["k0"][0])
    z0.setdefault(b, []).append(r["k0"][1])
low = sorted(q for q, v in z0.items() if sum(v) / len(v) < 0.5)

# the avoid list (a)(b)(c)
reasons = {}
for e, r in edges.items():
    if r["negative_at_kmax"]:
        reasons.setdefault(e, set()).add("a")
for e in top_quarter(new_d):
    reasons.setdefault(e, set()).add("b")
for e in edges:
    if set(key(e)) & set(low):
        reasons.setdefault(e, set()).add("c")
avoid = {e: sorted(r) for e, r in sorted(reasons.items(), key=lambda x: key(x[0]))}

# compare with the record (read only now)
sc = json.load(open(os.path.join(E, "score.json")))
d_score = []
for row in sc["rows"]:
    m = edges.get(row["edge"])
    ok = (m is not None and row["word"] == m["word"] and row["negative_at_kmax"] == m["negative_at_kmax"]
          and abs(row["d"] - m["d"]) <= 0.00005 + 1e-12 and abs(row["se"] - m["se"]) <= 0.00005 + 1e-12
          and abs(row["mean_z_at_kmax"] - m["mean_z_at_kmax"]) <= 0.00005 + 1e-12)
    if not ok:
        d_score.append(f"{row['edge']}: mine {m} record {row}")
rep = json.load(open(os.path.join(E, "repeat.json")))
d_rep = []
if rep["ER1_c"]["in_later_top"] != er1:
    d_rep.append(f"ER1 in_later_top mine {er1} record {rep['ER1_c']['in_later_top']}")
if rep["ER1_c"]["word"] != ("HOLDS" if all(er1.values()) else "FAILS"):
    d_rep.append(f"ER1 word record {rep['ER1_c']['word']}")
for f in ("top", "kept"):
    if rep["ER2"][f] != er2[f]:
        d_rep.append(f"ER2 {f} mine {er2[f]} record {rep['ER2'][f]}")
for f in ("p", "se"):
    if abs(rep["ER2"][f] - er2[f]) > 1e-12:
        d_rep.append(f"ER2 {f} mine {er2[f]} record {rep['ER2'][f]}")
for f in ("words", "against_chance", "at_0_5"):
    if rep["ER2"][f] != er2[f]:
        d_rep.append(f"ER2 {f} mine {er2[f]} record {rep['ER2'][f]}")
if sorted(rep["ER2"]["kept_edges"]) != er2["kept_edges"]:
    d_rep.append("ER2 kept_edges differ")
for e, v in rep["ER1"].items():
    if v["later_word"] != edges[e]["word"] or abs(v["later_d"] - edges[e]["d"]) > 0.00005 + 1e-12:
        d_rep.append(f"ER1 row {e}: mine {edges[e]['word']} {edges[e]['d']:.4f} record {v}")
if rep["beside_low_qubits"]["later"] != low:
    d_rep.append(f"low qubits mine {low} record {rep['beside_low_qubits']['later']}")
av = json.load(open(os.path.join(E, "avoid_edges.json")))
rec_av = {i["edge"]: sorted(i["reasons"]) for i in av["edges"]}
d_av = []
if rec_av != avoid:
    d_av.append(dict(only_mine=sorted(set(avoid) - set(rec_av)), only_record=sorted(set(rec_av) - set(avoid)),
                     reason_diff={e: (avoid[e], rec_av[e]) for e in set(avoid) & set(rec_av) if avoid[e] != rec_av[e]}))
if av["low_qubits"] != low:
    d_av.append(f"low qubits mine {low} record {av['low_qubits']}")
counts = dict(a=sum("a" in r for r in avoid.values()), b=sum("b" in r for r in avoid.values()),
              c=sum("c" in r for r in avoid.values()), edges=len(avoid), scored=len(edges))
if {k: av["counts"][k] for k in counts} != counts:
    d_av.append(f"counts mine {counts} record {av['counts']}")
low_z0 = {str(q): [round(x, 4) for x in z0[q]] for q in low}
if {k: sorted(v) for k, v in av["low_qubits_z0"].items()} != {k: sorted(v) for k, v in low_z0.items()}:
    d_av.append(f"low_qubits_z0 mine {low_z0} record {av['low_qubits_z0']}")

out = dict(circuits=len(names), edges=len(edges), falls=sum(r["word"] == "FALLS WITH CZ" for r in edges.values()),
           negative_at_kmax=sorted((e for e, r in edges.items() if r["negative_at_kmax"]), key=key),
           ER1=dict(in_new_top=er1, word="HOLDS" if all(er1.values()) else "FAILS",
                    rows={e: dict(word=edges[e]["word"], d=edges[e]["d"]) for e in er1}),
           ER2=er2, low_qubits=low, low_qubits_earlier=None,
           avoid=dict(counts=counts, edges=avoid),
           vs_record=dict(score_differences=d_score, repeat_differences=d_rep, avoid_differences=d_av),
           rows={e: {k: v for k, v in r.items() if k != "k0"} for e, r in edges.items()})
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(edges)} edges, FALLS {out['falls']}, NEGATIVE AT K {out['negative_at_kmax']}")
print("ER-1", out["ER1"]["word"], er1, {e: round(edges[e]["d"], 4) for e in er1})
print(f"ER-2 kept {len(kept)} of {len(old_top)}, p {p:.4f} SE {se:.4f}; {er2['at_0_5']}; words {er2['words']}; "
      f"against chance {er2['against_chance']}")
print("low qubits", low, "| avoid counts", counts)
print("differences: score", len(d_score), "repeat", len(d_rep), "avoid", len(d_av))
for x in d_score[:5] + d_rep[:5] + d_av[:5]:
    print("  ", x)
