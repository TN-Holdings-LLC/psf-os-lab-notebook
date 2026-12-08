"""VS その31 item 1: paper 13's numbers recomputed from the records, no TOQB tool or extract_numbers.py code.
  python vs_paper13_numbers.py RESULTS_DIR
<Z> = (n0 - n1) / shots; the clbit of each qubit is read from the circuit's own qpy (measure instructions), and checked
against the run record's list (labels / measured). Binomial SE sqrt((1 - z^2) / shots).
1. DD night DQ2 (prereg/ohm_ruler_dd_night_2026-12-03b.md, R2): per arm A0..A2 and qubit 101..104, <Z> on
   p2d_A{n}_t4_L_s00_mirror with DD (_dd) minus without; mean over the three arms; SE = the three SEs in quadrature / 3
   (each the two arms' binomial SEs in quadrature).
2. Split night SQ-B: per edge, d = mean over its two ends of <Z> at k = 0 minus at k = 16 (b_cz_<a>_<b>_k0 / _k16);
   SE = the two ends' SEs in quadrature / 2, each end's SE the two circuits' in quadrature.
3. Edge scan: d of the 173 edges (as in the return of その30), the five values at ds[int(p x 172)], and two other
   quantile rules beside (numpy's linear, and the nearest rank ceil(p x 173)).
4. Edge scan charge: edges/job/raw_counts.json metrics."""
import gzip, json, math, os, sys
import numpy as np
from qiskit import qpy
R = sys.argv[1]

def job(D):
    man = json.load(open(os.path.join(D, "job", "manifest.json"))); rc = json.load(open(os.path.join(D, "job", "raw_counts.json")))
    name = {c["cell"]: c["name"] for c in man["cells"]}
    return {name[man["pubs"][r["pub"]]["cell"]]: r["counts"] for r in rc["rows"]}, rc

def clbits(D, nm):
    p = os.path.join(D, "runs", nm + ".qpy")
    f = gzip.open(p + ".gz", "rb") if os.path.exists(p + ".gz") else open(p, "rb")
    with f:
        qc = qpy.load(f)[0]
    out = {}
    def walk(data):
        for ins in data:
            if ins.operation.name == "measure":
                out[qc.find_bit(ins.qubits[0]).index] = qc.find_bit(ins.clbits[0]).index
            for b in getattr(ins.operation, "blocks", ()) or ():
                walk(b.data)
    walk(qc.data)
    return out

def z_of(counts, i):
    tot = sum(counts.values())
    n1 = sum(v for k, v in counts.items() if k.replace(" ", "")[-1 - i] == "1")
    z = (tot - 2 * n1) / tot
    return z, math.sqrt(max(0.0, 1 - z * z) / tot)

# 1. DQ2
D = os.path.join(R, "dd-night-2026-12-03b", "dd"); cnt, _ = job(D)
print("1. DD night DQ2 (t = 4 |0> mirror, s00), DD minus no DD")
side = json.load(open(os.path.join(D, "dd_side.json")))["dq"]["DQ2"]["R2"]
for q in (101, 102, 103, 104):
    diffs, ses, cells = [], [], []
    for a in (0, 1, 2):
        vals = []
        for suf in ("_dd", ""):
            nm = f"p2d_A{a}_t4_L_s00_mirror{suf}"
            run = json.load(open(os.path.join(D, "runs", nm + ".json")))
            cb = clbits(D, nm)
            assert run["labels"][cb[q]] == q, "labels disagree with the qpy"
            vals.append(z_of(cnt[nm], cb[q]))
        diffs.append(vals[0][0] - vals[1][0]); ses.append(math.hypot(vals[0][1], vals[1][1]))
        cells.append(f"A{a} {vals[0][0]:.3f} / {vals[1][0]:.3f}")
    m = sum(diffs) / 3; se = math.sqrt(sum(s * s for s in ses)) / 3
    rec = side[str(q)]
    same = abs(round(m, 3) - round(rec["diff"], 3)) < 1e-9 and abs(round(se, 3) - round(rec["se"], 3)) < 1e-9
    print(f"   q{q}: {m:+.3f} (SE {se:.3f}); dd_side.json {rec['diff']:+.3f} ({rec['se']:.3f}) {rec['word']}: "
          f"{'same' if same else 'DIFFERS'}  [with DD / without: " + "; ".join(cells) + "]")

