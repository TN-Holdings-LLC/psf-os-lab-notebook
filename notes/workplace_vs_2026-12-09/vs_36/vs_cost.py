"""VS その36: the cost of a built job, without psf-os.
  python vs_cost.py edge JOB_DIR SPLIT_SCORE_JSON      (item 1)
  python vs_cost.py ff JOB_DIR                         (item 2)
edge: per circuit of JOB_DIR/circuits.qpy the cz count, the distinct cz pairs, the largest cz count on one qubit; over
the job: min / max / sum of cz, the distinct pairs. Seconds: 2.6 + 2.69e-4 x circuits x shots (shots from
manifest.json); the delays' term: per circuit the largest per-qubit sum of delay durations (in dt; a delay in s is
divided by dt), summed over circuits, x dt (manifest "device" "dt") x shots. Retention: r per edge 101-102 and 103-104
= (mean z at k=16 / mean z at k=0)^(1/16) from SQ_B z_by_k; whole circuit L = r^(2 x the largest cz count of a
circuit); one qubit r^(the largest cz count on one qubit).
ff: circuits holding if_else; cz counted with every block of every control-flow op (true and false bodies), and,
beside, with the false bodies left out and with no block."""
import json, os, sys
from qiskit import qpy

def walk(circ, qmap, acc, mode):
    """acc: dict cz, per-qubit cz, pairs, delays per qubit (dt), if_else count; mode: all / true / none"""
    for ins in circ.data:
        op = ins.operation; qs = [qmap[circ.find_bit(q).index] for q in ins.qubits]
        if op.name == "cz":
            acc["cz"] += 1; p = tuple(sorted(qs)); acc["pairs"].add(p)
            for q in qs: acc["perq"][q] = acc["perq"].get(q, 0) + 1
        elif op.name == "delay":
            dur = op.duration if op.unit == "dt" else op.duration / acc["dt"]
            for q in qs: acc["delay"][q] = acc["delay"].get(q, 0) + dur
        elif op.name == "if_else" or getattr(op, "blocks", None):
            if op.name == "if_else": acc["ifelse"] += 1
            blocks = op.blocks if mode == "all" else (op.blocks[:1] if mode == "true" else [])
            for blk in blocks:
                walk(blk, {blk.find_bit(q).index: qs[i] for i, q in enumerate(blk.qubits)}, acc, mode)
        elif op.num_qubits == 2 and op.name not in ("barrier",):
            acc.setdefault("other2q", set()).add(op.name)

def load(job):
    return qpy.load(open(os.path.join(job, "circuits.qpy"), "rb")), json.load(open(os.path.join(job, "manifest.json")))

def acc_of(c, dt, mode="all"):
    acc = dict(cz=0, perq={}, pairs=set(), delay={}, ifelse=0, dt=dt)
    walk(c, {i: i for i in range(c.num_qubits)}, acc, mode)
    return acc

if sys.argv[1] == "edge":
    circs, man = load(sys.argv[2]); dt = man["device"]["dt"]; shots = man["shots"]
    rows = []; allpairs = set(); delay_dt = 0
    for c in circs:
        a = acc_of(c, dt)
        rows.append((c.name, a["cz"], len(a["pairs"]), max(a["perq"].values(), default=0), max(a["delay"].values(), default=0)))
        allpairs |= a["pairs"]; delay_dt += max(a["delay"].values(), default=0)
        if a.get("other2q"): print("  other 2-qubit ops:", a["other2q"])
    for r in rows:
        print(f"  {r[0]}: cz {r[1]}, pairs {r[2]}, largest cz on one qubit {r[3]}, largest per-qubit delay {r[4]:.0f} dt")
    n = len(circs); czs = [r[1] for r in rows]; perq = max(r[3] for r in rows)
    base = 2.6 + 2.69e-4 * n * shots; extra = delay_dt * dt * shots
    print(f"circuits {n}, shots {shots}; cz min {min(czs)}, max {max(czs)}, sum {sum(czs)}; distinct pairs {len(allpairs)}; "
          f"largest cz on one qubit {perq}")
    print(f"seconds 2.6 + 2.69e-4 x {n} x {shots} = {base:.1f}; delays: sum over circuits of the largest per-qubit delay "
          f"{delay_dt:.0f} dt x dt {dt:g} s x {shots} = {extra:.2f} s; with them {base + extra:.1f}")
    sc = json.load(open(sys.argv[3])); rs = []
    for e in ("101-102", "103-104"):
        z = sc["SQ_B"][e]["z_by_k"]; rs.append((sum(z["16"]) / 2 / (sum(z["0"]) / 2)) ** (1 / 16))
    lo, hi = min(rs), max(rs); mx = max(czs)
    print(f"r: low 1 - {1 - lo:.2e}, high 1 - {1 - hi:.2e} (SQ_B 101-102, 103-104, k 0 and 16)")
    print(f"whole circuit (cz {mx}): L = r^{2 * mx} = {lo ** (2 * mx):.3f}..{hi ** (2 * mx):.3f} (2 places "
          f"{lo ** (2 * mx):.2f}..{hi ** (2 * mx):.2f}); one qubit (cz {perq}): r^{perq} = {lo ** perq:.3f}..{hi ** perq:.3f} "
          f"(2 places {lo ** perq:.2f}..{hi ** perq:.2f})")
else:
    circs, man = load(sys.argv[2]); dt = man.get("device", {}).get("dt", 1.0)
    tot = {"all": 0, "true": 0, "none": 0}; withif = []
    for c in circs:
        res = {m: acc_of(c, dt, m) for m in tot}
        for m in tot: tot[m] += res[m]["cz"]
        names = sorted({i.operation.name for i in c.data if getattr(i.operation, "blocks", None)})
        if res["all"]["ifelse"]: withif.append(c.name)
        print(f"  {c.name}: if_else {res['all']['ifelse']}, control-flow ops {names or 'none'}; cz with every block "
              f"{res['all']['cz']}, true bodies only {res['true']['cz']}, no block {res['none']['cz']}")
    print(f"circuits {len(circs)}; with if_else {len(withif)}: {withif}")
    print(f"cz total: every block {tot['all']}; true bodies only {tot['true']}; no block {tot['none']}")
