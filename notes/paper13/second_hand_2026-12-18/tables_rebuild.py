# Second hand (home VS), paper 13, item 3: rebuild tables 1 to 11 from the records with own code,
# compare cell by cell with tables.md, and the numbers of tables.md with tables/tabN.tex.
# Author: The Architect <love.os.architect@proton.me>
#
# Rounding: the paper's rule (numbers.md): at the place shown, an exact half away from zero. A record float is
# first snapped to 12 significant digits (so 0.17049999999999998 is read as 0.1705, the count value), then rounded
# half away from zero. Where the paper's cell differs from that but equals Python's own formatting, it is listed
# as "exact half, Python rounding" and not as a wrong value.
import json, re, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

NB = Path(sys.argv[1])
OUT = Path(sys.argv[2])
R = NB / "results"


def load(p):
    return json.loads((R / p).read_text())


def rule(x, nd, sign=False):
    d = Decimal(f"{x:.12g}").quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    s = f"{abs(d):.{nd}f}"
    neg = d < 0 or (d == 0 and x < 0)
    return ("-" if neg else ("+" if sign else "")) + s


def py(x, nd, sign=False):
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


class Cell:
    """A number with both roundings, compared against the paper's text."""
    def __init__(self, x, nd, sign=False):
        self.r, self.p = rule(x, nd, sign), py(x, nd, sign)


def V(x, nd, sign=False):
    return Cell(x, nd, sign)


def render(parts, which):
    return "".join(p if isinstance(p, str) else getattr(p, which) for p in parts)


def row(*cells):
    """Each cell: a str, or a list of str / Cell pieces."""
    return [c if isinstance(c, list) else [c] for c in cells]


def quart(ds):
    s = sorted(ds)
    n = len(s)
    return [s[int(p * (n - 1))] for p in (0, 0.25, 0.5, 0.75, 1.0)]