# 2. SQ-B
D = os.path.join(R, "split-2026-12-04", "split"); cnt, _ = job(D)
sc = json.load(open(os.path.join(D, "score.json")))["SQ_B"]
print("2. Split night SQ-B, d over 16 CZ")
for a, b in ((101, 102), (102, 103), (103, 104)):
    z = {}
    for k in (0, 16):
        nm = f"b_cz_{a}_{b}_k{k}"; run = json.load(open(os.path.join(D, "runs", nm + ".json"))); cb = clbits(D, nm)
        for q in (a, b):
            assert run["measured"][cb[q]] == q
            z[(k, q)] = z_of(cnt[nm], cb[q])
    d = (z[(0, a)][0] + z[(0, b)][0]) / 2 - (z[(16, a)][0] + z[(16, b)][0]) / 2
    se = math.sqrt(sum(z[(k, q)][1] ** 2 for k in (0, 16) for q in (a, b))) / 2
    rec = sc[f"{a}-{b}"]
    same = abs(round(d, 3) - round(rec["d"], 3)) < 1e-9 and abs(round(se, 3) - round(rec["se"], 3)) < 1e-9
    print(f"   {a}-{b}: d {d:+.3f} (SE {se:.3f}); ends k=0 {z[(0, a)][0]:+.3f} {z[(0, b)][0]:+.3f}, k=16 "
          f"{z[(16, a)][0]:+.3f} {z[(16, b)][0]:+.3f}; score.json {rec['d']:+.3f} ({rec['se']:.3f}) {rec['word']}: "
          f"{'same' if same else 'DIFFERS'}")

# 3. edge-scan d quantiles
D = os.path.join(R, "edge-scan-2026-12-07", "edges"); cnt, rc = job(D)
z = {}; edges = []
for f in sorted(os.listdir(os.path.join(D, "runs"))):
    if not f.endswith(".json"): continue
    run = json.load(open(os.path.join(D, "runs", f))); nm = f[:-5]
    for i, q in enumerate(run["measured"]):
        z[(run["k"], run["group"], q)] = z_of(cnt[nm], i)
    if run["k"] == 0:
        edges += [(run["group"], tuple(e)) for e in run["edges"]]
ds = sorted((z[(0, g, a)][0] + z[(0, g, b)][0]) / 2 - (z[(16, g, a)][0] + z[(16, g, b)][0]) / 2 for g, (a, b) in edges)
n = len(ds); P = (0, 0.25, 0.5, 0.75, 1)
print(f"3. Edge scan: {n} edges")
print("   ds[int(p x (n - 1))] (numbers.md's rule): " + ", ".join(f"{ds[int(p * (n - 1))]:.3f} (index {int(p * (n - 1))})" for p in P))
print("   numpy linear (beside):                   " + ", ".join(f"{np.quantile(ds, p):.3f}" for p in P))
print("   nearest rank ceil(p x n) (beside):       " + ", ".join(f"{ds[max(1, math.ceil(p * n)) - 1]:.3f}" for p in P))
sj = sorted(r["d"] for r in json.load(open(os.path.join(D, "score.json")))["rows"])
print(f"   score.json d column, same rule: " + ", ".join(f"{sj[int(p * (n - 1))]:.3f}" for p in P) +
      f"; largest |mine - score.json| over the sorted columns {max(abs(x - y) for x, y in zip(ds, sj)):.1e}")

# 4. charge
u = rc.get("metrics", {}).get("usage", {})
print(f"4. Edge scan charge: metrics.usage.qpu_charge_time_seconds {u.get('qpu_charge_time_seconds')} s, status {u.get('status')}, job status {rc.get('status')}")
