"""VS その30 item 1: the avoid list rebuilt without tools/avoid_edges.py. Reads only edges/runs/*.json (edges, k,
measured), edges/job/raw_counts.json and edges/job/manifest.json; then compares with avoid_edges.json.
  python vs_avoid_edges.py EDGE_SCAN_DIR [OUT_JSON]
<Z> of a qubit = (n0 - n1) / shots, clbit i = i-th character from the right, clbit i measures measured[i].
SE of one end in one circuit: sqrt((1 - z^2) / shots) (binomial, as prereg/edge_scan_2026-12-07.md).
Edge mean at k: (z_a + z_b) / 2, SE = sqrt(se_a^2 + se_b^2) / 2.
d = mean at k=0 - mean at k=16; SE_d = sqrt(sum over the two ends of (se_k0^2 + se_k16^2)) / 2.
(a) mean at k=16 below 0 by more than 2 SE; (b) top 43 of the 173 edges by d; (c) k=0 own <Z> < 0.5: scanned edges
touching such a qubit."""
import json, math, os, sys
E = sys.argv[1]; D = os.path.join(E, "edges")
man = json.load(open(os.path.join(D, "job", "manifest.json")))
rc = json.load(open(os.path.join(D, "job", "raw_counts.json")))
cell_of_pub = {i: p["cell"] for i, p in enumerate(man["pubs"])}
name_of_cell = {c["cell"]: c["name"] for c in man["cells"]}
counts = {name_of_cell[cell_of_pub[r["pub"]]]: r["counts"] for r in rc["rows"]}
z = {}          # (k, group, qubit) -> (z, se): a qubit sits in several groups' circuits
edges_k = {}    # k -> list of (group, edge)
for nm in sorted(f[:-5] for f in os.listdir(os.path.join(D, "runs")) if f.endswith(".json")):
    r = json.load(open(os.path.join(D, "runs", nm + ".json")))
    cnt = counts[nm]; tot = sum(cnt.values()); k = r["k"]
    for i, q in enumerate(r["measured"]):
        n1 = sum(v for key, v in cnt.items() if key.replace(" ", "")[-1 - i] == "1")
        zz = (tot - 2 * n1) / tot
        assert (k, r["group"], q) not in z
        z[(k, r["group"], q)] = (zz, math.sqrt(max(0.0, 1 - zz * zz) / tot))
    edges_k.setdefault(k, []).extend((r["group"], tuple(e)) for e in r["edges"])
E0 = sorted(edges_k[0]); assert sorted(edges_k[16]) == E0
rows = []
for g, (a, b) in E0:
    m0 = (z[(0, g, a)][0] + z[(0, g, b)][0]) / 2; m16 = (z[(16, g, a)][0] + z[(16, g, b)][0]) / 2
    se16 = math.sqrt(z[(16, g, a)][1] ** 2 + z[(16, g, b)][1] ** 2) / 2
    sed = math.sqrt(sum(z[(0, g, q)][1] ** 2 + z[(16, g, q)][1] ** 2 for q in (a, b))) / 2
    rows.append(dict(edge=[a, b], m0=m0, m16=m16, se16=se16, d=m0 - m16, se_d=sed))
A = [r["edge"] for r in rows if r["m16"] < -2 * r["se16"]]
ranked = sorted(rows, key=lambda r: -r["d"])
B = [r["edge"] for r in ranked[:43]]
low = sorted({q for (k, g, q), (zz, _) in z.items() if k == 0 and zz < 0.5})
for q in low:
    print(f"   low qubit {q}: k=0 own <Z> per group " + ", ".join(f"g{g} {zz:+.3f}" for (k, g, qq), (zz, _) in sorted(z.items()) if k == 0 and qq == q))
C = [r["edge"] for r in rows if r["edge"][0] in low or r["edge"][1] in low]
mine = sorted({tuple(e) for e in A + B + C})
print(f"scanned edges {len(rows)}")
print(f"(a) k=16 mean below 0 by > 2 SE: {len(A)}: " + ", ".join(f"{a}-{b} (mean {r['m16']:+.3f}, SE {r['se16']:.3f})" for r in rows for a, b in [r['edge']] if r['edge'] in A))
print(f"(b) 43rd by d: {ranked[42]['edge'][0]}-{ranked[42]['edge'][1]} d {ranked[42]['d']:.3f}; 44th: {ranked[43]['edge'][0]}-{ranked[43]['edge'][1]} d {ranked[43]['d']:.3f}; gap {ranked[42]['d'] - ranked[43]['d']:.3f}")
print(f"(c) k=0 own <Z> < 0.5: qubits {low}; scanned edges touching them {len(C)}: " + ", ".join(f"{a}-{b}" for a, b in C))
print(f"union: {len(mine)} edges (a {len(A)}, b {len(B)}, c {len(C)})")
av = json.load(open(os.path.join(E, "avoid_edges.json")))
theirs = sorted({tuple(e["qubits"]) for e in av["edges"]})
only_mine = sorted(set(mine) - set(theirs)); only_theirs = sorted(set(theirs) - set(mine))
print(f"avoid_edges.json: {len(theirs)} edges; only in mine {only_mine}; only in avoid_edges.json {only_theirs}")
print(f"avoid_edges.json low_qubits {av.get('low_qubits')}  counts {av.get('counts')}")
if len(sys.argv) > 2:
    json.dump(dict(a=A, b=B, c=C, low_qubits=low, union=[list(e) for e in mine],
                   per_edge=[{k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()} for r in ranked]),
              open(sys.argv[2], "w"), indent=1)
