#!/usr/bin/env python3
# Second hand on the edge scans (12-07 fez; reused unchanged for 12-09 kingston, the same reading), home VS.
# Reads only edges/runs/*.json (edges, measured, k, shots), edges/job/manifest.json and edges/job/raw_counts.json;
# no gpu/edge_scan.py, no gpu/split1014.py. The recorded edges/score.json is read only at the end, to compare.
# Reading as declared: per edge d = the drop of the mean of the two ends' <Z> from k = 0 to k = 16; SE = the two ends'
# SEs in quadrature / 2, each end's SE the two circuits' binomial SEs in quadrature; FALLS WITH CZ when d > 2 SE,
# NO FALL SEEN otherwise. Beside: NEGATIVE AT K when the mean at k = 16 lies below 0 by more than twice its own SE.
# usage: python edge_second_hand.py EDGES_DIR OUT.json
# Author: The Architect <love.os.architect@proton.me>
import json
import math
import os
import sys

E, OUT = sys.argv[1], sys.argv[2]


def as_list(v):
    return json.loads(v) if isinstance(v, str) else v


man = json.load(open(os.path.join(E, "job", "manifest.json")))
raw = json.load(open(os.path.join(E, "job", "raw_counts.json")))
cell = {c["cell"]: c["name"] for c in man["cells"]}
names = [cell[p["cell"]] for p in man["pubs"]]
rows = {r["pub"]: r["counts"] for r in raw["rows"]}

# per circuit: <Z> and binomial variance per measured qubit; the circuit's edges and k
Z = {}            # (group, k) -> {qubit: (z, var)}
EDGES = {}        # group -> list of edges
shots = set()
for i, nm in enumerate(names):
    run = json.load(open(os.path.join(E, "runs", nm + ".json")))
    meas, k, g = as_list(run["measured"]), int(run["k"]), int(run["group"])
    counts = rows[i]
    n = sum(counts.values())
    shots.add(n)
    zq = {}
    for j, q in enumerate(meas):
        ones = sum(c for key, c in counts.items() if key.replace(" ", "")[-1 - j] == "1")
        z = 1 - 2 * ones / n
        zq[int(q)] = (z, (1 - z * z) / n)
    Z[(g, k)] = zq
    EDGES.setdefault(g, [tuple(map(int, e)) for e in as_list(run["edges"])])

KS = sorted({k for _, k in Z})
res = {}
for g, edges in EDGES.items():
    for a, b in edges:
        z0, z16 = Z[(g, 0)], Z[(g, 16)]
        d = ((z0[a][0] + z0[b][0]) - (z16[a][0] + z16[b][0])) / 2
        se_a = math.sqrt(z0[a][1] + z16[a][1])
        se_b = math.sqrt(z0[b][1] + z16[b][1])
        se = math.sqrt(se_a ** 2 + se_b ** 2) / 2
        m16 = (z16[a][0] + z16[b][0]) / 2
        se16 = math.sqrt(z16[a][1] + z16[b][1]) / 2
        res[f"{a}-{b}"] = dict(group=g, d=d, se=se, word="FALLS WITH CZ" if d > 2 * se else "NO FALL SEEN",
                               mean_z_at_kmax=m16, se_at_kmax=se16, negative_at_kmax=m16 < -2 * se16,
                               z_ends={str(k): [Z[(g, k)][a][0], Z[(g, k)][b][0]] for k in KS})

out = dict(n_circuits=len(names), shots=sorted(shots), ks=KS, n_edges=len(res),
           falls=sum(r["word"] == "FALLS WITH CZ" for r in res.values()),
           negative_at_kmax=[e for e, r in res.items() if r["negative_at_kmax"]], edges=res)

# ES-1: 102-103 FALLS WITH CZ and NEGATIVE AT K
r = res.get("102-103")
out["ES_1"] = dict(row=r, held=bool(r and r["word"] == "FALLS WITH CZ" and r["negative_at_kmax"]))

# qubits whose <Z> at k = 0 is below 0.5, and every edge holding 57 or 82, at k = 0, 4, 16
low = {}
for (g, k), zq in Z.items():
    if k == 0:
        for q, (z, _) in zq.items():
            if z < 0.5:
                low.setdefault(q, []).append(dict(group=g, z=z))
out["low_at_k0"] = low
watch = {}
for e, rr in res.items():
    a, b = map(int, e.split("-"))
    for q in (57, 82):
        if q in (a, b):
            watch.setdefault(str(q), []).append(dict(edge=e, group=rr["group"], word=rr["word"],
                                                     z_q={k: rr["z_ends"][k][(a, b).index(q)] for k in rr["z_ends"]},
                                                     z_other={k: rr["z_ends"][k][1 - (a, b).index(q)] for k in rr["z_ends"]}))
out["q57_q82"] = watch

# compare with the recorded score.json (read only now); its numbers are rounded, so compare to their rounding
sc = json.load(open(os.path.join(E, "score.json")))
diff, same = [], 0
for row in sc["rows"]:
    m = res.get(row["edge"])
    if m is None:
        diff.append(f"{row['edge']} missing in mine")
        continue
    ok = (row["word"] == m["word"] and row["negative_at_kmax"] == m["negative_at_kmax"]
          and abs(row["d"] - m["d"]) <= 0.0005 + 1e-12 and abs(row["se"] - m["se"]) <= 0.00005 + 1e-12
          and abs(row["mean_z_at_kmax"] - m["mean_z_at_kmax"]) <= 0.00005 + 1e-12)
    same += ok
    if not ok:
        diff.append(f"{row['edge']} mine d {m['d']:.4f} se {m['se']:.4f} {m['word']} m16 {m['mean_z_at_kmax']:.4f} "
                    f"neg {m['negative_at_kmax']} | record {row}")
out["vs_record"] = dict(rows_record=len(sc["rows"]), equal=same, differences=diff,
                        record_falls=sc["falls"], record_negative=sc["negative_at_kmax"])
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k not in ("edges",)}, indent=1, ensure_ascii=False)[:6000])
