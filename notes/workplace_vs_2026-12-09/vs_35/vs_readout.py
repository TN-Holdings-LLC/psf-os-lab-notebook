"""VS その35 item 3: per-qubit (1 - <Z>) / 2 at k = 0 of the 2026-12-07 edge scan, from raw counts only.
  python vs_readout.py EDGE_SCAN_EDGES_DIR
<Z> of a qubit = (n0 - n1) / shots, clbit i = i-th character from the right, clbit i measures measured[i]. A qubit
on edges of several k = 0 circuits: two ways, (A) the mean over the circuits it is on an edge in (each circuit once),
(B) the mean over its edges (a circuit counted once per edge holding the qubit). Quartiles by numpy's default
(linear) and, beside, by the nearest-rank rule."""
import json, math, os, sys
import numpy as np
D = sys.argv[1]
man = json.load(open(os.path.join(D, "job", "manifest.json"))); rc = json.load(open(os.path.join(D, "job", "raw_counts.json")))
name = {c["cell"]: c["name"] for c in man["cells"]}
counts = {name[man["pubs"][r["pub"]]["cell"]]: r["counts"] for r in rc["rows"]}
A, B = {}, {}
for f in sorted(os.listdir(os.path.join(D, "runs"))):
    if not f.endswith(".json"): continue
    r = json.load(open(os.path.join(D, "runs", f)))
    if r["k"] != 0: continue
    cnt = counts[f[:-5]]; tot = sum(cnt.values())
    def z(q):
        i = r["measured"].index(q)
        return (tot - 2 * sum(v for k, v in cnt.items() if k.replace(" ", "")[-1 - i] == "1")) / tot
    onedge = sorted({q for e in r["edges"] for q in e})
    for q in onedge: A.setdefault(q, []).append(z(q))
    for e in r["edges"]:
        for q in e: B.setdefault(q, []).append(z(q))
for tag, M in (("A (each circuit once)", A), ("B (once per edge)", B)):
    eps = sorted((1 - sum(v) / len(v)) / 2 for v in M.values())
    lin = [float(np.quantile(eps, p)) for p in (0.25, 0.5, 0.75)]
    nr = [eps[max(0, math.ceil(p * len(eps)) - 1)] for p in (0.25, 0.5, 0.75)]
    print(f"{tag}: {len(eps)} qubits; quartiles (linear) {lin[0]:.3f} / {lin[1]:.3f} / {lin[2]:.3f}; "
          f"(nearest rank) {nr[0]:.3f} / {nr[1]:.3f} / {nr[2]:.3f}; min {eps[0]:.3f}, max {eps[-1]:.3f}")
multi = {q: len(v) for q, v in A.items() if len(v) > 1}
print(f"qubits on edges of more than one k = 0 circuit: {len(multi)}; largest spread of their <Z> between circuits "
      f"{max(max(A[q]) - min(A[q]) for q in multi):.3f}")
