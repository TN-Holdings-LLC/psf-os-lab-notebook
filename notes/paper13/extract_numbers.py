"""Paper 13 (draft skeleton): every number the text will quote, taken from the committed records only.

usage: python notes/paper13/extract_numbers.py [OUT.md]     (default: notes/paper13/numbers.md)
Each row: a label, the value as read, and where it was read (a file and a JSON key path, or a file and a line). The
same records give the same file, byte for byte (no time stamp). No calibration number is read. No number is computed
that the record does not hold, except the counts and quartiles of the edge scan's own d column (said so in the row).
Author: The Architect (workplace, 2026-12-08; home's instruction b of 2026-12-08, item A).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from halfaway import parse_float  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load(rel):
    return json.load(open(os.path.join(ROOT, rel)), parse_float=parse_float)


def line_of(rel, needle):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        for i, ln in enumerate(fh, 1):
            if needle in ln:
                return i, ln.strip()
    raise SystemExit(f"STOP: {needle!r} not in {rel}")


def f(x, nd=3):
    return f"{x:+.{nd}f}" if isinstance(x, float) else str(x)


def main(out):
    rows = []

    def add(section, label, value, source):
        rows.append((section, label, value, source))

    # 1. The DD night (results/dd-night-2026-12-03, -03b)
    rel = "results/dd-night-2026-12-03/README.md"
    n, _ = line_of(rel, "no run that night")
    add("DD night", "first declaration (queue limit 2): ibm_fez pending 3, no run", "no run", f"{rel}, line {n}")
    rel = "results/dd-night-2026-12-03b/dd/dd_side.json"
    dq = load(rel)["dq"]
    for k in ("d", "de", "raw_W_excess"):
        r = dq["DQ1"][k]
        add("DD night", f"DQ1 {k}: DD minus no DD (SE), R2 word",
            f"{f(r['diff'])} ({r['se']:.3f}), {r['R2']}", f"{rel}, dq.DQ1.{k}")
    for q in ("101", "102", "103", "104"):
        r = dq["DQ2"]["R2"][q]
        add("DD night", f"DQ2 q{q}: DD minus no DD (SE), word", f"{f(r['diff'])} ({r['se']:.3f}), {r['word']}",
            f"{rel}, dq.DQ2.R2.{q}")
    rel = "results/dd-night-2026-12-03b/README.md"
    for needle, label in (("350 circuits x 1 000 shots", "job: circuits x shots"),
                          ("Charge by the formula", "charge by the formula"),
                          ("Running count over the declared nights", "running count after the night")):
        n, ln = line_of(rel, needle)
        add("DD night", label, ln[:110], f"{rel}, line {n}")

    # 2. The split night (results/split-2026-12-04)
    rel = "results/split-2026-12-04/split/score.json"
    sc = load(rel)
    for q in ("101", "102", "103", "104"):
        r = sc["SQ_A"][q]
        add("split night", f"SQ-A q{q}: |1> change over 2 tau_M (SE), word", f"{f(r['d1'])} ({r['se1']:.3f}), {r['word']}",
            f"{rel}, SQ_A.{q}")
    for e in ("101-102", "102-103", "103-104"):
        r = sc["SQ_B"][e]
        add("split night", f"SQ-B {e}: d over 16 CZ (SE), word", f"{f(r['d'])} ({r['se']:.3f}), {r['word']}",
            f"{rel}, SQ_B.{e}")
    for q in ("101", "102", "103", "104"):
        r = sc["SQ_A2"][q]
        add("split night", f"SQ-A' q{q}: DD minus no DD (SE), word", f"{f(r['d'])} ({r['se']:.3f}), {r['word']}",
            f"{rel}, SQ_A2.{q}")
    rel = "results/split-2026-12-04/README.md"
    n, ln = line_of(rel, "Charged 39 s")
    add("split night", "charged seconds", "39 s (formula 40.3 s)", f"{rel}, line {n}")

    # 3. The edge scan (results/edge-scan-2026-12-07)
    rel = "results/edge-scan-2026-12-07/edges/score.json"
    es = load(rel)
    rows_e = {r["edge"]: r for r in es["rows"]}
    add("edge scan", "scored edges; FALLS WITH CZ", f"{es['edges']}; {es['falls']}", f"{rel}, edges, falls")
    add("edge scan", "NEGATIVE AT K", ", ".join(es["negative_at_kmax"]), f"{rel}, negative_at_kmax")
    r = rows_e["102-103"]
    add("edge scan", "ES-1 102-103: d (SE), word, mean at k = 16",
        f"{f(r['d'])} ({r['se']:.3f}), {r['word']}, {f(r['mean_z_at_kmax'], 4)}", f"{rel}, rows[edge=102-103]")
    ds = sorted(x["d"] for x in es["rows"])
    q = lambda p: ds[int(p * (len(ds) - 1))]  # noqa: E731
    add("edge scan", "d over the edges: lowest, quarter, median, three quarters, highest (computed from the d column)",
        ", ".join(f"{v:.3f}" for v in (ds[0], q(0.25), q(0.5), q(0.75), ds[-1])), f"{rel}, rows[].d")
    neg = [x for x in es["rows"] if x["d"] < -2 * x["se"]]
    add("edge scan", "beside: edges with d below 0 by more than 2 SE (computed from the rows)",
        ", ".join(f"{x['edge']} {x['d']:+.3f}" for x in sorted(neg, key=lambda x: x["d"])), f"{rel}, rows[].d, se")
    rel = "results/edge-scan-2026-12-07/edges/job/raw_counts.json"
    m = load(rel)["metrics"]["usage"]
    add("edge scan", "charged seconds", f"{m['qpu_charge_time_seconds']} s", f"{rel}, metrics.usage.qpu_charge_time_seconds")
    rel = "results/edge-scan-2026-12-07/avoid_edges.json"
    av = load(rel)
    c = av["counts"]
    add("edge scan", "avoid list: edges (a, b, c); low qubits (c, added after the data)",
        f"{c['edges']} ({c['a']}, {c['b']}, {c['c']}); {av['low_qubits']}", f"{rel}, counts, low_qubits")
    rel = "notes/workplace_vs_2026-12-08/vs_30/out_q83.txt"
    for needle in ("82-83 k= 0", "82-83 k=16"):
        n, ln = line_of(rel, needle)
        import re
        zs = re.findall(r"<Z> ([+-][0-9.]+)", ln)
        add("edge scan", f"beside: own <Z> of 82 and 83 on 82-83, {needle[6:].strip()} (second hand)",
            f"82 {zs[0]}, 83 {zs[1]}", f"{rel}, line {n}")
    rel = "results/edge-scan-2026-12-07/README.md"
    n, ln = line_of(rel, "all 173 edges agree")
    add("edge scan", "second hand (home VS, own code): agreement", ln[ln.index("all 173"):][:60], f"{rel}, line {n}")

    # 4. Question 3, the arrow night (results/arrow-night-2026-12-09); added 2026-12-10
    rel = "results/arrow-night-2026-12-09/arrow/score.json"
    ar = load(rel)
    for k in ("A_s1", "A_s2", "A_s4", "B_s1", "B_s2", "B_s4"):
        r = ar[k]
        add("arrow night (question 3)", f"{r['place']}, s = {r['steps']}: P_F, P_B, D = P_F - P_B (SE), word",
            f"{r['p_F']:.4f}, {r['p_B']:.4f}, {f(r['D'])} ({r['se']:.3f}), {r['word']}", f"{rel}, {k}")
    add("arrow night (question 3)", "beside (declared, no word): sign of D at A and B, s = 1, 2, 4",
        ", ".join(ar[f"sign_s{s_}"] for s_ in (1, 2, 4)), f"{rel}, sign_s1, sign_s2, sign_s4")
    rel = "results/arrow-night-2026-12-09/arrow/job/raw_counts.json"
    m = load(rel)["metrics"]["usage"]
    add("arrow night (question 3)", "charged seconds", f"{m['qpu_charge_time_seconds']} s",
        f"{rel}, metrics.usage.qpu_charge_time_seconds")
    rel = "notes/arrow_night_2026-12-09/model_check_out.txt"
    for needle in ("relaxation only ", "Z turn only ", "relaxation + Z turn  ", "relaxation + Z turn, other sign"):
        n, ln = line_of(rel, needle)
        add("arrow night (question 3)", f"beside, model (home, no device, 6 qubits): {needle.strip()}",
            ln[len(needle.strip()):].strip(), f"{rel}, line {n}")

    # 5. The first ibm_kingston scan (results/edge-repeat-K-2026-12-09); added 2026-12-10
    rel = "results/edge-repeat-K-2026-12-09/edges_kingston/score.json"
    ks = load(rel)
    add("kingston scan", "scored edges; FALLS WITH CZ", f"{ks['edges']}; {ks['falls']}", f"{rel}, edges, falls")
    add("kingston scan", "NEGATIVE AT K", ", ".join(ks["negative_at_kmax"]), f"{rel}, negative_at_kmax")
    rk = {r["edge"]: r for r in ks["rows"]}
    for e in ks["negative_at_kmax"]:
        r = rk[e]
        add("kingston scan", f"{e}: d (SE), word, mean at k = 16",
            f"{f(r['d'])} ({r['se']:.3f}), {r['word']}, {f(r['mean_z_at_kmax'], 4)}", f"{rel}, rows[edge={e}]")
    ds = sorted(x["d"] for x in ks["rows"])
    q = lambda p: ds[int(p * (len(ds) - 1))]  # noqa: E731
    add("kingston scan", "d over the edges: lowest, quarter, median, three quarters, highest (computed from the d column "
        "at positions int(p x (n - 1)); with 167 edges the methods part at three quarters: the night's README gives "
        "0.181 (position int(p x n)), linear interpolation 0.180)",
        ", ".join(f"{v:.3f}" for v in (ds[0], q(0.25), q(0.5), q(0.75), ds[-1])), f"{rel}, rows[].d")
    neg = [x for x in ks["rows"] if x["d"] < -2 * x["se"]]
    add("kingston scan", "beside: edges with d below 0 by more than 2 SE (computed from the rows)",
        ", ".join(f"{x['edge']} {x['d']:+.3f}" for x in sorted(neg, key=lambda x: x["d"])), f"{rel}, rows[].d, se")
    rel = "results/edge-repeat-K-2026-12-09/edges_kingston/job/raw_counts.json"
    m = load(rel)["metrics"]["usage"]
    add("kingston scan", "charged seconds", f"{m['qpu_charge_time_seconds']} s",
        f"{rel}, metrics.usage.qpu_charge_time_seconds")
    rel = "results/edge-repeat-K-2026-12-09/edges_kingston/avoid_edges.json"
    av = load(rel)
    c = av["counts"]
    add("kingston scan", "avoid list: edges (a, b, c); low qubits (c, added after the data)",
        f"{c['edges']} ({c['a']}, {c['b']}, {c['c']}); {av['low_qubits']}", f"{rel}, counts, low_qubits")

    # 4b. Question 1, the return night (results/return-night-2026-12-10); added 2026-12-11
    rel = "results/return-night-2026-12-10/ret/score.json"
    rt = load(rel)["rows"]
    for st, lab in (("alt01", "0101..."), ("alt10", "1010..."), ("zeros", "00...0")):
        for s_ in (1, 2, 4, 6, 8):
            k = f"ret_{st}_s{s_}"
            if k not in rt:
                continue
            r = rt[k]
            add("return night (question 1)", f"{lab}, s = {s_}: P (SE), P_exact, model low..high, word",
                f"{r['p']:.3f} ({r['se']:.3f}), {r['p_exact']:.3f}, {r['model_low']:.3f}..{r['model_high']:.3f}, {r.get('word', '-')}",
                f"{rel}, rows.{k}")
        k = f"ret_{st}_readout"
        if k in rt:
            add("return night (question 1)", f"{lab}, readout circuit (s = 0): P (SE)",
                f"{rt[k]['p']:.3f} ({rt[k]['se']:.3f})", f"{rel}, rows.{k}")
    rel = "results/return-night-2026-12-10/ret/job/raw_counts.json"
    m = load(rel)["metrics"]["usage"]
    add("return night (question 1)", "charged seconds", f"{m['qpu_charge_time_seconds']} s",
        f"{rel}, metrics.usage.qpu_charge_time_seconds")
    rel = "results/return-night-2026-12-10/README.md"
    n, ln = line_of(rel, "R-1 (at s = 2")
    add("return night (question 1)", "R-1 (declared): the record's sentence", ln.replace("**", "")[:100], f"{rel}, line {n}")

    # 4c. Question 3, the second explanation: a Z turn on both qubits of every CZ (reproduced in the notebook,
    #     notes/coherent_cz_2026-12-17; a computation, no device); added 2026-12-16
    rel = "notes/coherent_cz_2026-12-17/out_2026-12-16.json"
    cz = load(rel)
    for eps in ("0.05", "-0.05", "0.1"):
        add("question 3: the CZ-wise turn (computation, no device)",
            f"Z turn {eps} on both qubits of every CZ, no relaxation, 12 qubits: D at s = 1, 2, 4",
            ", ".join(f"{cz['plain'][f'both_{eps}_s{s_}']['D']:+.4f}" for s_ in (1, 2, 4)), f"{rel}, plain.both_{eps}_s*")
    r = cz["plain"]["both_0.1_s2"]
    add("question 3: the CZ-wise turn (computation, no device)", "Z turn 0.1, s = 2: P_F, P_B",
        f"{r['F']:.3f}, {r['B']:.3f}", f"{rel}, plain.both_0.1_s2")
    for eps in ("0.05", "0.1"):
        t = cz["twirled"][f"both_{eps}_s2"]
        add("question 3: the CZ-wise turn (computation, no device)",
            f"twirled (200 random Pauli pairs around every CZ), Z turn {eps}, s = 2: D (SE over the twirls), P_F, P_B",
            f"{t['D']:+.4f} ({t['se']:.4f}), {t['F']:.3f}, {t['B']:.3f}", f"{rel}, twirled.both_{eps}_s2")
    # added 2026-12-17 (handover f; the owner's decision C): the exact twirl average (no sampling), beside the 200 twirls
    rel_x = "notes/coherent_cz_2026-12-17/exact_twirl_2026-12-17.json"
    ex = load(rel_x)
    for eps in ("0.05", "0.1"):
        add("question 3: the CZ-wise turn (computation, no device)",
            f"twirled, exact average over the Pauli pairs (density matrix, no sampling), Z turn {eps}, s = 2: D, P_F, P_B",
            f"{ex[eps]['D']:+.6f}, {ex[eps]['F']:.6f}, {ex[eps]['B']:.6f}", f"{rel_x}, {eps}")
    for rd in ("first", "second"):
        add("question 3: the CZ-wise turn (computation, no device)",
            f"beside: the turn on the {rd} qubit of every CZ only, 0.05: D at s = 1, 2, 4",
            ", ".join(f"{cz['plain'][f'{rd}_0.05_s{s_}']['D']:+.4f}" for s_ in (1, 2, 4)), f"{rel}, plain.{rd}_0.05_s*")

    # 4d. Question 2, the size night (results/size-night-2026-12-11); added 2026-12-16
    rel = "results/size-night-2026-12-11/size/score.json"
    sz = load(rel)
    for ar in ("A", "B"):
        for k in (f"size_{ar}_n4_mirror", f"size_{ar}_n8_mirror", f"size_{ar}_n12_mirror", f"size_{ar}_n16_mirror",
                  f"size_{ar}_n16_blocks4"):
            r = sz[k]
            lab = f"{ar}, n = {r['n']}{' in blocks of 4' if 'blocks' in k else ''}: interior mean (SE)"
            val = f"{r['interior_mean']:.4f} ({r['se']:.4f})"
            if "delta" in r:
                lab += ", Delta vs n = 4 (SE), word"
                val += f", {r['delta']:+.4f} ({r['delta_se']:.4f}), {r['word']}"
            add("size night (question 2)", lab, val, f"{rel}, {k}")
    rel = "results/size-night-2026-12-11/README.md"
    n, ln = line_of(rel, "S-1 (at n = 16")
    add("size night (question 2)", "S-1 (declared): the record's sentence", ln.replace("**", "")[:110], f"{rel}, line {n}")
    rel = "results/size-night-2026-12-11/size/job/raw_counts.json"
    add("size night (question 2)", "charged seconds", f"{load(rel)['metrics']['usage']['qpu_charge_time_seconds']} s",
        f"{rel}, metrics.usage.qpu_charge_time_seconds")
    rel = "results/size-night-2026-12-11/README.md"
    for needle, label in (("| A | -0.0072", "beside: the same qubits (positions 1-2) followed across n, A: Delta n = 8, 12, 16, blocks"),
                          ("| B | -0.0119", "beside: the same qubits followed across n, B"),
                          ("On the eight block-interior qubits", "beside: the whole n = 16 chain minus the blocks, eight block-interior qubits"),
                          ("B -0.0698 (0.0023)", "beside: the whole n = 16 chain minus the blocks (continued)"),
                          ("Qubit 90 (A, chain position 14)", "beside: qubit 90 read about half 0 and half 1")):
        n, ln = line_of(rel, needle)
        add("size night (question 2)", label, ln.replace("**", "")[:120], f"{rel}, line {n}")
    rel = "notes/size_night_2026-12-11/model_check_spread_out.txt"
    for needle in ("p2 0.01", "p2 0.005"):
        n, ln = line_of(rel, needle)
        n2, ln2 = n + 3, open(os.path.join(ROOT, rel), encoding="utf-8").read().splitlines()[n + 2].strip()
        add("size night (question 2)", f"beside: independent gate errors alone ({ln.split('(')[0].strip()}), whole n = 16 "
            "minus blocks on the block interiors (model, home, no device)", ln2, f"{rel}, line {n2}")

    # 4e. The arrow-phase test (results/arrow-phase-2026-12-11); added 2026-12-16
    rel = "results/arrow-phase-2026-12-11/phase/score.json"
    ph = load(rel)
    for pl in ("A", "B"):
        r = ph[f"{pl}_s2"]
        add("arrow-phase test", f"{pl}: slope of D over |phi| <= 0.1 per radian (SE), words",
            f"{r['slope']:+.3f} ({r['slope_se']:.3f}), {r['word_moves']}, {r['word_sign']}", f"{rel}, {pl}_s2")
        p0 = next(p for p in r["points"] if p["phi"] == 0.0)
        add("arrow-phase test", f"{pl}: D at phi = 0 (SE)", f"{p0['D']:+.3f} ({p0['se']:.3f})", f"{rel}, {pl}_s2.points[phi=0]")
        add("arrow-phase test", f"beside (declared): {pl}: where the line crosses 0", f"phi = {r['beside_zero_crossing_phi']:+.2f}",
            f"{rel}, {pl}_s2.beside_zero_crossing_phi")
    add("arrow-phase test", "AP-1 (D MOVES WITH THE PHASE at both places)", ph["AP_1"], f"{rel}, AP_1")
    rel = "results/arrow-phase-2026-12-11/phase/job/raw_counts.json"
    add("arrow-phase test", "charged seconds", f"{load(rel)['metrics']['usage']['qpu_charge_time_seconds']} s",
        f"{rel}, metrics.usage.qpu_charge_time_seconds")
    rel = "results/arrow-phase-2026-12-11/README.md"
    n, ln = line_of(rel, "A parabola through the seven points")
    add("arrow-phase test", "beside: where each return is largest (parabola through seven points)", ln.replace("**", "")[:140],
        f"{rel}, line {n}")

    # 4f. The repeat scan on ibm_fez (results/edge-repeat-F-2026-12-12); added 2026-12-16
    rel = "results/edge-repeat-F-2026-12-12/edges/repeat.json"
    rp = load(rel)
    add("fez repeat scan", "ER-1 (27-28, 63-64, 102-103 in the new top quarter): word; their d",
        f"{rp['ER1_c']['word']}; " + ", ".join(f"{e} {v['later_d']:+.3f}" for e, v in rp["ER1"].items()), f"{rel}, ER1, ER1_c")
    e2 = rp["ER2"]
    add("fez repeat scan", "ER-2: kept of the 2026-12-07 top quarter, p (SE), words at 0.4, 0.5, 0.6",
        f"{e2['kept']} of {e2['top']}, {e2['p']:.3f} ({e2['se']:.3f}), {e2['words']}", f"{rel}, ER2")
    rel = "results/edge-repeat-F-2026-12-12/edges/score.json"
    fs = load(rel)
    add("fez repeat scan", "FALLS WITH CZ; NEGATIVE AT K", f"{fs['falls']} of {fs['edges']}; {fs['negative_at_kmax']}",
        f"{rel}, falls, edges, negative_at_kmax")
    rel = "results/edge-repeat-F-2026-12-12/edges/job/raw_counts.json"
    add("fez repeat scan", "charged seconds", f"{load(rel)['metrics']['usage']['qpu_charge_time_seconds']} s",
        f"{rel}, metrics.usage.qpu_charge_time_seconds")
    rel = "results/edge-repeat-F-2026-12-12/edges/avoid_edges.json"
    av = load(rel)
    c = av["counts"]
    add("fez repeat scan", "avoid list: edges (a, b, c); low qubits (c, added after the data)",
        f"{c['edges']} ({c['a']}, {c['b']}, {c['c']}); {av['low_qubits']}", f"{rel}, counts, low_qubits")
    rel = "results/edge-repeat-F-2026-12-12/README.md"
    for needle, label in (("qubits below 0.5 at k = 0: 2026-12-07", "beside (declared): qubits below 0.5 at k = 0 on each night"),
                          ("154; on both 49, 82, 149", "beside (declared): qubits below 0.5 at k = 0 (continued)"),
                          ("Rank correlation of d between the two nights", "beside: d's quartiles then and now; rank correlation"),
                          ("0.73 (Spearman)", "beside: rank correlation (continued)"),
                          ("The two avoid lists share 44 edges", "beside: the two avoid lists")):
        n, ln = line_of(rel, needle)
        add("fez repeat scan", label, ln.replace("**", "")[:140], f"{rel}, line {n}")

    a0 = {tuple(e["qubits"]): e["reasons"] for e in load("results/edge-scan-2026-12-07/avoid_edges.json")["edges"]}
    a1 = {tuple(e["qubits"]): e["reasons"] for e in load("results/edge-repeat-F-2026-12-12/edges/avoid_edges.json")["edges"]}
    ch = sorted(set(a0) ^ set(a1))
    rs = [set(a0.get(k) or a1.get(k)) for k in ch]
    both = [f"{k[0]}-{k[1]}" for k, r in zip(ch, rs) if r >= {"b", "c"}]
    add("fez repeat scan", "the two lists: edges in one list only, by reason (computed from the two lists; added 2026-12-17 "
        "after the second hand)", f"{len(ch)}: (c) alone {sum(r == {'c'} for r in rs)}, (b) alone {sum(r == {'b'} for r in rs)}, "
        f"both {len(both)} ({', '.join(both)})",
        "results/edge-scan-2026-12-07/avoid_edges.json and results/edge-repeat-F-2026-12-12/edges/avoid_edges.json, edges[].reasons")

    # 4g. Does avoiding pay (results/avoid-pays-2026-12-14); added 2026-12-16
    rel = "results/avoid-pays-2026-12-14/pays/score.json"
    ap_ = load(rel)
    for k in ("G0", "G1", "G2", "W0", "W1", "W2"):
        r = ap_["chains"][k]
        add("does avoiding pay", f"{k}: m (SE), P(all 0)", f"{r['m']:.4f} ({r['se']:.4f}), {r['p_all']:.3f}", f"{rel}, chains.{k}")
    add("does avoiding pay", "m(G), m(W), D (SE), word", f"{ap_['G'][0]:.4f}, {ap_['W'][0]:.4f}, {ap_['D']:+.4f} ({ap_['se']:.4f}), "
        f"{ap_['word']}", f"{rel}, G, W, D, se, word")
    add("does avoiding pay", "AV-1 (G KEEPS MORE)", ap_["av1"], f"{rel}, av1")
    add("does avoiding pay", "beside (declared): the model's D", f"{ap_['model']['D']:+.3f}", f"{rel}, model.D")
    for rel_, lab in (("results/avoid-pays-2026-12-14/pays/job/raw_counts.json", "charged seconds, main job"),
                      ("results/avoid-pays-2026-12-14/pre/job/raw_counts.json", "charged seconds, small readout job")):
        add("does avoiding pay", lab, f"{load(rel_)['metrics']['usage']['qpu_charge_time_seconds']} s",
            f"{rel_}, metrics.usage.qpu_charge_time_seconds")
    rel = "results/avoid-pays-2026-12-14/avoid_edges_e.json"
    av = load(rel)
    c = av["counts"]
    add("does avoiding pay", "the list: edges ((a), (b), (c), (e), (e) alone); readout-rule low qubits (e, added after data)",
        f"{c['edges']} ({c['a']}, {c['b']}, {c['c']}, {c['e']}, {c['e_only']}); {av['low_qubits_e']}", f"{rel}, counts, low_qubits_e")
    rel = "results/avoid-pays-2026-12-14/README.md"
    for needle, label in (("Readout does not carry the difference", "beside: readout does not carry the difference"),
                          ("Most of W's loss sits on a few qubits", "beside: most of W's loss on a few qubits"),
                          ("0.724 / 1.000 in W1", "beside: most of W's loss on a few qubits (continued)"),
                          ("W2, which has no low qubit", "beside: W2 holds no low qubit"),
                          ("Its note on the SE", "the second hand's note on the SE"),
                          ("gives 0.0036", "the second hand's note on the SE (continued)")):
        n, ln = line_of(rel, needle)
        add("does avoiding pay", label, ln.replace("**", "")[:150], f"{rel}, line {n}")

    rel = "results/avoid-pays-2026-12-14/beside/per_qubit.txt"
    pq = {}
    for ln in open(os.path.join(ROOT, rel), encoding="utf-8"):
        p = ln.split()
        if p and p[0].startswith("pays_") and p[0].endswith("_mirror"):
            pq[p[0][5:7]] = [(int(x.split(":")[0]), *map(float, x.split(":")[1].split("/"))) for x in p[1:]]
    inner = lambda k: pq[k][1:-1]                                                # noqa: E731  (the 10 interior qubits)
    drop = lambda k: sum(r0 - m for _, m, r0 in inner(k)) / len(inner(k))       # noqa: E731  (readout0 - mirror)
    mw = sum(drop(k) for k in ("W0", "W1", "W2")) / 3
    mg = sum(drop(k) for k in ("G0", "G1", "G2")) / 3
    three = {q: (m, r0) for k in ("W0", "W1") for q, m, r0 in inner(k) if q in (49, 149, 150)}
    on_w = sum(r0 - m for m, r0 in three.values()) / 30
    beyond = sum((r0 - m) - mg for m, r0 in three.values()) / 30
    add("does avoiding pay", "computed from the per-qubit beside file (added 2026-12-17 after the second hand): W's mean "
        "drop (readout0 - mirror over the interior qubits), G's", f"{mw:.3f}, {mg:.3f}", rel)
    add("does avoiding pay", "149, 150 and 49: their part of W's mean drop, and its share",
        f"{on_w:.3f} of {mw:.3f} (share {on_w / mw:.2f})", rel)
    add("does avoiding pay", "149, 150 and 49: their drop beyond G's mean drop, on W's mean, against D",
        f"{beyond:.3f} of D {ap_['D']:.3f} (about {beyond / ap_['D']:.0%})", f"{rel}; D from pays/score.json")
    add("does avoiding pay", "149, 150 and 49: readout0 (mirror / readout0)",
        ", ".join(f"{q} {m:.3f} / {r0:.3f}" for q, (m, r0) in sorted(three.items())), rel)

    # 5d. The twirl test (results/twirl-arrow-2026-12-17, declared e7c78eba); added 2026-12-18 d (the owner's decision
    #     of 2026-12-18 01:47 CET: paper 13 takes the twirl night)
    rel = "results/twirl-arrow-2026-12-17/twirl/score.json"
    tw = load(rel)
    for pl in ("A", "B"):
        r = tw[f"{pl}_s2"]
        add("the twirl test", f"{pl}, s = 2: plain D (SE), twirled D (SE), twirled - plain (SE)",
            f"{r['plain']['D']:+.4f} ({r['plain']['se']:.4f}), {r['twirled']['D']:+.4f} ({r['twirled']['se']:.4f}), "
            f"{r['diff']:+.4f} ({r['se_diff']:.4f})", f"{rel}, {pl}_s2")
        add("the twirl test", f"{pl}: TW-1, TW-2 (declared words)", f"{r['word_TW1']}; {r['word_TW2']}",
            f"{rel}, {pl}_s2.word_TW1, word_TW2")
        add("the twirl test", f"{pl}: plain P_F, P_B; twirled P_F, P_B",
            f"{r['plain']['p_F']:.4f}, {r['plain']['p_B']:.4f}; {r['twirled']['p_F']:.4f}, {r['twirled']['p_B']:.4f}",
            f"{rel}, {pl}_s2")
        add("the twirl test", f"beside, not declared: {pl}, the share of the plain D taken away, (twirled - plain) / -plain "
            "(computed from the row)", f"{r['diff'] / -r['plain']['D']:.2f}", f"{rel}, {pl}_s2.diff, plain.D")
    rel = "results/twirl-arrow-2026-12-17/twirl/job/raw_counts.json"
    m = load(rel)["metrics"]["usage"]
    add("the twirl test", "main job: 128 circuits x 500 shots; charged seconds", f"{m['qpu_charge_time_seconds']} s",
        f"{rel}, metrics.usage.qpu_charge_time_seconds")
    rel = "results/twirl-arrow-2026-12-17/README.md"
    n, ln = line_of(rel, "**All agree**")
    add("the twirl test", "second hand (home VS, own code, record opened last): agreement", "all agree", f"{rel}, line {n}")
    rel = "notes/paper13/twirl_models_2026-12-18/model_i_twirl_2026-12-18.json"
    mi = load(rel)
    for nm, key in (("turn +0.1", "relaxation + Z turn"), ("turn -0.1", "relaxation + Z turn, other sign")):
        add("the twirl test: the two explanations under the twirl (computations, no device)",
            f"(i) per step, 6 qubits, relaxation 0.02 and Z {nm}, s = 2: plain D, twirled D (200 twirls, every one equal)",
            f"{mi['plain'][key]['2']:+.4f}, {mi['twirled'][key]['2']['mean']:+.4f}", f"{rel}, plain/twirled.{key}.2")
    for e in ("0.05", "0.1"):
        add("the twirl test: the two explanations under the twirl (computations, no device)",
            f"(ii) per CZ, 12 qubits, Z turn {e}, s = 2: plain D, twirled D (exact mean), share taken away",
            f"{mi['ii'][e]['plain']:+.4f}, {mi['ii'][e]['twirled']:+.4f}, "
            f"{(mi['ii'][e]['twirled'] - mi['ii'][e]['plain']) / -mi['ii'][e]['plain']:.2f}", f"{rel}, ii.{e}")

    # 6. Works cited and where (outside the records: written here, not read from a file); added 2026-12-10 b
    for key, where, what, ref in (
            ("[1] Peters et al. 2022", "introduction (related work); section 5",
             "forward-and-back circuits to choose qubits: prior work of the edge scan", "PRX Quantum 3, 040333; arXiv:2201.00445"),
            ("[2] Harris et al. 2026", "introduction (related work); the paragraph for users of mirror circuits",
             "mirror-shaped folding (U U-dagger)^((r-1)/2) U, one order, ibm_fez, 100 qubits", "arXiv:2603.10224"),
            ("[3] Martiel et al. 2026", "introduction (related work), one sentence",
             "fidelity from the circuit's structure and code syndromes, no classical simulation", "arXiv:2607.25941 (v3)"),
            ("[4] Liu and Zhang 2026", "section 6, discussion, one sentence (P_F and P_B against s, not D)",
             "incoherent error grows with the rounds, coherent first as their square (theory)", "arXiv:2601.04856")):
        add("works cited (not from the records)", f"{key}: {what}", where, ref)

    lines = ["# Paper 13: the numbers the text quotes (made by `extract_numbers.py`; do not edit by hand)", "",
             "Each value is read from the committed record named beside it. \"Beside\" rows are not declared words.",
             "Values are rounded at the place shown by the paper's rounding below (`halfaway.py`).", "",
             "**The paper's rounding (2026-12-17, after the second hand):** a number computed from a record is rounded at the",
             "place shown, an exact half away from zero, as the records' READMEs do (so -0.011875 is written -0.0119); a number",
             "quoted from a README is quoted as written. Python's own formatting rounds the binary value, so a value computed",
             "here can differ from that rule only at an exact decimal half; the second hand found one such row (the size",
             "night's B, the same qubits followed across n, quoted from the README as -0.0119).", "",
             "**Since 2026-12-18 (home, after the last second hand):** the tables and this file read every record value",
             "through `halfaway.py`, which takes a float to 12 significant digits and rounds that decimal half away from",
             "zero; the second hand had found 15 table cells written by Python's rounding (for example the twirl night's B",
             "twirled D, stored as -0.034749999999999996, the binary form of -0.03475: -0.0348 here and in the paper; the",
             "twirl night's own `score.txt` and README print -0.0347).", ""]
    sec = None
    for s, label, value, src in rows:
        if s != sec:
            lines += ["", f"## {s}", "", "| number | value | read from |", "|---|---|---|"]
            sec = s
        lines.append(f"| {label.replace('|', chr(92) + '|')} | {str(value).replace('|', chr(92) + '|')} | `{src}` |")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"extract_numbers: {len(rows)} numbers written to {os.path.relpath(out, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "numbers.md")))
