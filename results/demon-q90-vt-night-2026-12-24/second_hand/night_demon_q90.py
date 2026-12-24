"""Demon night with the qubit-90 part, 2026-12-24 (prereg/demon_q90_night_2026-12-24.md, f3a82054), second hand.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-24)

Own code only: none of the notebook's gpu/, tools/, reproduce.py is run or imported. qiskit reads the QPY files only.
The qubit-90 part's noise-free values come from night_echo.py (own state vector on chain 84..95, from the echo night).
Usage:
  python night_demon_q90.py compute <night folder> <notebook clone> <out folder>   # reads no score of the record
  python night_demon_q90.py compare <night folder> <notebook clone> <out folder>   # the last step
"""
import hashlib
import io
import json
import math
import os
import sys
from itertools import permutations

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402
import night_echo as E  # noqa: E402

PHI = math.pi
CHAIN90 = list(range(84, 96))
THETAS = {"th1o4": 0.25, "th1o2": 0.5, "th3o4": 0.75, "th1o1": 1.0}
EPS = {"1o16": 1 / 16, "1o8": 1 / 8, "1o4": 1 / 4}
SX = np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]]) / 2
XM = np.array([[0, 1], [1, 0]], complex)


def as_list(v):
    return json.loads(v) if isinstance(v, str) else v


def ek(e):
    return f"{min(e)}-{max(e)}"


# ---------- placement (the declaration's rule) ----------

def edges_of(avoid):
    out = set()
    for x in avoid["edges"]:
        e = x["edge"] if isinstance(x, dict) else x
        a, b = (map(int, e.split("-")) if isinstance(e, str) else e)
        out.add(frozenset((a, b)))
    return out


def place(dev, readout, avoids, not_on):
    failed_c = {frozenset(c) for c in dev["failed_couplers"]}
    failed_q = set(dev["failed_qubits"])
    work = {frozenset(c) for c in dev["couplers"]} - failed_c
    nbr = {}
    for e in work:
        a, b = tuple(e)
        nbr.setdefault(a, set()).add(b)
        nbr.setdefault(b, set()).add(a)
    triples = sorted((b, a, c) for a in nbr for b in nbr[a] for c in nbr[a]
                     if b != c and not ({a, b, c} & failed_q))
    steps = [len(triples)]
    low = set(readout["low_qubits"])
    measured = {int(q) for q in readout["qubits"]}
    t = [x for x in triples if not (set(x) & low) and set(x) <= measured]
    steps.append(len(t))
    av = set().union(*avoids)
    t = [x for x in t if frozenset((x[0], x[1])) not in av and frozenset((x[1], x[2])) not in av]
    steps.append(len(t))
    t = [x for x in t if not (set(x) & set(not_on))]
    steps.append(len(t))
    return dict(counts=steps, first=list(t[0]) if t else None, next=[list(x) for x in t[1:4]], avoid_edges=len(av))


# ---------- the demon circuits ----------

def demon_sim(qc, roles):
    """Exact distribution over keys "C A B" of the compiled circuit: own state vector with branching at the mid-circuit
    measurement and the if_else applied on its branch."""
    qs = [roles["B"], roles["A"], roles["C"]]
    idx = {q: i for i, q in enumerate(qs)}
    psi = np.zeros((2, 2, 2), complex)
    psi[0, 0, 0] = 1
    branches = [(psi, {})]

    def a1(p, m, i):
        return np.moveaxis(np.tensordot(m, np.moveaxis(p, i, 0), axes=1), 0, i)

    def gate(p, name, param, qq):
        if name == "rz":
            return a1(p, np.diag([np.exp(-1j * param / 2), np.exp(1j * param / 2)]), idx[qq[0]])
        if name == "sx":
            return a1(p, SX, idx[qq[0]])
        if name == "x":
            return a1(p, XM, idx[qq[0]])
        if name == "cz":
            p = p.copy()
            sl = [slice(None)] * 3
            sl[idx[qq[0]]], sl[idx[qq[1]]] = 1, 1
            p[tuple(sl)] *= -1
            return p
        raise ValueError(name)

    final = {}
    for ins in qc.data:
        op = ins.operation
        qq = [qc.find_bit(q).index for q in ins.qubits]
        if any(q not in idx for q in qq):
            raise ValueError(f"{op.name} on {qq}")
        if op.name == "barrier":
            continue
        if op.name == "measure":
            cb = qc.find_bit(ins.clbits[0]).index
            nb_ = []
            for p, bits in branches:
                for v in (0, 1):
                    sl = [slice(None)] * 3
                    sl[idx[qq[0]]] = 1 - v
                    p2 = p.copy()
                    p2[tuple(sl)] = 0
                    if np.vdot(p2, p2).real > 1e-15:
                        nb_.append((p2, {**bits, cb: v}))
            branches = nb_
            continue
        if op.name == "if_else":
            cond = op.condition
            cb, val = qc.find_bit(cond[0]).index, int(cond[1])
            body = op.blocks[0]
            outer = qq
            nb_ = []
            for p, bits in branches:
                if bits[cb] == val:
                    for bi in body.data:
                        bq = [outer[body.find_bit(q).index] for q in bi.qubits]
                        p = gate(p, bi.operation.name, float(bi.operation.params[0]) if bi.operation.params else None, bq)
                nb_.append((p, bits))
            branches = nb_
            continue
        branches = [(gate(p, op.name, float(op.params[0]) if op.params else None, qq), bits) for p, bits in branches]
    for p, bits in branches:
        k = f"{bits[2]}{bits[1]}{bits[0]}"
        final[k] = final.get(k, 0.0) + float(np.vdot(p, p).real)
    return final


