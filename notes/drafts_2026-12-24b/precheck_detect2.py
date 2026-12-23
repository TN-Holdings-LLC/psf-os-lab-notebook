"""Pre-check of the second detection night's readings on made-up numbers (never a result).

Workplace Claude, 2026-12-24b; author The Architect. Conditions: notes/drafts_2026-12-24b/README.md (B0 to B3),
committed before this file was written. A statistical model, every parameter written below; no device number is read
(the device record gives only which couplers and qubits exist, for the edge list and the slope across the chip).

Couplers: per edge a true d (k = 0 against k = 16) drawn from the model; each arm measures it with the shot noise of
4 000 shots; arm P adds a planted effect on 12 edges sharing no qubit, and, in the drift scenarios, a shift of every
edge's d (global, or sloping with the edge's mean qubit index). Reading: z = (d_P - d_C) / sqrt(SE_P^2 + SE_C^2);
FLAGGED when z > L, for L = 2, 3, 4.
Readout: per qubit made-up shares P(0|0), P(1|1) and a relaxation time; arm P plants rotations (8 qubits per strength,
rx(0.4), rx(0.8), rx(1.2)) and delays (8 other qubits per strength, 5 000, 10 000, 20 000 dt at 4 ns); the rule of the
first night (share below 0.90 in arm P, not in arm C). Beside: the arms' difference over its SE (> 3).

  python notes/drafts_2026-12-24b/precheck_detect2.py DEVICE_DIR OUT_DIR
"""
import json
import math
import os
import random
import sys

SHOTS = 4000
SEEDS = (20261224, 20261225, 20261226)
LINES = (2.0, 3.0, 4.0)
# --- made-up model parameters (not from any device)
D_BASE = 0.01            # every edge's d is at least this
D_MEAN_EXTRA = 0.03      # plus an exponential extra of this mean
Z0 = 0.95                # <Z> at k = 0 for every qubit of a scanned edge
COUPLER_EFFECTS = (0.0, 0.01, 0.02, 0.04, 0.08)
DRIFTS = (("none", 0.0, False), ("global +0.005", 0.005, False), ("global +0.01", 0.01, False),
          ("global +0.02", 0.02, False), ("slope 0 to +0.02", 0.02, True))
P00 = (0.95, 0.995)      # P(0|0) uniform range
P11 = (0.92, 0.99)       # P(1|1) uniform range
T1_US = (80.0, 250.0)    # relaxation time uniform range, microseconds
ROT = (0.4, 0.8, 1.2)    # rx angles
DELAY_US = (20.0, 40.0, 80.0)   # 5 000, 10 000, 20 000 dt at 4 ns
PER_STRENGTH = 8
LINE_E = 0.90


def edges_and_qubits(dev_dir):
    d = json.load(open(os.path.join(dev_dir, "device.json")))
    bad = {tuple(sorted(e)) for e in d["failed_couplers"]}
    fq = set(d["failed_qubits"])
    edges = sorted({tuple(sorted(e)) for e in d["couplers"]} - bad)
    edges = [e for e in edges if e[0] not in fq and e[1] not in fq]
    qubits = [q for q in range(d["num_qubits"]) if q not in fq]
    return edges, qubits, d["num_qubits"]


def se_z(z):
    return math.sqrt(max(1e-12, 1 - z * z) / SHOTS)


def measure_d(rng, d):
    zk = Z0 - d
    se_q = math.sqrt(se_z(Z0) ** 2 + se_z(zk) ** 2)
    se = math.sqrt(2) * se_q / 2
    return d + rng.gauss(0, se), se


def pick_disjoint(rng, edges, n):
    order = edges[:]
    rng.shuffle(order)
    used, out = set(), []
    for e in order:
        if e[0] in used or e[1] in used:
            continue
        out.append(e)
        used |= set(e)
        if len(out) == n:
            break
    return out


