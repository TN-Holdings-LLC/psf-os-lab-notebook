"""Paper 13: tables 7 to 10, made from the committed records only (no number typed in).

usage: python notes/paper13/make_tables.py [OUT.md]      (default: notes/paper13/tables.md)
Author: The Architect (workplace, 2026-12-17; home's instruction of 2026-12-17, item 5).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load(rel):
    return json.load(open(os.path.join(ROOT, rel)))


def main(out):
    L = ["# Paper 13: tables 7 to 10 (made by `make_tables.py` from the records; do not edit by hand)", ""]

    rel = "results/size-night-2026-12-11/size/score.json"
    sz = load(rel)
    L += ["## Table 7. Question 2 (the size night, 2026-12-11): interior mean (SE), Delta against n = 4 (SE), word", "",
          f"From `{rel}`. Binomial SEs; words at 2 SE as declared.", "",
          "| | A: interior mean | A: Delta | A: word | B: interior mean | B: Delta | B: word |", "|---|---|---|---|---|---|---|"]
    for lab, key in (("n = 4", "n4_mirror"), ("n = 8", "n8_mirror"), ("n = 12", "n12_mirror"), ("n = 16", "n16_mirror"),
                     ("n = 16 in blocks of 4", "n16_blocks4")):
        cells = []
        for ar in ("A", "B"):
            r = sz[f"size_{ar}_{key}"]
            cells += [f"{r['interior_mean']:.4f} ({r['se']:.4f})",
                      f"{r['delta']:+.4f} ({r['delta_se']:.4f})" if "delta" in r else "reference", r.get("word", "")]
        L.append(f"| {lab} | " + " | ".join(cells) + " |")

    rel = "results/arrow-phase-2026-12-11/phase/score.json"
    ph = load(rel)
    phis = [p["phi"] for p in ph["A_s2"]["points"]]
    L += ["", "## Table 8. The arrow-phase test (2026-12-11): D(phi) = P_F - P_B (SE) at s = 2, slopes and words", "",
          f"From `{rel}`.", "", "| phi | " + " | ".join(f"{x:+.2f}" for x in phis) + " | slope per radian (SE) | words |",
          "|---|" + "---|" * (len(phis) + 2)]
    for pl in ("A", "B"):
        r = ph[f"{pl}_s2"]
        L.append(f"| {pl} | " + " | ".join(f"{p['D']:+.3f} ({p['se']:.3f})" for p in r["points"]) +
                 f" | {r['slope']:+.3f} ({r['slope_se']:.3f}) | {r['word_moves']}; {r['word_sign']} |")
    L.append(f"\nAP-1 (D MOVES WITH THE PHASE at both places): {ph['AP_1']}.")

    rel = "results/edge-repeat-F-2026-12-12/edges/repeat.json"
    rp = load(rel)
    sc = load("results/edge-repeat-F-2026-12-12/edges/score.json")
    av = load("results/edge-repeat-F-2026-12-12/edges/avoid_edges.json")
    e2 = rp["ER2"]
    L += ["", "## Table 9. Part F, ibm_fez again (2026-12-12): ER-1, ER-2, the scan, the list", "",
          f"From `{rel}`, `edges/score.json`, `edges/avoid_edges.json`.", "", "| item | value |", "|---|---|",
          f"| ER-1 (27-28, 63-64, 102-103 in the new top quarter) | {rp['ER1_c']['word']}: " +
          ", ".join(f"{e} d {v['later_d']:+.3f}" for e, v in rp["ER1"].items()) + " |",
          f"| ER-2 (at least half of the 2026-12-07 top quarter kept) | {e2['kept']} of {e2['top']}, p = {e2['p']:.3f} "
          f"(SE {e2['se']:.3f}); at 0.4, 0.5, 0.6: {', '.join(e2['words'][k] for k in ('0.4', '0.5', '0.6'))} |",
          f"| FALLS WITH CZ | {sc['falls']} of {sc['edges']} |",
          f"| NEGATIVE AT K | {', '.join(sc['negative_at_kmax'])} |",
          f"| the list: edges (a, b, c) | {av['counts']['edges']} ({av['counts']['a']}, {av['counts']['b']}, {av['counts']['c']}) |",
          f"| low qubits (c, added after the data) | {', '.join(map(str, av['low_qubits']))} |"]

    rel = "results/avoid-pays-2026-12-14/pays/score.json"
    ap = load(rel)
    L += ["", "## Table 10. Does avoiding pay (2026-12-14): the six chains, D and AV-1", "", f"From `{rel}`.", "",
          "| chain | m (SE) | P(all 0) |", "|---|---|---|"]
    for k in ("G0", "G1", "G2", "W0", "W1", "W2"):
        r = ap["chains"][k]
        L.append(f"| {k} | {r['m']:.4f} ({r['se']:.4f}) | {r['p_all']:.3f} |")
    L += ["", f"m(G) {ap['G'][0]:.4f}, m(W) {ap['W'][0]:.4f}, D = {ap['D']:+.4f} (SE {ap['se']:.4f}): {ap['word']}; "
          f"AV-1 (G KEEPS MORE): {ap['av1']}. Beside, declared: the model's D {ap['model']['D']:+.3f}."]
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print(f"make_tables: tables 7 to 10 written to {os.path.relpath(out, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "tables.md")))