def own_tables():
    t = {}
    dd = load("dd-night-2026-12-03b/dd/dd_side.json")["dq"]
    rows = []
    for key, lab in (("d", "DQ1 (d)"), ("de", "DQ1 (de)"), ("raw_W_excess", "DQ1 (raw W excess)")):
        x = dd["DQ1"][key]
        rows.append(row(lab, [V(x["diff"], 3, True), " (", V(x["se"], 3), ")"], x["R2"]))
    for q in ("101", "102", "103", "104"):
        x = dd["DQ2"]["R2"][q]
        rows.append(row(f"DQ2 q{q}", [V(x["diff"], 3, True), " (", V(x["se"], 3), ")"], x["word"]))
    t[1] = rows

    sp = load("split-2026-12-04/split/score.json")
    rows = []
    for q in ("101", "102", "103", "104"):
        x = sp["SQ_A"][q]
        rows.append(row(f"SQ-A q{q}", "\\|1> change over 2 tau_M", [V(x["d1"], 3, True), " (", V(x["se1"], 3), ")"], x["word"]))
    for e in ("101-102", "102-103", "103-104"):
        x = sp["SQ_B"][e]
        rows.append(row(f"SQ-B {e}", "d over 16 CZ", [V(x["d"], 3, True), " (", V(x["se"], 3), ")"], x["word"]))
    for q in ("101", "102", "103", "104", "pooled"):
        x = sp["SQ_A2"][q]
        lab = f"SQ-A' q{q}" if q != "pooled" else "SQ-A' pooled"
        rows.append(row(lab, "DD minus no DD", [V(x["d"], 3, True), " (", V(x["se"], 3), ")"], x["word"]))
    t[2] = rows

    def scan(score_p, avoid_p, key_edge, label_edge):
        sc, av = load(score_p), load(avoid_p)
        r0 = next(r for r in sc["rows"] if r["edge"] == key_edge)
        q = quart([r["d"] for r in sc["rows"]])
        c = av["counts"]
        rows = [row("scored edges", str(sc["edges"])),
                row("FALLS WITH CZ", f"{sc['falls']} of {sc['edges']}"),
                row("NEGATIVE AT K", ", ".join(sc["negative_at_kmax"])),
                row(label_edge, [V(r0["d"], 3, True), " (", V(r0["se"], 3), f"), {r0['word']}, ",
                                 V(r0["mean_z_at_kmax"], 4, True)]),
                row("d: lowest, quarter, median, three quarters, highest",
                    sum(([V(v, 3, False)] + ([", "] if i < 4 else []) for i, v in enumerate(q)), [])),
                row("the list: edges (a, b, c)", f"{c['edges']} ({c['a']}, {c['b']}, {c['c']})"),
                row("low qubits (c, added after the data)", ", ".join(map(str, av["low_qubits"])))]
        return rows
    t[3] = scan("edge-scan-2026-12-07/edges/score.json", "edge-scan-2026-12-07/avoid_edges.json", "102-103",
                "ES-1: 102-103, d (SE), word, mean <Z> at k = 16")

    ar = load("arrow-night-2026-12-09/arrow/score.json")
    t[4] = [row(f"{p}, s = {s}", [V(ar[f"{p}_s{s}"]["p_F"], 4)], [V(ar[f"{p}_s{s}"]["p_B"], 4)],
                [V(ar[f"{p}_s{s}"]["D"], 3, True), " (", V(ar[f"{p}_s{s}"]["se"], 3), ")"], ar[f"{p}_s{s}"]["word"])
            for p in "AB" for s in (1, 2, 4)]

    ph = load("arrow-phase-2026-12-11/phase/score.json")
    rows = []
    for i in range(7):
        a, b = ph["A_s2"]["points"][i], ph["B_s2"]["points"][i]
        assert a["phi"] == b["phi"]
        rows.append(row(f"{a['phi']:+.2f}", [V(a["D"], 3, True), " (", V(a["se"], 3), ")"],
                        [V(b["D"], 3, True), " (", V(b["se"], 3), ")"]))
    rows.append(row("slope per radian (SE)", [V(ph["A_s2"]["slope"], 3, True), " (", V(ph["A_s2"]["slope_se"], 3), ")"],
                    [V(ph["B_s2"]["slope"], 3, True), " (", V(ph["B_s2"]["slope_se"], 3), ")"]))
    rows.append(row("word (moves)", ph["A_s2"]["word_moves"], ph["B_s2"]["word_moves"]))
    rows.append(row("word (sign)", ph["A_s2"]["word_sign"], ph["B_s2"]["word_sign"]))
    t[5] = rows

    rt = load("return-night-2026-12-10/ret/score.json")["rows"]
    rows = []
    for st, lab in (("alt01", "0101..."), ("alt10", "1010..."), ("zeros", "00...0")):
        x = rt[f"ret_{st}_readout"]
        rows.append(row(lab, "readout (s = 0)", [V(x["p"], 3), " (", V(x["se"], 3), ")"], "", "", ""))
        for s in (1, 2, 4, 6, 8):
            x = rt[f"ret_{st}_s{s}"]
            rows.append(row(lab, f"s = {s}", [V(x["p"], 3), " (", V(x["se"], 3), ")"], [V(x["p_exact"], 3)],
                            [V(x["model_low"], 3), " to ", V(x["model_high"], 3)], x["word"]))
    t[6] = rows

    sz = load("size-night-2026-12-11/size/score.json")
    rows = []
    for a in "AB":
        for key, lab in (("n4_mirror", "4"), ("n8_mirror", "8"), ("n12_mirror", "12"), ("n16_mirror", "16"),
                         ("n16_blocks4", "16 in blocks of 4")):
            x = sz[f"size_{a}_{key}"]
            if key == "n4_mirror":
                rows.append(row(a, lab, [V(x["interior_mean"], 4), " (", V(x["se"], 4), ")"], "reference", ""))
            else:
                rows.append(row(a, lab, [V(x["interior_mean"], 4), " (", V(x["se"], 4), ")"],
                                [V(x["delta"], 4, True), " (", V(x["delta_se"], 4), ")"], x["word"]))
    t[7] = rows

    tw = load("twirl-arrow-2026-12-17/twirl/score.json")
    rows = []
    for p in "AB":
        x = tw[f"{p}_s2"]
        for arm in ("plain", "twirled"):
            y = x[arm]
            diff = [V(x["diff"], 4, True), " (", V(x["se_diff"], 4), ")"] if arm == "twirled" else ""
            word = f"TW-1: {x['word_TW1']}" if arm == "plain" else f"TW-2: {x['word_TW2']}"
            rows.append(row(p, arm, [V(y["p_F"], 4)], [V(y["p_B"], 4)], [V(y["D"], 4, True), " (", V(y["se"], 4), ")"],
                            diff, word))
    t[8] = rows

    t[9] = scan("edge-repeat-K-2026-12-09/edges_kingston/score.json",
                "edge-repeat-K-2026-12-09/edges_kingston/avoid_edges.json", "37-45", "37-45: d (SE), word, mean <Z> at k = 16")

    rp = load("edge-repeat-F-2026-12-12/edges/repeat.json")
    sf = load("edge-repeat-F-2026-12-12/edges/score.json")
    af = load("edge-repeat-F-2026-12-12/edges/avoid_edges.json")
    er1 = sorted(rp["ER1"].items(), key=lambda kv: -kv[1]["later_d"])
    er1_parts = [rp["ER1_c"]["word"] + ": "]
    for i, (e, v) in enumerate(er1):
        er1_parts += [f"{e} d ", V(v["later_d"], 3, True)] + ([", "] if i < len(er1) - 1 else [])
    e2 = rp["ER2"]
    c = af["counts"]
    t[10] = [row("ER-1 (27-28, 63-64, 102-103 in the new top quarter)", er1_parts),
             row("ER-2 (at least half of the 2026-12-07 top quarter kept)",
                 [f"{e2['kept']} of {e2['top']}, p = ", V(e2["p"], 3), " (SE ", V(e2["se"], 3), "); at 0.4, 0.5, 0.6: "
                  + ", ".join(e2["words"][k] for k in ("0.4", "0.5", "0.6"))]),
             row("FALLS WITH CZ", f"{sf['falls']} of {sf['edges']}"),
             row("NEGATIVE AT K", ", ".join(sf["negative_at_kmax"])),
             row("the list: edges (a, b, c)", f"{c['edges']} ({c['a']}, {c['b']}, {c['c']})"),
             row("low qubits (c, added after the data)", ", ".join(map(str, af["low_qubits"])))]

    av = load("avoid-pays-2026-12-14/pays/score.json")
    t[11] = [row(k, [V(v["m"], 4), " (", V(v["se"], 4), ")"], [V(v["p_all"], 3)]) for k, v in av["chains"].items()]
    t["11_note"] = [f"m(G) {rule(av['G'][0], 4)}, m(W) {rule(av['W'][0], 4)}, D = {rule(av['D'], 4, True)} "
                    f"(SE {rule(av['se'], 4)}): {av['word']}; AV-1 (G KEEPS MORE): {av['av1']}. "
                    f"Beside, declared: the model's D {rule(av['model']['D'], 3, True)}."]
    return t