def demon_logical(theta, ff):
    """The declaration's form, own gates: rx(theta) on A, CNOT A -> B, B measured, (FF: x on A if B = 1),
    controlled ry(phi) from A on C, A and C measured. Keys "C A B"."""
    ca, sa = math.cos(theta / 2), math.sin(theta / 2)
    out = {}
    for b in (0, 1):
        amp_b = ca if b == 0 else sa                  # A = b after the CNOT copy; B reads b
        a = b ^ (1 if (ff and b == 1) else 0)
        # C: ry(phi) when A = 1
        pc = [1.0, 0.0] if a == 0 else [math.cos(PHI / 2) ** 2, math.sin(PHI / 2) ** 2]
        for c in (0, 1):
            k = f"{c}{a}{b}"
            out[k] = out.get(k, 0.0) + amp_b ** 2 * pc[c]
    return out


def demon_values(dist):
    p = lambda f: sum(v for k, v in dist.items() if f(k))
    pb1 = p(lambda k: k[2] == "1")
    return dict(p_b1=pb1, p_a0_after=p(lambda k: k[1] == "0"), p_c0=p(lambda k: k[0] == "0"),
                ceiling_without_dropping=1 - pb1 * math.sin(PHI / 2) ** 2)


def h2(p):
    return 0.0 if p in (0, 1) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def compute(night, nb, out_dir):
    from qiskit import qpy
    out, L = {}, []
    dev = C.load(os.path.join(night, "fetch_in/ibm_fez/dev/device.json"))
    readout = C.load(os.path.join(nb, "results/echo-night-2026-12-21/pre/readout.json"))
    avoids = [edges_of(C.load(os.path.join(nb, f))) for f in
              ("results/edge-repeat-F-2026-12-12/edges/avoid_edges.json", "results/avoid-pays-2026-12-18/avoid_edges_e.json")]
    q90_chain = C.load(os.path.join(night, "q90/runs/q90_t1_rz_e0.json"))["chain"]
    pl = place(dev, readout, avoids, q90_chain)
    dev21 = C.load(os.path.join(nb, "results/echo-night-2026-12-21/fetch_in/ibm_fez/dev/device.json"))
    pl21 = place(dev21, readout, avoids, list(range(84, 96)))
    out.update(placement=pl, placement_on_2026_12_21_record=pl21)
    L.append(f"placement on the night's record: {pl['counts'][0]} listed, {pl['counts'][1]} after the readout step, "
             f"{pl['counts'][2]} after the avoid lists ({pl['avoid_edges']} edges), {pl['counts'][3]} after the qubit-90 chain; "
             f"(B, A, C) = {pl['first']}; next {pl['next']}")
    L.append(f"  the same rule on the 2026-12-21 record: counts {pl21['counts']}, first {pl21['first']}, next {pl21['next']} "
             f"(the declaration: 472, 414, 226, 190; 2, 3, 4; (2, 3, 16), (3, 4, 5), (3, 16, 23))")
    L.append(f"  failed qubits on the night's record {dev['failed_qubits']}, on 2026-12-21 {dev21['failed_qubits']}")

    # the joined job, split by its own manifest
    man = C.load(os.path.join(night, "ride/job/manifest.json"))
    raw = C.load(os.path.join(night, "ride/job/raw_counts.json"))
    cells = {c["cell"]: c["name"] for c in man["cells"]}
    rows = {r["pub"]: r["counts"] for r in raw["rows"]}
    with open(os.path.join(night, "ride/job/circuits.qpy"), "rb") as f:
        ride_qc = qpy.load(f)
    names = [cells[p["cell"]] for p in man["pubs"]]
    counts = {names[i]: {k.replace(" ", ""): v for k, v in rows[i].items()} for i in range(len(names))}
    split = dict(demon=[n for n in names if n.startswith("demon_")], q90=[n for n in names if n.startswith("q90_")])
    out["split"] = {k: dict(names=v, pubs=[names.index(n) for n in v]) for k, v in split.items()}
    out["counts_split"] = counts
    L.append("")
    L.append(f"joined job: {len(names)} circuits x {man['shots']} shots; demon {len(split['demon'])} (pubs "
             f"{out['split']['demon']['pubs'][0]}..{out['split']['demon']['pubs'][-1]}), q90 {len(split['q90'])}")

    # each part's circuits: runs/<part>, ride/runs and the joined job's circuit are the same
    same = {}
    for i, n in enumerate(names):
        part = "demon" if n.startswith("demon_") else "q90"
        b1 = open(os.path.join(night, part, "runs", n + ".qpy"), "rb").read()
        b2 = open(os.path.join(night, "ride/runs", n + ".qpy"), "rb").read()
        g = lambda qc: [(x.operation.name, [str(p) for p in x.operation.params], [qc.find_bit(q).index for q in x.qubits],
                         [qc.find_bit(c).index for c in x.clbits]) for x in qc.data]
        same[n] = dict(part_vs_ride_bytes=b1 == b2, part_vs_job_gates=g(qpy.load(io.BytesIO(b1))[0]) == g(ride_qc[i]),
                       sha=hashlib.sha256(b1).hexdigest())
    out["same_circuits"] = same
    L.append(f"  <part>/runs = ride/runs (bytes): {sum(v['part_vs_ride_bytes'] for v in same.values())} of {len(same)}; "
             f"= the joined job's circuit (gates): {sum(v['part_vs_job_gates'] for v in same.values())} of {len(same)}")

    # ---------- the demon part ----------
    dans = C.load(os.path.join(night, "demon/answers.json"))
    dres, worst_c, worst_l, worst_a = {}, 0.0, 0.0, 0.0
    L.append("")
    for n in split["demon"]:
        run = C.load(os.path.join(night, "demon/runs", n + ".json"))
        qc = ride_qc[names.index(n)]
        th = THETAS[n.split("_")[1]] * math.pi
        ff = n.endswith("_ff")
        roles = run["roles"]
        used = sorted({qc.find_bit(q).index for x in qc.data for q in x.qubits})
        czs = [sorted(qc.find_bit(q).index for q in x.qubits) for x in qc.data if x.operation.name == "cz"]
        n_if = sum(x.operation.name == "if_else" for x in qc.data)
        gateset = {x.operation.name for x in qc.data} <= {"rz", "sx", "x", "cz", "measure", "barrier", "if_else"}
        av_all = set().union(*avoids)
        work = {frozenset(c) for c in dev["couplers"]} - {frozenset(c) for c in dev["failed_couplers"]}
        meas = {qc.find_bit(x.clbits[0]).index: qc.find_bit(x.qubits[0]).index for x in qc.data if x.operation.name == "measure"}
        d_comp = demon_sim(qc, roles)
        d_log = demon_logical(th, ff)
        keys = set(d_comp) | set(d_log)
        worst_l = max(worst_l, max(abs(d_comp.get(k, 0) - d_log.get(k, 0)) for k in keys))
        v = demon_values(d_comp)
        v["p_a0_before"] = math.cos(th / 2) ** 2
        for k in ("p_b1", "p_a0_before", "p_a0_after", "p_c0", "ceiling_without_dropping"):
            worst_a = max(worst_a, abs(v[k] - dans[n][k]))
        chk = dict(qubits=used, three=used == sorted(run["chain"]), cz=len(czs), cz3=len(czs) == 3,
                   if_else=n_if, ff_only=(n_if == 1) == ff, gateset=gateset,
                   cz_on_working=all(frozenset(e) in work for e in czs), cz_not_avoided=not any(frozenset(e) in av_all for e in czs),
                   bits=meas == {0: roles["B"], 1: roles["A"], 2: roles["C"]})
        cnt = counts[n]
        N = sum(cnt.values())
        dev_v = demon_values({k: c / N for k, c in cnt.items()})
        dres[n] = dict(theta_over_pi=THETAS[n.split("_")[1]], ff=ff, roles=roles, check=chk, exact=v, exact_logical=d_log,
                       device=dev_v, shots=N)
    out["demon"] = dres
    allok = all(all(v for k, v in d["check"].items() if isinstance(v, bool)) for d in dres.values())
    roles0 = dres[split["demon"][0]]["roles"]
    same_pl = [roles0["B"], roles0["A"], roles0["C"]] == pl["first"] and all(d["roles"] == roles0 for d in dres.values())
    L.append(f"demon circuits: every check {allok} (3 qubits, 3 CZ, if_else in FF only, gate set, CZ on working couplers "
             f"off both avoid lists, c[0] = B, c[1] = A, c[2] = C)")
    L.append(f"  the circuits' roles B, A, C = {roles0['B']}, {roles0['A']}, {roles0['C']}; same as the rule's triple: {same_pl}; "
             f"same as 2, 3, 4: {pl['first'] == [2, 3, 4]}")
    L.append(f"  compiled circuit vs own logical form, max |diff| over the 8 key distributions {worst_l:.1e}; "
             f"vs demon/answers.json {worst_a:.1e}")
    out["demon_checks"] = dict(all_ok=allok, same_as_rule=same_pl, compiled_vs_logical=worst_l, vs_answers=worst_a)

    # DQ-1
    dq = {}
    L.append("DQ-1   theta/pi  P(C=0) FF   P(B=1) rec   ceiling   diff / SE      word        | A order before -> after, h(P(B=1)) rec / FF")
    for t, tv in THETAS.items():
        ff, rec = dres[f"demon_{t}_ff"], dres[f"demon_{t}_rec"]
        pc, nN = ff["device"]["p_c0"], ff["shots"]
        pb, mM = rec["device"]["p_b1"], rec["shots"]
        s4 = math.sin(PHI / 2) ** 4
        ceil = 1 - pb * math.sin(PHI / 2) ** 2
        se = math.sqrt(pc * (1 - pc) / nN + s4 * pb * (1 - pb) / mM)
        word = "BEYOND THE CEILING" if pc - ceil > 2 * se else "NOT BEYOND"
        dq[t] = dict(theta_over_pi=tv, p_c0_ff=pc, p_b1_rec=pb, ceiling=ceil, se=se, diff=pc - ceil, word=word,
                     a_order_before=ff["exact"]["p_a0_before"], a_order_after=ff["device"]["p_a0_after"],
                     h_rec=h2(pb), h_ff=h2(ff["device"]["p_b1"]), p_b1_ff=ff["device"]["p_b1"])
        L.append(f"       {tv:<8}  {pc:.4f}      {pb:.4f}       {ceil:.4f}    {pc - ceil:+.4f}/{se:.4f}  {word:18s} | "
                 f"{dq[t]['a_order_before']:.4f} -> {dq[t]['a_order_after']:.4f}, {h2(pb):.4f} / {dq[t]['h_ff']:.4f}")
    out["DQ1"] = dq

    # ---------- the qubit-90 part ----------
    qans = C.load(os.path.join(night, "q90/answers.json"))
    qres = {}
    worst_ans, worst_sign, pair_ok = 0.0, 0.0, {}
    for n in split["q90"]:
        run = C.load(os.path.join(night, "q90/runs", n + ".json"))
        qc = ride_qc[names.index(n)]
        op = E.ops(qc)
        p, z = E.sim_ops(op)
        worst_ans = max([worst_ans, abs(p - qans[n]["p_all_zero"])] + [abs(a - b) for a, b in zip(z, qans[n]["z"])])
        cnt = counts[n]
        N = sum(cnt.values())
        used = sorted({qc.find_bit(q).index for x in qc.data for q in x.qubits})
        qres[n] = dict(exact_p=p, exact_z=z, device_p=cnt.get("0" * 12, 0) / N, shots=N, inserted_on=run["inserted_on"],
                       eps_over_pi=run["eps_over_pi"], chain_ok=run["chain"] == CHAIN90 and run["measured"] == CHAIN90 and used == CHAIN90,
                       measured_order_ok=C.measure_order(qc) == CHAIN90, cz=sum(x[0] == "cz" for x in op))
    for site in (89, 90, 91):
        for e in EPS:
            a, b = qres[f"q90_t1_rz_q{site}_p{e}"], qres[f"q90_t1_rz_q{site}_m{e}"]
            worst_sign = max(worst_sign, abs(a["exact_p"] - b["exact_p"]))
            qa, qb = ride_qc[names.index(f"q90_t1_rz_q{site}_p{e}")], ride_qc[names.index(f"q90_t1_rz_q{site}_m{e}")]
            diffs = [(i, x.operation.name, [qa.find_bit(q).index for q in x.qubits], [float(p) for p in x.operation.params],
                      [float(p) for p in y.operation.params])
                     for i, (x, y) in enumerate(zip(qa.data, qb.data))
                     if (x.operation.name, [str(p) for p in x.operation.params], [qa.find_bit(q).index for q in x.qubits])
                     != (y.operation.name, [str(p) for p in y.operation.params], [qb.find_bit(q).index for q in y.qubits])]
            ok = (len(qa.data) == len(qb.data) and len(diffs) == 1 and diffs[0][1] == "rz" and diffs[0][2] == [site]
                  and abs(diffs[0][3][0] - EPS[e] * math.pi) < 1e-12 and abs(diffs[0][4][0] + EPS[e] * math.pi) < 1e-12)
            pair_ok[f"q{site}_{e}"] = dict(ok=ok, diffs=diffs)
    e0 = qres["q90_t1_rz_e0"]
    grid = sorted((-1 if q["inserted_on"] is None else q["inserted_on"], q["eps_over_pi"]) for q in qres.values())
    want = sorted([(-1, 0.0)] + [(s, sg * v) for s in (89, 90, 91) for v in EPS.values() for sg in (1, -1)])
    out["q90_checks"] = dict(grid_ok=grid == want,
                             chain_ok=all(q["chain_ok"] and q["measured_order_ok"] for q in qres.values()),
                             cz=sorted({q["cz"] for q in qres.values()}), pairs=pair_ok,
                             exact_vs_answers=worst_ans, exact_plus_minus=worst_sign, exact_e0=e0["exact_p"])
    L.append("")
    L.append(f"q90 circuits: 19 on chain 84..95, all 12 measured in order: {out['q90_checks']['chain_ok']}; "
             f"grid (89, 90, 91 x +-pi/16, +-pi/8, +-pi/4, and eps = 0): {out['q90_checks']['grid_ok']}; CZ {out['q90_checks']['cz']}")
    L.append(f"  +eps and -eps differ only in the inserted rz (+eps pi vs -eps pi, on the inserted qubit): "
             f"{sum(v['ok'] for v in pair_ok.values())} of {len(pair_ok)}")
    L.append(f"  noise-free (own state vector): P(all 0 | eps = 0) = {e0['exact_p']:.15f}; max |P(+eps) - P(-eps)| "
             f"{worst_sign:.1e}; vs q90/answers.json, max |diff| (P and <Z>) {worst_ans:.1e}")
    qr = {}
    L.append("QR-1  place |eps|/pi   P(+)     P(-)      D        SE      word")
    for site in (89, 90, 91):
        for e, v in EPS.items():
            a, b = qres[f"q90_t1_rz_q{site}_p{e}"], qres[f"q90_t1_rz_q{site}_m{e}"]
            pa, pb_ = a["device_p"], b["device_p"]
            d = pa - pb_
            se = math.sqrt(pa * (1 - pa) / a["shots"] + pb_ * (1 - pb_) / b["shots"])
            word = "+ SIGN" if d > 2 * se else "- SIGN" if d < -2 * se else "NO SIGN SEEN"
            qr[f"q{site}_{e}"] = dict(place=site, eps_over_pi=v, p_plus=pa, p_minus=pb_, D=d, se=se, word=word)
            L.append(f"      {site}   1/{round(1 / v):<5d}  {pa:.4f}   {pb_:.4f}   {d:+.4f}  {se:.4f}  {word}")
    means = {}
    for site in (89, 90, 91):
        cs = [qr[f"q{site}_{e}"] for e in EPS]
        means[str(site)] = dict(mean_D=sum(c["D"] for c in cs) / 3, se=math.sqrt(sum(c["se"] ** 2 for c in cs)) / 3)
    R = {n: q["device_p"] / e0["device_p"] for n, q in qres.items()}
    out.update(q90=qres, QR1=qr, q90_mean_D=means, q90_R=R)
    L.append("  beside, mean D over the three |eps| (SE): " + ", ".join(f"{s} {m['mean_D']:+.4f} ({m['se']:.4f})" for s, m in means.items()))
    L.append(f"  beside, P(all 0 | eps = 0) on the device {e0['device_p']:.4f}; R = P / P(eps = 0): "
             + ", ".join(f"{n[7:]} {r:.4f}" for n, r in R.items() if n != "q90_t1_rz_e0"))

    # the small readout job
    pre = C.readout_shares(night)
    qs = sorted(set(pl["first"] or []) | set(roles0.values()) | set(CHAIN90))
    out["pre_shares"] = {str(q): pre[str(q)] for q in qs}
    L.append("")
    L.append(f"small readout job (pre/): {len(pre)} qubits; below 0.9: {C.below(pre, 0.9)}")
    L.append("  demon qubits " + ", ".join(f"{q} {pre[str(q)]['p0_given_0']:.4f}/{pre[str(q)]['p1_given_1']:.4f}" for q in (roles0['B'], roles0['A'], roles0['C'])))
    L.append("  chain 84..95 " + ", ".join(f"{q} {pre[str(q)]['p0_given_0']:.4f}/{pre[str(q)]['p1_given_1']:.4f}" for q in CHAIN90))
    print(C.write_out(out_dir, ("demon_q90_second_hand.json", "demon_q90_second_hand_out.txt"), out, L))


