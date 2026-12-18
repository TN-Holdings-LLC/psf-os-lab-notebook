"""Paper 13: tables 1 to 10, made from the committed records only (no number typed in).

usage: python notes/paper13/make_tables.py [OUT.md] [--tex DIR]
       (defaults: notes/paper13/tables.md and notes/paper13/tables/tabN.tex, both written)
The markdown and the LaTeX come from the same rows. Numbers are written as numbers.md writes them (SEs in brackets).
Author: The Architect (workplace, 2026-12-17; home's instruction of 2026-12-17, item 5: tables 7 to 10; extended the
same day by home's instruction of 2026-12-17 (handover), item 2: tables 1 to 6 and the LaTeX files for the PDF).
Table 8 (the twirl test) added 2026-12-18 d; the kingston scan, part F and avoid-pays became 9, 10 and 11. Numbering (2026-12-17, handover): tables in the order the text first names them; the arrow-phase test is table 5 and
the kingston scan table 8 (before: 8 and 5; outline.md's list says the same).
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


def sg(x, nd=3):
    return f"{x:+.{nd}f}"


def se(x, nd=3):
    return f"({x:.{nd}f})"


def quartiles(rows):
    ds = sorted(x["d"] for x in rows)
    q = lambda p: ds[int(p * (len(ds) - 1))]  # noqa: E731
    return ", ".join(f"{v:.3f}" for v in (ds[0], q(0.25), q(0.5), q(0.75), ds[-1]))


def tables():
    T = []

    def add(num, title, sources, head, rows, notes=()):
        T.append(dict(num=num, title=title, sources=sources, head=head, rows=rows, notes=list(notes)))

    # Table 1: the DD night
    rel = "results/dd-night-2026-12-03b/dd/dd_side.json"
    dq = load(rel)["dq"]
    rows = [[f"DQ1 ({k.replace('_', ' ')})", f"{sg(dq['DQ1'][k]['diff'])} {se(dq['DQ1'][k]['se'])}", dq["DQ1"][k]["R2"]]
            for k in ("d", "de", "raw_W_excess")]
    rows += [[f"DQ2 q{q}", f"{sg(dq['DQ2']['R2'][q]['diff'])} {se(dq['DQ2']['R2'][q]['se'])}", dq["DQ2"]["R2"][q]["word"]]
             for q in ("101", "102", "103", "104")]
    add(1, "The DD night (2026-12-03): DD minus no DD (SE) and the declared words", [rel],
        ["item", "DD minus no DD (SE)", "word"], rows,
        ["DQ1: the t = 3 lean of three rulers (d, de, the raw W's excess); DQ2: physical qubits 101 to 104 on the "
         "t = 4 |0> mirror. Binomial SEs; words at 2 SE as declared."])

    # Table 2: the split night
    rel = "results/split-2026-12-04/split/score.json"
    sc = load(rel)
    rows = [[f"SQ-A q{q}", "|1> change over 2 tau_M", f"{sg(sc['SQ_A'][q]['d1'])} {se(sc['SQ_A'][q]['se1'])}",
             sc["SQ_A"][q]["word"]] for q in ("101", "102", "103", "104")]
    rows += [[f"SQ-B {e}", "d over 16 CZ", f"{sg(sc['SQ_B'][e]['d'])} {se(sc['SQ_B'][e]['se'])}", sc["SQ_B"][e]["word"]]
             for e in ("101-102", "102-103", "103-104")]
    rows += [[f"SQ-A' {'q' + q if q.isdigit() else q}", "DD minus no DD", f"{sg(sc['SQ_A2'][q]['d'])} {se(sc['SQ_A2'][q]['se'])}",
              sc["SQ_A2"][q]["word"]] for q in ("101", "102", "103", "104", "pooled")]
    add(2, "The split night (2026-12-04): change (SE) and the declared words", [rel],
        ["item", "change", "value (SE)", "word"], rows, ["No prediction; the words were fixed before the data."])

    # Table 3: the edge scan
    rel = "results/edge-scan-2026-12-07/edges/score.json"
    es = load(rel)
    av = load("results/edge-scan-2026-12-07/avoid_edges.json")
    r = {x["edge"]: x for x in es["rows"]}["102-103"]
    c = av["counts"]
    add(3, "The edge scan (ibm_fez, 2026-12-07): every working coupler in one job",
        [rel, "results/edge-scan-2026-12-07/avoid_edges.json"], ["item", "value"],
        [["scored edges", str(es["edges"])], ["FALLS WITH CZ", f"{es['falls']} of {es['edges']}"],
         ["NEGATIVE AT K", ", ".join(es["negative_at_kmax"])],
         ["ES-1: 102-103, d (SE), word, mean <Z> at k = 16",
          f"{sg(r['d'])} {se(r['se'])}, {r['word']}, {sg(r['mean_z_at_kmax'], 4)}"],
         ["d: lowest, quarter, median, three quarters, highest", quartiles(es["rows"])],
         ["the list: edges (a, b, c)", f"{c['edges']} ({c['a']}, {c['b']}, {c['c']})"],
         ["low qubits (c, added after the data)", ", ".join(map(str, av["low_qubits"]))]],
        ["Quartiles at positions int(p x (n - 1)) of the sorted d. Rule (c) was added after the data, for placing "
         "circuits only."])

    # Table 4: question 3, the arrow night
    rel = "results/arrow-night-2026-12-09/arrow/score.json"
    ar = load(rel)
    add(4, "Question 3, the arrow night (ibm_fez, 2026-12-09): F = U then U-dagger, B = U-dagger then U", [rel],
        ["place, s", "P_F", "P_B", "D = P_F - P_B (SE)", "word"],
        [[f"{ar[k]['place']}, s = {ar[k]['steps']}", f"{ar[k]['p_F']:.4f}", f"{ar[k]['p_B']:.4f}",
          f"{sg(ar[k]['D'])} {se(ar[k]['se'])}", ar[k]["word"]] for k in ("A_s1", "A_s2", "A_s4", "B_s1", "B_s2", "B_s4")],
        ["Beside (declared, no word): the sign of D at A and B, s = 1, 2, 4: "
         + ", ".join(ar[f"sign_s{s}"] for s in (1, 2, 4)) + "."])

    # Table 5: the arrow-phase test (table 8 before 2026-12-17, handover)
    rel = "results/arrow-phase-2026-12-11/phase/score.json"
    ph = load(rel)
    A, B = ph["A_s2"], ph["B_s2"]
    rows = [[f"{pa['phi']:+.2f}", f"{pa['D']:+.3f} ({pa['se']:.3f})", f"{pb['D']:+.3f} ({pb['se']:.3f})"]
            for pa, pb in zip(A["points"], B["points"])]
    rows += [["slope per radian (SE)", f"{A['slope']:+.3f} ({A['slope_se']:.3f})", f"{B['slope']:+.3f} ({B['slope_se']:.3f})"],
             ["word (moves)", A["word_moves"], B["word_moves"]], ["word (sign)", A["word_sign"], B["word_sign"]]]
    add(5, "The arrow-phase test (ibm_fez, 2026-12-11): D(phi) = P_F - P_B (SE) at s = 2, slopes and words", [rel],
        ["phi (radians)", "A", "B"], rows, [f"AP-1 (D MOVES WITH THE PHASE at both places): {ph['AP_1']}."])

    # Table 6: question 1, the return night
    rel = "results/return-night-2026-12-10/ret/score.json"
    rt = load(rel)["rows"]
    rows = []
    for st, lab in (("alt01", "0101..."), ("alt10", "1010..."), ("zeros", "00...0")):
        k = f"ret_{st}_readout"
        if k in rt:
            rows.append([lab, "readout (s = 0)", f"{rt[k]['p']:.3f} ({rt[k]['se']:.3f})", "", "", ""])
        for s in (1, 2, 4, 6, 8):
            k = f"ret_{st}_s{s}"
            if k in rt:
                x = rt[k]
                rows.append([lab, f"s = {s}", f"{x['p']:.3f} ({x['se']:.3f})", f"{x['p_exact']:.3f}",
                             f"{x['model_low']:.3f} to {x['model_high']:.3f}", x.get("word", "-")])
    add(6, "Question 1, the return night (ibm_fez, 2026-12-10): P(start returns) (SE), the exact value, the model's "
           "range and the word", [rel], ["start", "circuit", "P (SE)", "P_exact", "model", "word"], rows,
        ["The model's range is as declared (`prereg/return_night_2026-12-07.md`)."])

    # Table 7: question 2, the size night
    rel = "results/size-night-2026-12-11/size/score.json"
    sz = load(rel)
    rows = []
    for a in ("A", "B"):
        for lab, key in (("4", "n4_mirror"), ("8", "n8_mirror"), ("12", "n12_mirror"), ("16", "n16_mirror"),
                         ("16 in blocks of 4", "n16_blocks4")):
            x = sz[f"size_{a}_{key}"]
            rows.append([a, lab, f"{x['interior_mean']:.4f} ({x['se']:.4f})",
                         f"{x['delta']:+.4f} ({x['delta_se']:.4f})" if "delta" in x else "reference", x.get("word", "")])
    add(7, "Question 2, the size night (ibm_fez, 2026-12-11): interior mean (SE), Delta against n = 4 (SE), word", [rel],
        ["arrangement", "n", "interior mean (SE)", "Delta against n = 4 (SE)", "word"], rows,
        ["Binomial SEs; words at 2 SE as declared."])

    # Table 8: the kingston scan (table 5 before 2026-12-17, handover)
    rel = "results/edge-repeat-K-2026-12-09/edges_kingston/score.json"
    ks = load(rel)
    avk = load("results/edge-repeat-K-2026-12-09/edges_kingston/avoid_edges.json")
    rk = {x["edge"]: x for x in ks["rows"]}
    ck = avk["counts"]
    rows = [["scored edges", str(ks["edges"])], ["FALLS WITH CZ", f"{ks['falls']} of {ks['edges']}"],
            ["NEGATIVE AT K", ", ".join(ks["negative_at_kmax"])]]
    rows += [[f"{e}: d (SE), word, mean <Z> at k = 16",
              f"{sg(rk[e]['d'])} {se(rk[e]['se'])}, {rk[e]['word']}, {sg(rk[e]['mean_z_at_kmax'], 4)}"]
             for e in ks["negative_at_kmax"]]
    rows += [["d: lowest, quarter, median, three quarters, highest", quartiles(ks["rows"])],
             ["the list: edges (a, b, c)", f"{ck['edges']} ({ck['a']}, {ck['b']}, {ck['c']})"],
             ["low qubits (c, added after the data)", ", ".join(map(str, avk["low_qubits"]))]]
    add(9, "The edge scan again, part K (ibm_kingston, 2026-12-09; no prediction)",
        [rel, "results/edge-repeat-K-2026-12-09/edges_kingston/avoid_edges.json"], ["item", "value"], rows,
        ["Quartiles at positions int(p x (n - 1)); with 167 edges other methods give 0.179 to 0.181 at three quarters."])

    # Table 9: part F
    rel = "results/edge-repeat-F-2026-12-12/edges/repeat.json"
    rp = load(rel)
    sf = load("results/edge-repeat-F-2026-12-12/edges/score.json")
    avf = load("results/edge-repeat-F-2026-12-12/edges/avoid_edges.json")
    e2 = rp["ER2"]
    add(10, "Part F, ibm_fez again (2026-12-12): ER-1, ER-2, the scan, the list",
        [rel, "results/edge-repeat-F-2026-12-12/edges/score.json", "results/edge-repeat-F-2026-12-12/edges/avoid_edges.json"],
        ["item", "value"],
        [["ER-1 (27-28, 63-64, 102-103 in the new top quarter)",
          f"{rp['ER1_c']['word']}: " + ", ".join(f"{e} d {v['later_d']:+.3f}" for e, v in rp["ER1"].items())],
         ["ER-2 (at least half of the 2026-12-07 top quarter kept)",
          f"{e2['kept']} of {e2['top']}, p = {e2['p']:.3f} (SE {e2['se']:.3f}); at 0.4, 0.5, 0.6: "
          f"{', '.join(e2['words'][k] for k in ('0.4', '0.5', '0.6'))}"],
         ["FALLS WITH CZ", f"{sf['falls']} of {sf['edges']}"], ["NEGATIVE AT K", ", ".join(sf["negative_at_kmax"])],
         ["the list: edges (a, b, c)",
          f"{avf['counts']['edges']} ({avf['counts']['a']}, {avf['counts']['b']}, {avf['counts']['c']})"],
         ["low qubits (c, added after the data)", ", ".join(map(str, avf["low_qubits"]))]])

    # Table 10: does avoiding pay
    rel = "results/avoid-pays-2026-12-14/pays/score.json"
    ap = load(rel)
    add(11, "Does avoiding pay (ibm_fez, 2026-12-14): the six chains, D and AV-1", [rel], ["chain", "m (SE)", "P(all 0)"],
        [[k, f"{ap['chains'][k]['m']:.4f} ({ap['chains'][k]['se']:.4f})", f"{ap['chains'][k]['p_all']:.3f}"]
         for k in ("G0", "G1", "G2", "W0", "W1", "W2")],
        [f"m(G) {ap['G'][0]:.4f}, m(W) {ap['W'][0]:.4f}, D = {ap['D']:+.4f} (SE {ap['se']:.4f}): {ap['word']}; "
         f"AV-1 (G KEEPS MORE): {ap['av1']}. Beside, declared: the model's D {ap['model']['D']:+.3f}."])
    # Table 8: the twirl test (added 2026-12-18 d; the kingston scan, part F and avoid-pays move to 9, 10, 11)
    rel = "results/twirl-arrow-2026-12-17/twirl/score.json"
    tw = load(rel)
    rows = []
    for pl in ("A", "B"):
        r = tw[f"{pl}_s2"]
        rows.append([pl, "plain", f"{r['plain']['p_F']:.4f}", f"{r['plain']['p_B']:.4f}",
                     f"{r['plain']['D']:+.4f} ({r['plain']['se']:.4f})", "", f"TW-1: {r['word_TW1']}"])
        rows.append([pl, "twirled", f"{r['twirled']['p_F']:.4f}", f"{r['twirled']['p_B']:.4f}",
                     f"{r['twirled']['D']:+.4f} ({r['twirled']['se']:.4f})", f"{r['diff']:+.4f} ({r['se_diff']:.4f})",
                     f"TW-2: {r['word_TW2']}"])
    add(8, "The twirl test (ibm_fez, 2026-12-17): plain and twirled at s = 2, D = P_F - P_B over 16 blocks (SE)", [rel],
        ["place", "arm", "P_F", "P_B", "D (SE)", "twirled - plain (SE)", "word"], rows,
        ["SE = the spread of the 16 block values / 4; the difference's SE in quadrature. Words as declared (e7c78eba)."])
    return T


def to_md(T):
    L = ["# Paper 13: tables 1 to 10 (made by `make_tables.py` from the records; do not edit by hand)", ""]
    for t in T:
        L += [f"## Table {t['num']}. {t['title']}", "", "From " + ", ".join(f"`{s}`" for s in t["sources"]) + ".", "",
              "| " + " | ".join(h.replace("|", "\\|") for h in t["head"]) + " |", "|" + "---|" * len(t["head"])]
        L += ["| " + " | ".join(c.replace("|", "\\|") for c in r) + " |" for r in t["rows"]]
        if t["notes"]:
            L += [""] + t["notes"]
        L.append("")
    return "\n".join(L)


TEX_MATH = [("|0>", r"$|0\rangle$"), ("|1>", r"$|1\rangle$"), ("<Z>", r"$\langle Z\rangle$"), ("tau_M", r"$\tau_M$"),
            ("P_F", r"$P_F$"), ("P_B", r"$P_B$"), ("P_exact", r"$P_{\mathrm{exact}}$"), ("U-dagger", r"$U^{\dagger}$"),
            ("phi", r"$\phi$"), ("Delta", r"$\Delta$")]


def tex_cell(s):
    keep = []
    for a, b in TEX_MATH:
        if a in s:
            keep.append(b)
            s = s.replace(a, f"\x00{len(keep) - 1}\x00")
    s = (s.replace("\\", r"\textbackslash{}").replace("&", r"\&").replace("%", r"\%").replace("#", r"\#")
         .replace("_", r"\_"))
    for i, b in enumerate(keep):
        s = s.replace(f"\x00{i}\x00", b)
    return s


def to_tex(t):
    cols = "l" + "l" * (len(t["head"]) - 1)
    L = [f"% Table {t['num']}, made by notes/paper13/make_tables.py from the records (do not edit by hand)",
         r"\begin{tabular}{" + cols + "}", r"\toprule", " & ".join(tex_cell(h) for h in t["head"]) + r" \\", r"\midrule"]
    L += [" & ".join(tex_cell(c) for c in r) + r" \\" for r in t["rows"]]
    L += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(L) + "\n"


def main(argv):
    out = os.path.join(HERE, "tables.md")
    texdir = os.path.join(HERE, "tables")
    args = list(argv)
    if "--tex" in args:
        i = args.index("--tex")
        texdir = args[i + 1]
        del args[i:i + 2]
    if args:
        out = args[0]
    T = sorted(tables(), key=lambda t: t["num"])
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(to_md(T))
    os.makedirs(texdir, exist_ok=True)
    for t in T:
        with open(os.path.join(texdir, f"tab{t['num']}.tex"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(to_tex(t))
    notes = {t["num"]: t["notes"] for t in T}
    with open(os.path.join(texdir, "notes.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({str(k): v for k, v in notes.items()}, fh, indent=1)
        fh.write("\n")
    print(f"make_tables: tables 1 to {len(T)} written to {os.path.relpath(out, ROOT)} and "
          f"{os.path.relpath(texdir, ROOT)}/tab1..{len(T)}.tex")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
