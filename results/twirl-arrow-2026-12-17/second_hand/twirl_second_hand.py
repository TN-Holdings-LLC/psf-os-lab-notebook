"""Twirl night 2026-12-17 (form B), second hand: the sent circuits checked, the device's D, the small readout job.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-17)

Written from the declaration (prereg/twirl_arrow_2026-12-17.md) and the instruction only; it does not import
gpu/twirl_arrow.py, gpu/arrow_night.py, gpu/readout_pre.py, gpu/hyp_common.py, gpu/newq_common.py, psf-os or
psf-verify. qiskit is used only to read the QPY files; the circuits are run by the state vector below.
It does not read README.md, run_log.txt, score*.txt, twirl/score*.json or pre/readout.json.

Usage: python twirl_second_hand.py <night folder> <out folder>
"""
import json
import math
import os
import sys

import numpy as np

NIGHT, OUT = sys.argv[1], sys.argv[2]
K = 16
PLACES = ("A", "B")
SEED = 12172026          # this script's own random product states (not the night's seed)

SX = np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]]) / 2
XG = np.array([[0, 1], [1, 0]], complex)
CZ_DIAG = np.array([1, 1, 1, -1], complex)


def load(path):
    with open(path) as f:
        return json.load(f)


def one_qubit(psi, g, q):
    return np.moveaxis(np.tensordot(g, np.moveaxis(psi, q, 0), axes=1), 0, q)


def cz(psi, a, b):
    psi = np.moveaxis(psi, (a, b), (0, 1)).copy()
    psi[1, 1] *= -1
    return np.moveaxis(psi, (0, 1), (a, b))


def run_circuit(qc, start):
    """Own state vector of a compiled circuit on its measured qubits (in measured order). start: (12,)*2 tensor."""
    meas = {qc.find_bit(i.clbits[0]).index: qc.find_bit(i.qubits[0]).index
            for i in qc.data if i.operation.name == "measure"}
    order = [meas[c] for c in sorted(meas)]
    pos = {q: i for i, q in enumerate(order)}
    psi = start.copy()
    ncz = 0
    for ins in qc.data:
        name = ins.operation.name
        if name in ("measure", "barrier", "delay"):
            continue
        qs = [qc.find_bit(q).index for q in ins.qubits]
        if any(q not in pos for q in qs):
            raise ValueError(f"{name} on a qubit outside the measured chain: {qs}")
        qs = [pos[q] for q in qs]
        if name == "cz":
            psi = cz(psi, qs[0], qs[1])
            ncz += 1
        elif name == "rz":
            th = float(ins.operation.params[0])
            psi = one_qubit(psi, np.diag([np.exp(-1j * th / 2), np.exp(1j * th / 2)]), qs[0])
        elif name == "sx":
            psi = one_qubit(psi, SX, qs[0])
        elif name == "x":
            psi = one_qubit(psi, XG, qs[0])
        else:
            raise ValueError(f"gate {name} not handled")
    return psi, order, ncz


def product_state(rng, n):
    psi = np.ones(1, complex)
    for _ in range(n):
        v = rng.normal(size=2) + 1j * rng.normal(size=2)
        psi = np.kron(psi, v / np.linalg.norm(v))
    return psi.reshape([2] * n)


def zero_state(n):
    psi = np.zeros([2] * n, complex)
    psi[(0,) * n] = 1
    return psi