def compare(night, nb, out_dir):
    """Own numbers against the record's scores, placement and unride (opened only here)."""
    m = C.load(os.path.join(out_dir, "demon_q90_second_hand.json"))
    base, count = C.Compare(), {}

    def note(key, a, b):
        count[key] = count.get(key, 0) + 1
        base.note(key, a, b)
    words, lists = [], []
    # DQ-1
    ds = {round(r["theta_over_pi"], 4): r for r in C.load(os.path.join(night, "demon/score.json"))}
    for t, v in m["DQ1"].items():
        r = ds[round(v["theta_over_pi"], 4)]
        note("DQ-1 P(C=0) FF", v["p_c0_ff"], r["p_c0_ff"])
        note("DQ-1 ceiling", v["ceiling"], r["ceiling"])
        note("DQ-1 SE", v["se"], r["se"])
        note("beside: A order after (FF)", v["a_order_after"], r["p_a0_after_ff"])
        note("beside: A order before (exact)", v["a_order_before"], r["p_a0_before_exact"])
        note("beside: record entropy (record-only arm)", v["h_rec"], r["record_entropy_bits"])
        for arm in ("ff", "rec"):
            mine = m["demon"][f"demon_{t}_{arm}"]["exact"]
            for k, x in r["exact"][arm].items():
                note("exact demon values", mine[k], x)
        words.append(["DQ-1", t, v["word"], r["word"], v["word"] == r["word"]])
    # QR-1
    qs = C.load(os.path.join(night, "q90/score.json"))
    for r in qs["rows"]:
        e = {0.0625: "1o16", 0.125: "1o8", 0.25: "1o4"}[r["eps_over_pi"]]
        v = m["QR1"][f"q{r['place']}_{e}"]
        for k, x in (("p_plus", r["p_plus"]), ("p_minus", r["p_minus"]), ("D", r["D"]), ("se", r["se"])):
            note(f"QR-1 {k}", v[k], x)
        note("beside: R", m["q90_R"][f"q90_t1_rz_q{r['place']}_p{e}"], r["R_plus"])
        note("beside: R", m["q90_R"][f"q90_t1_rz_q{r['place']}_m{e}"], r["R_minus"])
        words.append(["QR-1", f"q{r['place']} |eps| {r['eps_over_pi']} pi", v["word"], r["word"], v["word"] == r["word"]])
    bm = qs["beside_mean_D"]
    for site, v in m["q90_mean_D"].items():
        rr = bm[site] if isinstance(bm, dict) and site in bm else next(x for x in bm if str(x.get("place")) == site)
        note("beside: mean D", v["mean_D"], rr["mean_D"] if "mean_D" in rr else rr["D"])
        note("beside: mean D SE", v["se"], rr.get("mean_D_se", rr.get("se")))
    note("beside: P(all 0 | eps = 0)", m["q90"]["q90_t1_rz_e0"]["device_p"], qs["p_all_zero_eps0"])
    p0 = m["q90"]["q90_t1_rz_e0"]["device_p"]
    note("beside: SE of P(all 0 | eps = 0)", math.sqrt(p0 * (1 - p0) / m["q90"]["q90_t1_rz_e0"]["shots"]), qs["se_eps0"])
    # placement
    pl = C.load(os.path.join(night, "demon/placement.json"))
    lists.append(["placement (B, A, C)", m["placement"]["first"], [pl["roles"]["B"], pl["roles"]["A"], pl["roles"]["C"]],
                  m["placement"]["first"] == [pl["roles"]["B"], pl["roles"]["A"], pl["roles"]["C"]]])
    lists.append(["placement counts after each step", m["placement"]["counts"], [x["triples"] for x in pl["steps"]],
                  m["placement"]["counts"] == [x["triples"] for x in pl["steps"]]])
    lists.append(["placement next three", m["placement"]["next"], pl["next_left"], m["placement"]["next"] == pl["next_left"]])
    lists.append(["avoided edges (count)", m["placement"]["avoid_edges"], len(pl["avoided_edges"]),
                  m["placement"]["avoid_edges"] == len(pl["avoided_edges"])])
    # the unride
    for part in ("demon", "q90"):
        rc = C.load(os.path.join(night, part, "job/raw_counts.json"))
        pm = C.load(os.path.join(night, part, "job/manifest.json"))
        cells = {c["cell"]: c["name"] for c in pm["cells"]}
        names = [cells[p["cell"]] for p in pm["pubs"]]
        rows = {r["pub"]: r["counts"] for r in rc["rows"]}
        same = all({k.replace(" ", ""): v for k, v in rows[i].items()} == m["counts_split"][n] for i, n in enumerate(names))
        exact_keys = all(rows[i] == m["counts_split"][n] for i, n in enumerate(names))
        lists.append([f"unride {part}/job/raw_counts.json vs own split", len(names), len(rc["rows"]), same])
        lists.append([f"  same keys as written (no spaces to strip)", exact_keys, True, exact_keys])
    # the small readout job
    pre = C.load(os.path.join(night, "pre/readout.json"))
    mine_pre = C.readout_shares(night)
    for q, r in pre["qubits"].items():
        for k in ("p0_given_0", "p1_given_1"):
            note("small readout job shares", mine_pre[q][k], r[k])
    lists.append(["small job below 0.9", C.below(mine_pre, 0.9), sorted(pre["low_qubits"]), C.below(mine_pre, 0.9) == sorted(pre["low_qubits"])])
    import re
    for f in ("beside.txt", "beside_q90.txt"):
        for q, a, b in re.findall(r"(\d+) ([01]\.\d{3})/([01]\.\d{3})", open(os.path.join(night, f)).read()):
            note("beside.txt / beside_q90.txt (3 places)", round(mine_pre[q]["p0_given_0"], 3), float(a))
            note("beside.txt / beside_q90.txt (3 places)", round(mine_pre[q]["p1_given_1"], 3), float(b))
    L = [f"{k}: {count[k]} values, largest difference {base.diff[k]:.1e}" for k in count]
    wd = [w for w in words if not w[4]]
    L.append(f"words: {len(words) - len(wd)} of {len(words)} the same; different: {wd or 'none'}")
    L += [f"  {w[0]} {w[1]}: mine {w[2]}, record {w[3]}" for w in words]
    ld = [x for x in lists if not x[3]]
    L.append(f"placement and lists: {len(lists) - len(ld)} of {len(lists)} the same; different: {ld or 'none'}")
    L += [f"  {x[0]}: mine {x[1]}, record {x[2]}" for x in lists]
    print(C.write_out(out_dir, ("compare.json", "compare_out.txt"), dict(diff=base.diff, count=count, words=words, lists=lists), L))


if __name__ == "__main__":
    {"compute": compute, "compare": compare}[sys.argv[1]](*sys.argv[2:5])
