"""VS その32 item 2: the wall/echo chain 84..95 read from the job's qpy, and its new end from raw counts.
  python vs_wall_qpy.py WALL_JOB_QPY MY_AVOID_JSON EDGE_SCAN_DIR
For every circuit: the physical qubit pairs of its cz gates (qargs -> circuit.find_bit index, the qpy holds the
transpiled circuit on the device's qubits), the qubits measured, and whether 83 or a listed edge is touched.
Then 94-95 and 95 from the 2026-12-07 scan's raw counts (as vs_q83.py of その30): <Z> = (n0 - n1) / shots,
clbit i = i-th character from the right, clbit i measures measured[i]."""
import json, math, os, sys
from qiskit import qpy
Q, A, E = sys.argv[1:4]
circs = qpy.load(open(Q, "rb"))
avoid = {tuple(sorted(e)) for e in json.load(open(A))["union"]}
want = {(q, q + 1) for q in range(84, 95)}
allpairs = set()
for c in circs:
    pairs, touched, meas = {}, set(), []
    for ins in c.data:
        qs = [c.find_bit(q).index for q in ins.qubits]
        if ins.operation.num_qubits > 0 and ins.operation.name not in ("barrier",):
            touched.update(qs)
        if ins.operation.name == "cz":
            p = tuple(sorted(qs)); pairs[p] = pairs.get(p, 0) + 1
        elif ins.operation.name == "measure":
            meas.append(qs[0])
        elif ins.operation.num_qubits == 2 and ins.operation.name != "barrier":
            print(f"  other 2-qubit gate {ins.operation.name} on {qs}")
    allpairs |= set(pairs)
    print(f"{c.name}: {c.num_qubits} qubits; cz {sum(pairs.values())} on {len(pairs)} pairs "
          f"{sorted(pairs)}; gates touch {min(touched)}..{max(touched)} ({len(touched)} qubits); "
          f"83 touched {83 in touched}; measured {sorted(meas)}; listed pairs used {sorted(set(pairs) & avoid)}")
print(f"all circuits: pairs {len(allpairs)}; equal to 84-85..94-95: {allpairs == want}; "
      f"listed pairs used {sorted(allpairs & avoid)}; missing {sorted(want - allpairs)}; extra {sorted(allpairs - want)}")
D = os.path.join(E, "edges")
man = json.load(open(os.path.join(D, "job", "manifest.json"))); rc = json.load(open(os.path.join(D, "job", "raw_counts.json")))
name = {c["cell"]: c["name"] for c in man["cells"]}
counts = {name[man["pubs"][r["pub"]]["cell"]]: r["counts"] for r in rc["rows"]}
runs = {f[:-5]: json.load(open(os.path.join(D, "runs", f))) for f in os.listdir(os.path.join(D, "runs")) if f.endswith(".json")}
def zq(nm, q):
    r, cnt = runs[nm], counts[nm]; tot = sum(cnt.values()); i = r["measured"].index(q)
    n1 = sum(v for key, v in cnt.items() if key.replace(" ", "")[-1 - i] == "1")
    z = (tot - 2 * n1) / tot
    return z, math.sqrt(max(0.0, 1 - z * z) / tot), i, tot - n1, n1, tot
m = {}
for k in (0, 16):
    nm = [n for n, r in runs.items() if r["k"] == k and [94, 95] in r["edges"]][0]
    vals = [zq(nm, q) for q in (94, 95)]
    for q, (z, se, i, n0, n1, tot) in zip((94, 95), vals):
        print(f"94-95 k={k:2d} ({nm}): q{q} clbit {i}: 0 in {n0}, 1 in {n1} of {tot}: <Z> {z:+.3f} (SE {se:.3f})")
    m[k] = vals
d = (m[0][0][0] + m[0][1][0]) / 2 - (m[16][0][0] + m[16][1][0]) / 2
sed = math.sqrt(sum(m[k][j][1] ** 2 for k in (0, 16) for j in (0, 1))) / 2
print(f"94-95: d {d:+.3f} (SE {sed:.3f})")
print("q95 at k=0 in every circuit that measures it: " + "; ".join(
    f"{n} {zq(n, 95)[0]:+.3f}" for n, r in sorted(runs.items()) if r["k"] == 0 and 95 in r["measured"]))
per = json.load(open(A))["per_edge"]
for i, p in enumerate(per):
    if tuple(p["edge"]) in {(94, 95), (95, 96), (83, 84), (84, 85)}:
        print(f"  rank by d among {len(per)}: {p['edge'][0]}-{p['edge'][1]} rank {i + 1}, d {p['d']:+.3f}")