def paper_tables(md):
    secs = {}
    cur = None
    for line in md.splitlines():
        m = re.match(r"## Table (\d+)\.", line)
        if m:
            cur = int(m.group(1))
            secs[cur] = {"rows": [], "text": []}
            continue
        if cur is None:
            continue
        if line.startswith("|"):
            cells = [c.strip().replace("\x00", "\\|") for c in line.replace("\\|", "\x00").strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue
            secs[cur]["rows"].append(cells)
        elif line.strip():
            secs[cur]["text"].append(line.strip())
    for k in secs:
        secs[k]["rows"] = secs[k]["rows"][1:]   # drop the header row
    return secs


def main():
    pt = paper_tables((NB / "notes/paper13/tables.md").read_text())
    own = own_tables()
    out, lines = {}, []
    for n in range(1, 12):
        rows_o, rows_p = own[n], pt[n]["rows"]
        diffs, halves = [], []
        if len(rows_o) != len(rows_p):
            diffs.append(f"row count own {len(rows_o)} paper {len(rows_p)}")
        for ro, rp in zip(rows_o, rows_p):
            if len(ro) != len(rp):
                diffs.append(f"cells own {len(ro)} paper {len(rp)}: {rp}")
                continue
            for co, cp in zip(ro, rp):
                r_, p_ = render(co, "r"), render(co, "p")
                if cp == r_:
                    continue
                if cp == p_:
                    halves.append(f"{rp[0]}: paper '{cp}', rule '{r_}'")
                else:
                    diffs.append(f"{rp[0]}: paper '{cp}', own '{r_}'")
        out[n] = {"rows": len(rows_p), "differ": diffs, "exact_half_python_rounding": halves}
        lines.append(f"Table {n}: {len(rows_p)} rows; differ {len(diffs)}; exact half rounded the Python way {len(halves)}")
        lines += [f"   DIFFER {d}" for d in diffs] + [f"   half  {h}" for h in halves]
    note_ok = own["11_note"][0] in pt[11]["text"]
    lines.append(f"Table 11 note line equals own: {note_ok}")
    out["11_note_equal"] = note_ok

    # tables.md numbers against tabN.tex numbers (as multisets of numeric tokens).
    num = re.compile(r"[+-]?\d+\.\d+")
    lines.append("")
    for n in range(1, 12):
        sec = pt[n]
        md_nums = sorted(num.findall(" ".join(" | ".join(r) for r in sec["rows"]) + " " + " ".join(sec["text"])))
        tex = (NB / f"notes/paper13/tables/tab{n}.tex").read_text().replace("$-$", "-").replace("$+$", "+")
        tex = tex.replace("{-}", "-").replace("--", "-")
        tex_nums = sorted(num.findall(tex))
        strip = lambda xs: sorted(x.lstrip("+") for x in xs)
        same = strip(md_nums) == strip(tex_nums)
        out[f"tex{n}_same_numbers"] = same
        lines.append(f"tab{n}.tex decimals same as tables.md table {n}: {same} ({len(md_nums)} / {len(tex_nums)})")
        if not same:
            lines.append(f"   md only {sorted(set(strip(md_nums)) - set(strip(tex_nums)))}  tex only {sorted(set(strip(tex_nums)) - set(strip(md_nums)))}")
    (OUT / "tables_rebuild.json").write_text(json.dumps(out, indent=1) + "\n")
    (OUT / "tables_rebuild.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