def coupler_run(rng, edges, nq, effect, drift, slope):
    true_d = {e: D_BASE + rng.expovariate(1 / D_MEAN_EXTRA) for e in edges}
    planted = set(pick_disjoint(rng, edges, 12))
    out = {L: dict(det=0, fa=0) for L in LINES}
    for e in edges:
        dc, sc = measure_d(rng, true_d[e])
        shift = drift * ((e[0] + e[1]) / 2 / (nq - 1)) if slope else drift
        dp, sp = measure_d(rng, true_d[e] + shift + (effect if e in planted else 0.0))
        z = (dp - dc) / math.sqrt(sc ** 2 + sp ** 2)
        for L in LINES:
            if z > L:
                out[L]["det" if e in planted else "fa"] += 1
    n_un = len(edges) - len(planted)
    return {str(L): dict(detection=v["det"] / len(planted), false_alarm=v["fa"] / n_un, det=v["det"], fa=v["fa"],
                         planted=len(planted), unplanted=n_un) for L, v in out.items()}


def binom_share(rng, p):
    k = sum(1 for _ in range(SHOTS) if rng.random() < p)
    return k / SHOTS


def readout_run(rng, qubits, zero=False):
    p00 = {q: rng.uniform(*P00) for q in qubits}
    p11 = {q: rng.uniform(*P11) for q in qubits}
    t1 = {q: rng.uniform(*T1_US) for q in qubits}
    order = qubits[:]
    rng.shuffle(order)
    rot = {q: ROT[i // PER_STRENGTH] for i, q in enumerate(order[:3 * PER_STRENGTH])}
    dly = {q: DELAY_US[i // PER_STRENGTH] for i, q in enumerate(order[3 * PER_STRENGTH:6 * PER_STRENGTH])}
    res = {}
    for kind, plant in (("rotation", rot), ("delay", dly)):
        flagged, beside = {}, {}
        for q in qubits:
            base = p00[q] if kind == "rotation" else p11[q]
            if q in plant and not zero:
                if kind == "rotation":
                    s = math.sin(plant[q] / 2) ** 2
                    pp = base - s * (2 * base - 1)
                else:
                    pp = base * math.exp(-plant[q] / t1[q])
            else:
                pp = base
            c = binom_share(rng, base)
            p = binom_share(rng, pp)
            if c < LINE_E:
                continue            # flagged in C: not eligible
            flagged[q] = p < LINE_E
            se = math.sqrt(c * (1 - c) / SHOTS + p * (1 - p) / SHOTS) or 1e-9
            beside[q] = (c - p) / se > 3
        row = {}
        for st in (ROT if kind == "rotation" else DELAY_US):
            qs = [q for q in plant if plant[q] == st and q in flagged]
            row[str(st)] = dict(eligible=len(qs), detected=sum(flagged[q] for q in qs),
                                detected_beside_diff3=sum(beside[q] for q in qs))
        un = [q for q in flagged if q not in rot and q not in dly]
        row["false_alarm"] = dict(eligible=len(un), flagged=sum(flagged[q] for q in un),
                                  flagged_beside_diff3=sum(beside[q] for q in un))
        res[kind] = row
    return res


def mean(xs):
    return sum(xs) / len(xs)


def main(dev_dir, out_dir):
    edges, qubits, nq = edges_and_qubits(dev_dir)
    os.makedirs(out_dir, exist_ok=True)
    rep = dict(note="MADE-UP NUMBERS (a statistical model; never a result)", edges=len(edges), qubits=len(qubits),
               coupler={}, readout={})
    lines = [f"precheck_detect2: MADE-UP NUMBERS, never a result; {len(edges)} edges, {len(qubits)} qubits, "
             f"seeds {SEEDS}"]
    # coupler: strength 0 and the drifts (no plant effect); then the effects without drift
    for name, drift, slope in DRIFTS:
        runs = [coupler_run(random.Random(s), edges, nq, 0.0, drift, slope) for s in SEEDS]
        rep["coupler"][f"strength 0, drift {name}"] = runs
        fa = {L: mean([r[str(L)]["false_alarm"] for r in runs]) for L in LINES}
        lines.append(f"coupler, strength 0, drift {name}: false-flag rate " +
                     ", ".join(f"{L:g} SE {fa[L]:.4f}" for L in LINES))
    for eff in COUPLER_EFFECTS[1:]:
        runs = [coupler_run(random.Random(s + 100), edges, nq, eff, 0.0, False) for s in SEEDS]
        rep["coupler"][f"effect {eff}"] = runs
        det = {L: mean([r[str(L)]["detection"] for r in runs]) for L in LINES}
        fa = {L: mean([r[str(L)]["false_alarm"] for r in runs]) for L in LINES}
        lines.append(f"coupler, effect {eff}: detection " + ", ".join(f"{L:g} SE {det[L]:.3f}" for L in LINES) +
                     "; false alarm " + ", ".join(f"{L:g} SE {fa[L]:.4f}" for L in LINES))
    # readout
    for label, zero in (("strengths of the draft", False), ("strength 0", True)):
        runs = [readout_run(random.Random(s + 200), qubits, zero) for s in SEEDS]
        rep["readout"][label] = runs
        for kind, sts in (("rotation", ROT), ("delay", DELAY_US)):
            parts = []
            for st in sts:
                d = sum(r[kind][str(st)]["detected"] for r in runs)
                n = sum(r[kind][str(st)]["eligible"] for r in runs)
                db = sum(r[kind][str(st)]["detected_beside_diff3"] for r in runs)
                parts.append(f"{st:g}: {d} of {n} (beside, diff > 3 SE: {db})")
            fa = sum(r[kind]["false_alarm"]["flagged"] for r in runs)
            fn = sum(r[kind]["false_alarm"]["eligible"] for r in runs)
            fb = sum(r[kind]["false_alarm"]["flagged_beside_diff3"] for r in runs)
            lines.append(f"readout {kind}, {label}: detected " + "; ".join(parts) +
                         f"; false alarm {fa} of {fn} (beside {fb})")
    # conditions
    s0 = rep["coupler"]["strength 0, drift none"]
    b1 = mean([r["3.0"]["false_alarm"] for r in s0]) <= 0.01
    small = [k for k in rep["coupler"] if k.startswith("strength 0, drift") and
             any(t in k for t in ("none", "+0.005", "+0.01"))]
    small = [k for k in small if "+0.02" not in k]
    rec = None
    for L in LINES:
        if all(mean([r[str(L)]["false_alarm"] for r in rep["coupler"][k]]) <= 0.01 for k in small):
            rec = L
            break
    mono_c = [mean([r["3.0"]["detection"] for r in rep["coupler"][f"effect {e}"]]) for e in COUPLER_EFFECTS[1:]]
    b3_c = all(a <= b for a, b in zip(mono_c, mono_c[1:]))
    b3_r = {}
    for kind, sts in (("rotation", ROT), ("delay", DELAY_US)):
        rates = []
        for st in sts:
            d = sum(r[kind][str(st)]["detected"] for r in rep["readout"]["strengths of the draft"])
            n = sum(r[kind][str(st)]["eligible"] for r in rep["readout"]["strengths of the draft"])
            rates.append(d / n if n else 0.0)
        b3_r[kind] = (rates, all(a <= b for a, b in zip(rates, rates[1:])))
    rep["conditions"] = dict(B1=b1, B2_recommended_line=rec, B3_coupler=(mono_c, b3_c), B3_readout=b3_r)
    lines.append(f"B1 (strength 0, 3 SE false flags <= 1 %): {'PASS' if b1 else 'FAIL'}")
    lines.append(f"B2 (smallest line with false alarms <= 1 % for drifts up to +0.01): "
                 f"{('%g SE' % rec) if rec else 'none: 4 SE and [OWNER]'}")
    lines.append(f"B3 coupler detection at 3 SE over effects {COUPLER_EFFECTS[1:]}: "
                 f"{[round(x, 3) for x in mono_c]} {'PASS' if b3_c else 'FAIL'}")
    for kind, (rates, ok) in b3_r.items():
        lines.append(f"B3 {kind} detection over strengths: {[round(x, 3) for x in rates]} {'PASS' if ok else 'FAIL'}")
    json.dump(rep, open(os.path.join(out_dir, "precheck.json"), "w"), indent=1)
    open(os.path.join(out_dir, "precheck.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