def main():
    os.makedirs(OUT, exist_ok=True)
    from qiskit import qpy
    man = load(os.path.join(NIGHT, "twirl/job/manifest.json"))
    raw = load(os.path.join(NIGHT, "twirl/job/raw_counts.json"))
    cells = {c["cell"]: c["name"] for c in man["cells"]}
    rows = {r["pub"]: r["counts"] for r in raw["rows"]}
    with open(os.path.join(NIGHT, "twirl/job/circuits.qpy"), "rb") as f:
        circs = qpy.load(f)
    assert len(circs) == len(man["pubs"]) == 128

    recs, by = {}, {}
    for pub, pc in enumerate(man["pubs"]):
        name = cells[pc["cell"]]
        run = load(os.path.join(NIGHT, "twirl/runs", f"{name}.json"))
        recs[name] = dict(pub=pub, run=run)
        by[(run["place"], run["k"], run["arm"], run["first"])] = name
    assert len(by) == 128

    rng = np.random.default_rng(SEED)
    starts = [zero_state(12)] + [product_state(rng, 12) for _ in range(3)]
    checks = dict(p_all0_ideal_min=1.0, cz_counts=set(), twirl_vs_plain_min_overlap=1.0, paulis_F_equals_B=True,
                  bit_order_matches_measured=True, plain_pairs_same_across_k=True)
    outs = {}
    for name, r in recs.items():
        qc = circs[r["pub"]]
        res = [run_circuit(qc, s) for s in starts]
        order, ncz = res[0][1], res[0][2]
        checks["cz_counts"].add(ncz)
        if order != r["run"]["measured"]:
            checks["bit_order_matches_measured"] = False
        psi0 = res[0][0]
        checks["p_all0_ideal_min"] = min(checks["p_all0_ideal_min"], float(abs(psi0[(0,) * 12]) ** 2))
        outs[name] = [x[0] for x in res]
    for place in PLACES:
        for k in range(1, K + 1):
            pF, pB = recs[by[(place, k, "twirled", "F")]]["run"]["paulis"], recs[by[(place, k, "twirled", "B")]]["run"]["paulis"]
            checks["paulis_F_equals_B"] &= (pF == pB and pF is not None and len(pF) == 176)
            for first in ("F", "B"):
                a, b = outs[by[(place, k, "plain", first)]], outs[by[(place, k, "twirled", first)]]
                for x, y in zip(a, b):
                    checks["twirl_vs_plain_min_overlap"] = min(checks["twirl_vs_plain_min_overlap"],
                                                               float(abs(np.vdot(x, y))))
                p1 = circs[recs[by[(place, 1, "plain", first)]]["pub"]]
                pk = circs[recs[by[(place, k, "plain", first)]]["pub"]]
                checks["plain_pairs_same_across_k"] &= (len(p1.data) == len(pk.data))
    checks["cz_counts"] = sorted(checks["cz_counts"])

    # ---------- 2. the device's numbers ----------
    def p_all0(name):
        r = recs[name]
        c = rows[r["pub"]]
        return sum(n for bits, n in c.items() if set(bits) == {"0"}) / sum(c.values())

    places = {}
    for place in PLACES:
        arms = {}
        for arm in ("plain", "twirled"):
            pf = [p_all0(by[(place, k, arm, "F")]) for k in range(1, K + 1)]
            pb = [p_all0(by[(place, k, arm, "B")]) for k in range(1, K + 1)]
            d = [a - b for a, b in zip(pf, pb)]
            arms[arm] = dict(PF=pf, PB=pb, d=d, D=float(np.mean(d)), SE=float(np.std(d, ddof=1) / math.sqrt(K)),
                             PF_mean=float(np.mean(pf)), PB_mean=float(np.mean(pb)))
        pl, tw = arms["plain"], arms["twirled"]
        tw1 = "PLAIN D NEGATIVE" if pl["D"] < -2 * pl["SE"] else "PLAIN D NOT NEGATIVE"
        diff = tw["D"] - pl["D"]
        se_diff = math.sqrt(pl["SE"] ** 2 + tw["SE"] ** 2)
        if tw1 != "PLAIN D NEGATIVE":
            tw2 = "NOT READ"
        elif diff > 2 * se_diff and abs(tw["D"]) <= 2 * tw["SE"]:
            tw2 = "TWIRL SHRINKS D TO NEAR 0"
        elif diff > 2 * se_diff and abs(tw["D"]) > 2 * tw["SE"]:
            tw2 = "TWIRL SHRINKS D, NOT TO 0"
        else:
            tw2 = "TWIRL DOES NOT SHRINK D"
        places[place] = dict(arms=arms, diff=diff, SE_diff=se_diff, TW1=tw1, TW2=tw2,
                             chain=man["twirl_arrow"]["chains"][place])

    # ---------- 3. the small readout job ----------
    pman = load(os.path.join(NIGHT, "pre/job/manifest.json"))
    praw = load(os.path.join(NIGHT, "pre/job/raw_counts.json"))
    pcells = {c["cell"]: c["name"] for c in pman["cells"]}
    prow = {r["pub"]: r["counts"] for r in praw["rows"]}
    share = {}
    for pub, pc in enumerate(pman["pubs"]):
        run = load(os.path.join(NIGHT, "pre/runs", f"{pcells[pc['cell']]}.json"))
        want = 0 if run["role"] == "readout0" else 1
        meas = run["measured"]
        tot = sum(prow[pub].values())
        hit = np.zeros(len(meas))
        for bits, n in prow[pub].items():
            L = len(bits)
            hit += n * np.array([int(bits[L - 1 - j]) == want for j in range(len(meas))])
        for j, q in enumerate(meas):
            share.setdefault(str(q), {})[f"p{want}_given_{want}"] = float(hit[j] / tot)
    readout = dict(qubits=len(share),
                   chains={p: {q: share.get(str(q)) for q in places[p]["chain"]} for p in PLACES},
                   below_0_9=sorted((int(q), min(v.values())) for q, v in share.items() if min(v.values()) < 0.9))

    out = dict(checks=checks, places=places, readout=readout, readout_all=share)
    with open(os.path.join(OUT, "twirl_second_hand.json"), "w") as f:
        json.dump(out, f, indent=1)
    L = [f"checks: P(all 0) ideal min {checks['p_all0_ideal_min']:.12f}; CZ per circuit {checks['cz_counts']}; "
         f"twirled vs plain min |overlap| {checks['twirl_vs_plain_min_overlap']:.12f} (|0..0> and 3 random product states); "
         f"paulis F = B {checks['paulis_F_equals_B']}; bit order = measured {checks['bit_order_matches_measured']}"]
    for p, v in places.items():
        L.append(f"place {p} {v['chain']}")
        for arm, a in v["arms"].items():
            L.append(f"  {arm:8s} D {a['D']:+.4f}  SE {a['SE']:.4f}  mean P_F {a['PF_mean']:.4f}  mean P_B {a['PB_mean']:.4f}")
            L.append("           d_k " + " ".join(f"{x:+.3f}" for x in a["d"]))
        L.append(f"  twirled - plain {v['diff']:+.4f}  SE {v['SE_diff']:.4f}")
        L.append(f"  TW-1 {v['TW1']}   TW-2 {v['TW2']}")
    L.append(f"readout (beside): {readout['qubits']} qubits")
    for p in PLACES:
        L.append(f"  {p}: " + "  ".join(f"{q} {v['p0_given_0']:.3f}/{v['p1_given_1']:.3f}" for q, v in readout["chains"][p].items()))
    L.append("  below 0.9: " + ", ".join(f"{q} ({m:.3f})" for q, m in readout["below_0_9"]))
    txt = "\n".join(L)
    with open(os.path.join(OUT, "twirl_second_hand_out.txt"), "w") as f:
        f.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
