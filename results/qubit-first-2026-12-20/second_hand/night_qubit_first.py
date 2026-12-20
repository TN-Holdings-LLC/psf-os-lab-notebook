"""G and Q night 2026-12-20 (prereg/qubit_first_2026-12-20.md), second hand, on second_hand_common.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-20)

Own code only: none of gpu/, proto/avoid-qubit-first/, psf-os, psf-verify. qiskit only reads the QPY files; the
noise-free runs are own state vectors (night_wall.simulate_compiled). The chain search is night_avoid_repeat.path_scan,
the code that gave the 2026-12-14 night's six chains and the 2026-12-18 stop.

Usage:
  python night_qubit_first.py compute <notebook> <out folder>   # reads no score, readout.json, placement or build.txt
  python night_qubit_first.py compare <notebook> <out folder>   # the last step: reads them and compares
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402
from night_avoid_repeat import ek, as_list, graph, path_scan  # noqa: E402
from night_wall import simulate_compiled  # noqa: E402

NIGHT = "results/qubit-first-2026-12-20"
LINE = 0.90


def chains(adj, banned_edges, want=3):
    used, out = set(), []
    for _ in range(want):
        ch = path_scan(adj, set(banned_edges), used)
        if ch is None:
            break
        out.append(ch)
        used |= set(ch)
    return out


def nightly_sets(nb):
    s07 = C.load(os.path.join(nb, "results/edge-scan-2026-12-07/avoid_edges.json"))["low_qubits"]
    s12 = C.load(os.path.join(nb, "results/edge-repeat-F-2026-12-12/edges/avoid_edges.json"))["low_qubits"]
    s14 = C.below(C.readout_shares(os.path.join(nb, "results/avoid-pays-2026-12-14")), LINE)  # own rule (e)
    return {"2026-12-07 c": sorted(s07), "2026-12-12 c": sorted(s12), "2026-12-14 e": s14}


def compute(nb, out_dir):
    night = os.path.join(nb, NIGHT)
    out, lines = {}, []
    dev = C.load(os.path.join(night, "fetch_in", "ibm_fez", "dev", "device.json"))
    adj = graph(dev)

    # 1. lists and chains
    g_list = {ek(*e["edge"].split("-")) for e in
              C.load(os.path.join(nb, "results/avoid-pays-2026-12-14/avoid_edges_e.json"))["edges"]}
    sets = nightly_sets(nb)
    count = {}
    for v in sets.values():
        for q in v:
            count[q] = count.get(q, 0) + 1
    q_low = sorted(q for q, k in count.items() if k >= 2)
    q_edges = sorted({ek(a, b) for a, b in dev["couplers"] if a in q_low or b in q_low})
    q_edges_working = sorted(e for e in q_edges if int(e.split("-")[1]) in adj.get(int(e.split("-")[0]), ()))
    G = chains(adj, g_list)
    Q = chains(adj, q_edges)
    out["lists"] = dict(G_list_edges=len(g_list), nightly_sets=sets, low_two_or_more=q_low,
                        q_edges=q_edges, q_edges_working=q_edges_working)
    out["chains_mine"] = {**{f"G{i}": c for i, c in enumerate(G)}, **{f"Q{i}": c for i, c in enumerate(Q)}}
    lines.append(f"nightly sets: {sets}")
    lines.append(f"low on 2 or more nights: {q_low} (49, 82, 148, 149 expected: {q_low == [49, 82, 148, 149]})")
    lines.append(f"Q edges (couplers touching them): {len(q_edges)} {q_edges}; working {len(q_edges_working)}")
    lines.append(f"G list (avoid-pays 2026-12-14 avoid_edges_e.json): {len(g_list)} edges")

    # 2. the sent job
    man, items = C.read_job(night, "qf")
    sent = {}
    checks = []
    for it in items:
        run, qc = it["run"], it["qc"]
        cid = f"{run['arm']}{run['index']}"
        ch = [int(q) for q in as_list(run["chain"])]
        sent.setdefault(cid, ch)
        meas = [int(q) for q in as_list(run["measured"])]
        z = simulate_compiled(qc)
        want = -1.0 if run["role"] == "readout1" else 1.0
        bonds = {ek(ch[i], ch[i + 1]) for i in range(len(ch) - 1)}
        cz_edges = {ek(*[qc.find_bit(q).index for q in ins.qubits]) for ins in qc.data if ins.operation.name == "cz"}
        touched = {qc.find_bit(q).index for ins in qc.data for q in ins.qubits if ins.operation.name != "barrier"}
        banned = g_list if run["arm"] == "G" else set(q_edges)
        ok = dict(name=it["name"], role=run["role"], chain_is_mine=ch == out["chains_mine"].get(cid),
                  bit_order=it["bit_order_ok"], measured_is_chain=meas == ch,
                  only_chain_qubits=touched <= set(ch), cz_on_chain_bonds=cz_edges <= bonds,
                  cz_count=sum(1 for ins in qc.data if ins.operation.name == "cz"),
                  no_cz_on_arm_list=not (cz_edges & banned),
                  ideal=max(abs(v - want) for v in z) < 1e-9)
        checks.append(ok)
    out["sent"] = dict(circuits=len(items), shots=man["shots"], chains=sent, checks=checks,
                       all_ok=all(all(v for k, v in c.items() if k not in ("name", "role", "cz_count")) for c in checks))
    lines.append("")
    lines.append(f"sent job: {len(items)} circuits x {man['shots']} shots; every check true: {out['sent']['all_ok']}")
    for c in checks:
        bad = [k for k, v in c.items() if v is False]
        lines.append(f"  {c['name']:14s} {c['role']:9s} CZ {c['cz_count']:3d}  {'ok' if not bad else 'FAIL ' + str(bad)}")
    for cid in sorted(sent):
        lines.append(f"  {cid}: {'-'.join(map(str, sent[cid]))}  {'= mine' if sent[cid] == out['chains_mine'].get(cid) else 'NOT mine'}")

    # 3. device numbers
    share = C.readout_shares(night)
    res = {}
    for it in items:
        run = it["run"]
        if run["role"] != "mirror":
            continue
        cid = f"{run['arm']}{run['index']}"
        ch = [int(q) for q in as_list(run["chain"])]
        meas = [int(q) for q in as_list(run["measured"])]
        cnt = it["counts"]
        n = sum(cnt.values())
        p0 = {q: sum(c for b, c in cnt.items() if C.bit(b.replace(" ", ""), j) == 0) / n for j, q in enumerate(meas)}
        inner = ch[1:-1]
        m = sum(p0[q] for q in inner) / len(inner)
        se = math.sqrt(sum(p0[q] * (1 - p0[q]) / n for q in inner)) / len(inner)
        pall = sum(c for b, c in cnt.items() if set(b.replace(" ", "")) <= {"0"}) / n
        res[cid] = dict(arm=run["arm"], m=m, se=se, p_all0=pall, shots=n, p0={str(q): p0[q] for q in ch},
                        readout_below_0_9=[q for q in ch if min(share[str(q)].values()) < LINE],
                        g_listed_bonds=sum(1 for i in range(len(ch) - 1) if ek(ch[i], ch[i + 1]) in g_list))
    arm = {}
    for A in ("G", "Q"):
        cs = [v for v in res.values() if v["arm"] == A]
        arm[A] = dict(m=sum(c["m"] for c in cs) / len(cs), se=math.sqrt(sum(c["se"] ** 2 for c in cs)) / len(cs))
    D = arm["Q"]["m"] - arm["G"]["m"]
    se = math.sqrt(arm["Q"]["se"] ** 2 + arm["G"]["se"] ** 2)
    word = "Q KEEPS MORE" if D > 2 * se else "G KEEPS MORE" if D < -2 * se else "NO DIFFERENCE SEEN"
    se6 = math.sqrt(sum(v["se"] ** 2 for v in res.values()))
    out["device"] = dict(chains=res, arms=arm, D=D, se=se, word=word, se_six_in_quadrature_beside=se6)
    lines.append("")
    lines.append("chain  m (SE)            P(all 0)  readout below 0.9 on the chain   G-listed bonds")
    for cid in sorted(res):
        v = res[cid]
        lines.append(f"{cid}     {v['m']:.4f} ({v['se']:.4f})   {v['p_all0']:.3f}     {str(v['readout_below_0_9']):32s} {v['g_listed_bonds']}")
    lines.append(f"m(G) {arm['G']['m']:.4f} ({arm['G']['se']:.4f})  m(Q) {arm['Q']['m']:.4f} ({arm['Q']['se']:.4f})")
    lines.append(f"D = m(Q) - m(G) = {D:+.4f}, SE {se:.4f}, D/SE {D / se:+.2f}: QG-1 {word}")
    lines.append(f"beside: the six chain SEs in quadrature without the thirds: {se6:.4f}")

    # 4. readout job, beside
    below = sorted((int(q), min(v.values())) for q, v in share.items() if min(v.values()) < LINE)
    out["readout"] = dict(qubits=len(share), below_0_9=below, all=share)
    lines.append("")
    lines.append(f"readout job: {len(share)} qubits; below 0.9: " + ", ".join(f"{q} ({x:.3f})" for q, x in below))
    for q, _ in below:
        v = share[str(q)]
        lines.append(f"  {q}: P(0|0) {v['p0_given_0']:.4f}  P(1|1) {v['p1_given_1']:.4f}")
    print(C.write_out(out_dir, ("qubit_first_second_hand.json", "qubit_first_second_hand_out.txt"), out, lines))


def compare(nb, out_dir):
    night = os.path.join(nb, NIGHT)
    mine = C.load(os.path.join(out_dir, "qubit_first_second_hand.json"))
    cmp = C.Compare()
    sc = C.load(os.path.join(night, "qf", "score.json"))
    lines = []
    rec_ch = sc.get("chains", {})
    for cid, v in mine["device"]["chains"].items():
        r = rec_ch.get(cid, {})
        for f, g in (("m", "m"), ("se", "se"), ("p_all0", "p_all")):
            if g in r:
                cmp.note(f"chain {f}", v[f], r[g])
    for A in ("G", "Q"):
        if A in sc:
            rv = sc[A]
            cmp.note(f"arm m", mine["device"]["arms"][A]["m"], rv[0] if isinstance(rv, list) else rv.get("m"))
            cmp.note(f"arm se", mine["device"]["arms"][A]["se"], rv[1] if isinstance(rv, list) else rv.get("se"))
    for f in ("D", "se"):
        if f in sc:
            cmp.note(f, mine["device"][f], sc[f])
    rec_word = sc.get("word") or sc.get("qg1") or sc.get("QG_1")
    cmp.word("QG-1", mine["device"]["word"], rec_word)
    ro = C.load(os.path.join(night, "pre", "readout.json"))
    rq = ro["qubits"] if isinstance(ro["qubits"], dict) else json.loads(ro["qubits"].replace("'", '"'))
    for q, v in mine["readout"]["all"].items():
        cmp.note("readout P(0|0)", v["p0_given_0"], rq[q]["p0_given_0"])
        cmp.note("readout P(1|1)", v["p1_given_1"], rq[q]["p1_given_1"])
    lines += cmp.lines(22, 22)
    my_below = [q for q, _ in mine["readout"]["below_0_9"]]
    rec_below = C.below(rq, LINE)
    lines.append(f"readout below 0.9: mine {my_below} record {rec_below} {'same' if my_below == rec_below else 'DIFFERENT'}")
    pl = C.load(os.path.join(night, "qf", "placement.json"))
    lines.append("--- record qf/placement.json (keys): " + ", ".join(pl.keys()))
    res = dict(max_abs_diff=cmp.diff, words=cmp.words, below_same=my_below == rec_below, score_keys=list(sc.keys()))
    for f in ("build.txt", "score.txt", "qf/score.txt", "score_pre.txt"):
        p = os.path.join(night, f)
        if os.path.exists(p):
            txt = open(p).read().rstrip("\n")
            lines.append(f"--- record {f}:")
            lines += ["    " + ln for ln in txt.splitlines()]
    print(C.write_out(out_dir, ("compare_with_record.json", "compare_with_record.txt"), res, lines))


if __name__ == "__main__":
    {"compute": compute, "compare": compare}[sys.argv[1]](sys.argv[2], sys.argv[3])
