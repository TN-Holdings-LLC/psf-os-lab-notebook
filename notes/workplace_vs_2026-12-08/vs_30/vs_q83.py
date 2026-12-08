"""VS その30 item 2 (qubit 83, and the rank of every edge the new placements use). Raw counts only.
  python vs_q83.py EDGE_SCAN_DIR MY_AVOID_JSON
For 82-83 and 83-84 at k = 0 and 16: the circuit holding the edge, the clbit of 83 (index in measured), the shots with
that character 0 and 1 (the i-th character from the right), and <Z> = (n0 - n1) / shots; the same for the other end."""
import json, os, sys
E, A = sys.argv[1], sys.argv[2]; D = os.path.join(E, "edges")
man = json.load(open(os.path.join(D, "job", "manifest.json"))); rc = json.load(open(os.path.join(D, "job", "raw_counts.json")))
name = {c["cell"]: c["name"] for c in man["cells"]}
counts = {name[man["pubs"][r["pub"]]["cell"]]: r["counts"] for r in rc["rows"]}
runs = {f[:-5]: json.load(open(os.path.join(D, "runs", f))) for f in os.listdir(os.path.join(D, "runs")) if f.endswith(".json")}
for edge in ([82, 83], [83, 84]):
    for k in (0, 16):
        nm = [n for n, r in runs.items() if r["k"] == k and edge in r["edges"]][0]
        r = runs[nm]; cnt = counts[nm]; tot = sum(cnt.values()); line = []
        for q in edge:
            i = r["measured"].index(q)
            n1 = sum(v for key, v in cnt.items() if key[-1 - i] == "1")
            line.append(f"q{q} clbit {i}: 0 in {tot - n1}, 1 in {n1}, <Z> {(tot - 2 * n1) / tot:+.3f}")
        print(f"{edge[0]}-{edge[1]} k={k:2d} ({nm}, {tot} shots): " + "; ".join(line))
per = json.load(open(A))["per_edge"]
rank = {tuple(p["edge"]): (i + 1, p) for i, p in enumerate(per)}
print("\nedges the new placements use, rank by d among 173 (the list takes the top 43):")
for e in [(83, 84), (84, 85), (85, 86), (86, 87), (87, 88), (88, 89), (89, 90), (90, 91), (91, 92), (92, 93), (93, 94), (1, 2), (2, 3)]:
    if e in rank:
        i, p = rank[e]
        print(f"  {e[0]}-{e[1]}: rank {i}, d {p['d']:+.3f} (SE {p['se_d']:.3f}), mean <Z> k=0 {p['m0']:+.3f}, k=16 {p['m16']:+.3f}")
    else:
        print(f"  {e[0]}-{e[1]}: not scanned")
