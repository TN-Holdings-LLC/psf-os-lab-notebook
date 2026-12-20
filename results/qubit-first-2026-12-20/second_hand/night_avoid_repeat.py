"""Avoid-pays repeat night 2026-12-18 (the main job was not sent), second hand, on second_hand_common.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-18)

What it does, with own code only (none of gpu/avoid_pays.py, gpu/readout_pre.py, tools/avoid_edges_e.py, psf-os):
  1. the small readout job: P(0|0), P(1|1) per qubit; the qubits whose smaller share is below 0.90 (rule e);
  2. the list: the 2026-12-12 list (reasons a, b, c; results/edge-repeat-F-2026-12-12/edges/avoid_edges.json) plus
     reason e on every scored edge of that scan touching a rule-e qubit; edge count and count per reason;
  3. the declaration's G search: a simple path of 12 qubits, depth first, starts tried from the lowest qubit, the
     neighbours tried from the lowest; only working couplers of the night's device record; no listed edge
     (a, b, c, e); each next G chain also avoids the qubits of the earlier ones. How many G chains are found.
     Beside: the W rule (consecutive qubit numbers, ranked by listed bonds counted by a, b, c, at least 2).
  The same search is first run on the 2026-12-14 night (its own readout job and device record) and must give that
  night's G and W chains (pays/runs), so that the search is the declaration's.

Usage:
  python night_avoid_repeat.py compute <notebook> <out folder>   # reads no score, list or build output of 12-18
  python night_avoid_repeat.py compare <notebook> <out folder>   # the last step: reads them and compares
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402

N_CHAIN = 12
LINE = 0.90
SCAN = "results/edge-repeat-F-2026-12-12/edges"
NIGHTS = {"2026-12-14": "results/avoid-pays-2026-12-14", "2026-12-18": "results/avoid-pays-2026-12-18"}


def ek(a, b):
    a, b = sorted((int(a), int(b)))
    return f"{a}-{b}"


def as_list(v):
    return json.loads(v) if isinstance(v, str) else v


def the_list(nb, low):
    base = C.load(os.path.join(nb, SCAN, "avoid_edges.json"))
    scored = [ek(*r["edge"].split("-")) for r in C.load(os.path.join(nb, SCAN, "score.json"))["rows"]]
    reasons = {ek(*i["edge"].split("-")): set(i["reasons"]) for i in base["edges"]}
    for e in scored:
        if {int(x) for x in e.split("-")} & set(low):
            reasons.setdefault(e, set()).add("e")
    return {e: sorted(r) for e, r in sorted(reasons.items())}


def graph(dev):
    failed_q = set(dev["failed_qubits"])
    failed_c = {ek(*c) for c in dev["failed_couplers"]}
    adj = {q: set() for q in range(dev["num_qubits"]) if q not in failed_q}
    for a, b in dev["couplers"]:
        if a in failed_q or b in failed_q or ek(a, b) in failed_c:
            continue
        adj[a].add(b)
        adj[b].add(a)
    return adj


def path_scan(adj, banned_edges, banned_qubits, n=N_CHAIN):
    """First simple path of n qubits: starts from the lowest qubit, neighbours from the lowest, depth first."""
    for s in sorted(adj):
        if s in banned_qubits:
            continue
        path, seen = [s], {s}

        def dfs():
            if len(path) == n:
                return True
            for nb_ in sorted(adj[path[-1]]):
                if nb_ in seen or nb_ in banned_qubits or ek(path[-1], nb_) in banned_edges:
                    continue
                path.append(nb_)
                seen.add(nb_)
                if dfs():
                    return True
                path.pop()
                seen.discard(nb_)
            return False

        if dfs():
            return list(path)
    return None


def g_chains(adj, listed, want=3):
    banned = set(listed)
    used, out = set(), []
    for _ in range(want):
        ch = path_scan(adj, banned, used)
        if ch is None:
            break
        out.append(ch)
        used |= set(ch)
    return out


def w_chains(adj, listed, want=3, reasons=("a", "b", "c")):
    cands = []
    for s in sorted(adj):
        ch = list(range(s, s + N_CHAIN))
        if all(q in adj for q in ch) and all(ch[i + 1] in adj[ch[i]] for i in range(N_CHAIN - 1)):
            k = sum(1 for i in range(N_CHAIN - 1) if set(listed.get(ek(ch[i], ch[i + 1]), [])) & set(reasons))
            cands.append((-k, s, ch, k))
    cands.sort()
    used, out = set(), []
    for _, s, ch, k in cands:
        if len(out) == want:
            break
        if k < 2 or used & set(ch):
            continue
        out.append(dict(chain=ch, listed_bonds=k))
        used |= set(ch)
    return out


def night(nb, key):
    path = os.path.join(nb, NIGHTS[key])
    share = C.readout_shares(path)
    low = C.below(share, LINE)
    listed = the_list(nb, low)
    adj = graph(C.load(os.path.join(path, "fetch_in", "ibm_fez", "dev", "device.json")))
    counts = {x: sum(x in r for r in listed.values()) for x in "abce"}
    return dict(share=share, low=low, listed=listed, edges=len(listed), counts=counts,
                e_only=sum(r == ["e"] for r in listed.values()),
                G=g_chains(adj, listed), W=w_chains(adj, listed), working_qubits=len(adj))


def compute(nb, out_dir):
    out, lines = {}, []
    # calibration on 2026-12-14: the search must give that night's chains
    cal = night(nb, "2026-12-14")
    rec_chains = {}
    for f in sorted(glob.glob(os.path.join(nb, NIGHTS["2026-12-14"], "pays", "runs", "pays_*_mirror.json"))):
        r = C.load(f)
        rec_chains[f"{r['arm']}{r['index']}"] = [int(q) for q in as_list(r["chain"])]
    mine14 = {f"G{i}": c for i, c in enumerate(cal["G"])}
    mine14.update({f"W{i}": c["chain"] for i, c in enumerate(cal["W"])})
    same14 = {k: mine14.get(k) == v for k, v in rec_chains.items()}
    out["calibration_2026_12_14"] = dict(low=cal["low"], edges=cal["edges"], counts=cal["counts"], e_only=cal["e_only"],
                                         chains_mine=mine14, chains_record=rec_chains, same=same14)
    lines.append(f"calibration 2026-12-14: low {cal['low']}; list {cal['edges']} edges {cal['counts']} e-only {cal['e_only']}")
    lines.append(f"  chains same as the night's pays/runs: {same14}")

    n18 = night(nb, "2026-12-18")
    out["night_2026_12_18"] = dict(
        working_qubits=n18["working_qubits"], judged=len(n18["share"]), low=n18["low"],
        low_shares={str(q): n18["share"][str(q)] for q in n18["low"]},
        edges=n18["edges"], counts=n18["counts"], e_only=n18["e_only"], listed=n18["listed"],
        G_found=len(n18["G"]), G=n18["G"], W_found=len(n18["W"]), W=n18["W"])
    out["readout_all"] = n18["share"]
    lines.append("")
    lines.append(f"2026-12-18 readout job: {len(n18['share'])} qubits judged; below {LINE}: "
                 + ", ".join(f"{q} ({min(n18['share'][str(q)].values()):.3f})" for q in n18["low"]))
    for q in n18["low"]:
        v = n18["share"][str(q)]
        lines.append(f"  {q}: P(0|0) {v['p0_given_0']:.4f}  P(1|1) {v['p1_given_1']:.4f}")
    lines.append(f"list (12-12 a, b, c + e): {n18['edges']} edges; a {n18['counts']['a']}, b {n18['counts']['b']}, "
                 f"c {n18['counts']['c']}, e {n18['counts']['e']} (e alone {n18['e_only']})")
    lines.append(f"G chains found by the declaration's search: {len(n18['G'])} of 3")
    for i, c in enumerate(n18["G"]):
        lines.append(f"  G{i}: {'-'.join(map(str, c))}")
    lines.append(f"beside, W chains (consecutive, >= 2 listed bonds by a, b, c): {len(n18['W'])} of 3")
    for i, c in enumerate(n18["W"]):
        lines.append(f"  W{i}: {c['chain'][0]}..{c['chain'][-1]}  listed bonds {c['listed_bonds']}")
    # what blocks a third G chain, beside: the longest simple path left after G0, G1 (bounded search)
    print(C.write_out(out_dir, ("avoid_repeat_second_hand.json", "avoid_repeat_second_hand_out.txt"), out, lines))


def compare(nb, out_dir):
    mine = C.load(os.path.join(out_dir, "avoid_repeat_second_hand.json"))["night_2026_12_18"]
    share = C.load(os.path.join(out_dir, "avoid_repeat_second_hand.json"))["readout_all"]
    path = os.path.join(nb, NIGHTS["2026-12-18"])
    ro = C.load(os.path.join(path, "pre", "readout.json"))
    cmp = C.Compare()
    rq = ro["qubits"] if isinstance(ro["qubits"], dict) else json.loads(ro["qubits"].replace("'", '"'))
    assert set(rq) == set(share), "readout qubit sets differ"
    for q, v in share.items():
        cmp.note("readout P(0|0)", v["p0_given_0"], rq[q]["p0_given_0"])
        cmp.note("readout P(1|1)", v["p1_given_1"], rq[q]["p1_given_1"])
    rec_low = sorted(int(q) for q in as_list(ro["low_qubits"]))
    lines = cmp.lines(22, 22)
    lines.append(f"rule e low: mine {mine['low']} record {rec_low} {'same' if mine['low'] == rec_low else 'DIFFERENT'}")
    res = dict(max_abs_diff=cmp.diff, low_same=mine["low"] == rec_low, record_low=rec_low)
    ef = os.path.join(path, "avoid_edges_e.json")
    if os.path.exists(ef):
        rec_e = C.load(ef)
        rec_list = {ek(*i["edge"].split("-")): sorted(i["reasons"]) for i in rec_e["edges"]}
        res["list_same"] = rec_list == mine["listed"]
        res["list_only_mine"] = sorted(set(mine["listed"]) - set(rec_list))
        res["list_only_record"] = sorted(set(rec_list) - set(mine["listed"]))
        res["record_counts"] = rec_e.get("counts")
        lines.append(f"list: mine {mine['edges']} {mine['counts']} / record {len(rec_list)} {rec_e.get('counts')} "
                     f"{'same edges and reasons' if res['list_same'] else 'DIFFERENT'}")
    for f in ("build.txt", "list_e.txt", "score_pre.txt", "pre/score.txt", "build_pre.txt", "check_pre.txt"):
        p = os.path.join(path, f)
        if os.path.exists(p):
            txt = open(p).read().rstrip("\n")
            res[f] = txt
            lines.append(f"--- record {f}:")
            lines += ["    " + ln for ln in txt.splitlines()]
    lines.append(f"mine: G chains found {mine['G_found']} of 3; W chains {mine['W_found']} of 3")
    print(C.write_out(out_dir, ("compare_with_record.json", "compare_with_record.txt"), res, lines))


if __name__ == "__main__":
    {"compute": compute, "compare": compare}[sys.argv[1]](sys.argv[2], sys.argv[3])
