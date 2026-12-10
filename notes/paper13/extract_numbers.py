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

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load(rel):
    return json.load(open(os.path.join(ROOT, rel)))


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
             "Values are rounded to 3 decimals here; a page that rounds 0.0315 up (the split night's README: +0.032 for SQ-A'",
             "q101) can differ in the last digit.", ""]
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
