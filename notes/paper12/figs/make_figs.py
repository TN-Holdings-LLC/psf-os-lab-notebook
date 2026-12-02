"""Paper 12: figures 1 to 4 and tables 1 to 4, rebuilt from the records alone (workplace Claude, 2026-12-02; author
The Architect). Every plotted or tabled value is written to notes/paper12/fig_data.csv with its source file and field,
as paper 11 did. Markers differ in shape and fill (not only in colour), so the figures read in black and white.

  python notes/paper12/figs/make_figs.py            (from the notebook root; writes notes/paper12/figs/*.pdf, *.tex
                                                     and notes/paper12/fig_data.csv)
"""
import csv
import json
import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

matplotlib.rcParams["pdf.fonttype"] = 42      # TrueType in the PDF, not Type 3 (the workplace VS, 2026-12-02)
matplotlib.rcParams["ps.fonttype"] = 42
# Figures are drawn at the printed width (the text width, 6.5 in), so the sizes below are the printed sizes; no text
# smaller than 6.5 pt (home's reading of 2026-12-02: the ticks and legends were too small to read in print).
W_IN = 6.5
matplotlib.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 7,
                            "ytick.labelsize": 7, "legend.fontsize": 7})

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.join(ROOT, "notes", "paper12", "figs")
R = "results/"
NIGHTS = [  # label, folder, device, scores3, scores4/5
    ("11-24", "ohm-ruler-night-2026-11-24", "fez", "or/scores.json", None),
    ("11-25", "ohm-ruler3-night-2026-11-25", "fez", "or3/scores3.json", None),
    ("11-26", "ohm-ruler4-night-2026-11-26", "fez", "or4/scores3.json", "or4/scores4.json"),
    ("11-27", "ohm-ruler5-night-2026-11-27", "kingston", "or5/scores3.json", "or5/scores5.json"),
    ("11-30", "ohm-ruler7-night-2026-11-30", "kingston", "or7/scores3.json", "or7/scores5.json"),
    ("12-01", "ohm-ruler6-night-2026-12-01", "fez", "or6/scores3.json", "or6/scores5.json"),
]
MARK = {"11-24": "o", "11-25": "s", "11-26": "^", "11-27": "D", "11-30": "v", "12-01": "P"}
ARMS, TS = ("A0", "A1", "A2"), (1, 3, 4)
ROWS = []


def rec(fig, panel, series, x, y, err, src, field):
    ROWS.append(dict(figure=fig, panel=panel, series=series, x=x, y="" if y is None else f"{y:.3f}" if
                     isinstance(y, float) else y, err="" if err is None else f"{err:.3f}", source=src, field=field))


def load(path):
    return json.load(open(os.path.join(ROOT, path)))


def cell(arm, t):
    return f"{arm}_t{t}_L"


def style(night):
    dev = dict(NIGHTS_D)[night]
    return dict(marker=MARK[night], mfc="black" if dev == "fez" else "white", mec="black", color="black", ls="none",
                ms=5)


NIGHTS_D = [(n[0], n[2]) for n in NIGHTS]


def s3(n):
    return load(R + n[1] + "/" + n[3])


def s5(n):
    return load(R + n[1] + "/" + n[4]) if n[4] else None


# --------------------------------------------------------------------------------------------- figure 1
def fig1():
    f, axs = plt.subplots(1, 3, figsize=(W_IN, 2.9), sharey=False)
    for ax, t in zip(axs, TS):
        note_top = None
        for k, n in enumerate(NIGHTS):
            S = s3(n)["cells"]
            xs, ys, es = [], [], []
            for i, arm in enumerate(ARMS):
                c = S.get(cell(arm, t))
                if not c:
                    continue
                y = c["W_excess"]
                e = c["W_excess_2se"] if "W_excess_2se" in c else 2 * c["W_excess_se"]
                fld = "W_excess_2se" if "W_excess_2se" in c else "2 x W_excess_se"
                xs.append(i + (k - 2.5) * 0.11)
                ys.append(y)
                es.append(e)
                rec("1", f"t={t}", n[0], arm, y, e, R + n[1] + "/" + n[3], f"cells.{cell(arm, t)}.W_excess, {fld}")
                if c.get("W") == "DOES NOT READ":
                    # directly above its own error bar, clear of the other nights' markers (home, 2026-12-02)
                    ax.annotate("does not\nread", (xs[-1], y + e), textcoords="offset points", xytext=(0, 3),
                                fontsize=7, ha="center", va="bottom")
                    note_top = (y + e) * 1.22
            ax.errorbar(xs, ys, yerr=es, label=f"{n[0]} ({n[2]})", **style(n[0]), elinewidth=0.6, capsize=1.5)
        ax.axhline(0, color="black", lw=0.5)
        if note_top is not None:
            ax.set_ylim(top=note_top)
        ax.set_xticks(range(3), ARMS)
        ax.set_title(f"t = {t}")
    axs[0].set_ylabel("raw W minus exact W (2 SE)")
    h, lab = axs[0].get_legend_handles_labels()
    f.legend(h, lab, frameon=False, loc="lower center", ncol=3)
    f.tight_layout(rect=(0, 0.14, 1, 1))
    f.savefig(os.path.join(OUT, "fig1_raw_window.pdf"))
    plt.close(f)


# --------------------------------------------------------------------------------------------- table 1
RULERS = [("(a)", "a"), ("(b)", "b"), ("(b')", "b_out"), ("(c)", "c"), ("(d)", "d"), ("(d1)", "d1"), ("(e)", "e"), ("(de)", "de"),
          ("(a')", "a_prime")]


def word_of(n, c, key):
    """The t-quantile word of ruler `key` in cell c on night n, or None where the night did not run it."""
    S = s3(n)["cells"][c]
    if n[0] == "11-24":
        w = S.get(f"ruler_{key}") if key in ("a", "b") else None
        return w, R + n[1] + "/" + n[3], f"cells.{c}.ruler_{key}"
    if key in S.get("rulers", {}):
        return S["rulers"][key]["words"]["t"], R + n[1] + "/" + n[3], f"cells.{c}.rulers.{key}.words.t"
    L = s5(n)
    if L and key in L["cells"].get(c, {}) and isinstance(L["cells"][c][key], dict):
        return L["cells"][c][key]["words"]["t"], R + n[1] + "/" + n[4], f"cells.{c}.{key}.words.t"
    return None, "", ""


def tab1():
    lines = []
    for lab, key in RULERS:
        row = [lab]
        for n in NIGHTS:
            ws = [word_of(n, cell(a, t), key) for a in ARMS for t in (3, 4)]
            if all(w[0] is None for w in ws):
                row.append("-")
                rec("T1", lab, n[0], "t>=3", "-", None, "", "not run that night")
                continue
            k = sum(w[0] == "AGREES" for w in ws)
            row.append(f"{k}/6")
            rec("T1", lab, n[0], "t>=3", f"{k}/6", None, ws[0][1], ws[0][2].replace(cell("A0", 3), "<cell t>=3>"))
        lines.append(" & ".join(row) + r" \\")
    head = r"ruler & " + " & ".join(f"{n[0]} ({n[2]})" for n in NIGHTS) + r" \\"
    write_tab("tab1_rulers.tex", "l" + "c" * len(NIGHTS), head, lines)


def write_tab(name, cols, head, lines):
    with open(os.path.join(OUT, name), "w", newline="\n", encoding="utf-8") as f:     # LF on every machine
        f.write("\\begin{tabular}{" + cols + "}\n\\toprule\n" + head + "\n\\midrule\n" + "\n".join(lines) +
                "\n\\bottomrule\n\\end{tabular}\n")


# --------------------------------------------------------------------------------------------- figure 2
def dry_rows():
    """(ruler, t) -> AGREES share (%) in the cases none, ro1, ro2, bo04, from the fifth night's declared table."""
    src = "prereg/ohm_ruler5_night_2026-11-27.md"
    out = {}
    for ln in open(os.path.join(ROOT, src), encoding="utf-8"):
        m = re.match(r"\| \((d|de)\) \| (\d) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|", ln)
        if m:
            out[(m.group(1), int(m.group(2)))] = [int(m.group(k)) for k in (3, 4, 5, 6)]
    return out, src


def fig2():
    use = [n for n in NIGHTS if n[4]]
    f, grid = plt.subplots(2, 3, figsize=(W_IN, 4.8))
    axs = list(grid.flat)
    axs[len(use) + 1].axis("off")
    axs = axs[:len(use) + 1]
    for ax, n in zip(axs, use):
        S, L = s3(n)["cells"], s5(n)["cells"]
        for j, (lab, key, mk, fill) in enumerate((("(d)", "d", "o", "white"), ("(de)", "de", "s", "black"))):
            xs, ys, es = [], [], []
            for i, (arm, t) in enumerate([(a, t) for t in TS for a in ARMS]):
                c = cell(arm, t)
                r = S[c]["rulers"]["d"] if key == "d" else L[c]["de"]
                if r.get("d") is None:
                    continue
                xs.append(i + (j - 0.5) * 0.3)
                ys.append(r["d"])
                es.append(r["t_se"])
                rec("2", n[0], lab, c, r["d"], r["t_se"], R + n[1] + "/" + (n[3] if key == "d" else n[4]),
                    f"cells.{c}." + ("rulers.d" if key == "d" else "de") + ".d, t_se")
            ax.errorbar(xs, ys, yerr=es, marker=mk, mfc=fill, mec="black", color="black", ls="none", ms=4,
                        elinewidth=0.6, capsize=1.5, label=lab)
        ax.axhline(0, color="black", lw=0.5)
        ax.set_xticks(range(9), [a for t in TS for a in ARMS], fontsize=6.5)
        for g, t in enumerate(TS):                 # the depth under each group of three arms
            ax.text(3 * g + 1, -0.13, f"t = {t}", transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=7)
            if g:
                ax.axvline(3 * g - 0.5, color="grey", lw=0.4, ls=":")
        ax.set_title(f"{n[0]} ({n[2]})")
    axs[0].set_ylabel("ruler W minus exact W\n(t width)")
    axs[3].set_ylabel("ruler W minus exact W\n(t width)")
    axs[0].legend(frameon=False)
    D, src = dry_rows()
    ax = axs[-1]
    cases = ["none", "ro1", "ro2", "bo04"]
    for j, (lab, key, hatch) in enumerate((("(d)", "d", ""), ("(de)", "de", "////"))):
        vals = D[(key, 3)]
        ax.bar([i + (j - 0.5) * 0.38 for i in range(4)], vals, width=0.36, color="white", edgecolor="black",
               hatch=hatch, label=lab)
        for c_, v in zip(cases, vals):
            rec("2", "dry runs t=3", lab, c_, v, None, src, f"expected-word table, ({key}) t = 3")
    ax.set_xticks(range(4), cases)
    ax.set_ylabel("AGREES share (%)")
    ax.set_title("dry runs, t = 3")
    ax.set_ylim(0, 100)                            # a share: the axis ends at 100 % (home, 2026-12-02)
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.05, 0.5), title="dry runs", title_fontsize=7)
    f.tight_layout()
    f.savefig(os.path.join(OUT, "fig2_readout_half.pdf"))
    plt.close(f)


# --------------------------------------------------------------------------------------------- figure 3
TWIRL = "notes/twirl_dry_2026-11-27/table_nf_coh.md"


def twirl_rows():
    out = {}
    for ln in open(os.path.join(ROOT, TWIRL), encoding="utf-8"):
        cells = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(cells) > 16 and cells[1] == "3" and cells[0].startswith(("nf_", "coh")):
            setting, tw = cells[0].split("_")
            theta = 0.0 if setting == "nf" else float(setting[3:])
            out[(tw, theta)] = dict(d=float(cells[-3]), de=float(cells[-2]), e=float(cells[-1]))
    return out


def fig3():
    use = [n for n in NIGHTS if n[0] != "11-24"]
    keys = [("(b)", "b"), ("(c)", "c"), ("(d)", "d"), ("(de)", "de"), ("(a')", "a_prime")]
    f, grid = plt.subplots(2, 2, figsize=(W_IN, 5.0))
    axs = list(grid.flat)
    for ax, arm in zip(axs, ARMS):
        c = cell(arm, 3)
        for k, n in enumerate(use):
            xs, ys, es = [], [], []
            for i, (lab, key) in enumerate(keys):
                S = s3(n)["cells"][c]
                r = S["rulers"].get(key) if key in S.get("rulers", {}) else (s5(n)["cells"][c].get(key) if n[4] else None)
                if not r or r.get("d") is None:
                    continue
                xs.append(i + (k - 2) * 0.13)
                ys.append(r["d"])
                es.append(r["t_se"])
                src = R + n[1] + "/" + (n[3] if key in S.get("rulers", {}) else n[4])
                rec("3", f"{arm} t=3", n[0], lab, r["d"], r["t_se"], src, f"cells.{c} {key} d, t_se")
            ax.errorbar(xs, ys, yerr=es, label=f"{n[0]} ({n[2]})", **style(n[0]), elinewidth=0.5, capsize=1.2)
        ax.axhline(0, color="black", lw=0.5)
        ax.set_xticks(range(len(keys)), [k[0] for k in keys])
        ax.set_title(f"{arm}, t = 3")
    axs[0].set_ylabel("ruler W minus exact W (t width)")
    axs[2].set_ylabel("ruler W minus exact W (t width)")
    h, lab = axs[0].get_legend_handles_labels()
    T = twirl_rows()
    ax = axs[3]
    for tw, mk, fill in (("twnone", "o", "black"), ("twmirror", "s", "white"), ("twall", "^", "black")):
        th = sorted(th for (w, th) in T if w == tw)
        for key, ls in (("d", "-"), ("de", "--")):
            ys = [T[(tw, x)][key] for x in th]
            ax.plot(th, ys, ls=ls, marker=mk, mfc=fill, mec="black", color="black", ms=4, lw=0.7,
                    label=f"({key}) {tw[2:]}")
            for x, y in zip(th, ys):
                rec("3", "twirl dry runs t=3", f"({key}) {tw}", x, y, None, TWIRL, f"row {('nf' if x == 0 else f'coh{x:.2f}')}_{tw} t=3, d of ({key})")
    th = sorted(th for (w, th) in T if w == "twall")
    ys = [T[("twall", x)]["e"] for x in th]
    ax.plot(th, ys, ls=":", marker="x", color="black", ms=4, lw=0.7, label="(e) all")
    for x, y in zip(th, ys):
        rec("3", "twirl dry runs t=3", "(e) twall", x, y, None, TWIRL, f"row {('nf' if x == 0 else f'coh{x:.2f}')}_twall t=3, d of (e)")
    ax.axhline(0, color="black", lw=0.5)
    ax.set_xlabel("fixed ZZ angle after every CZ (rad)")
    ax.set_title("dry runs: twirl")
    ax.legend(frameon=False, ncol=2, loc="upper left", fontsize=6.5, handlelength=2.6)
    f.legend(h, lab, frameon=False, loc="lower center", ncol=5)
    f.tight_layout(rect=(0, 0.06, 1, 1))
    f.savefig(os.path.join(OUT, "fig3_t3_lean.pdf"))
    plt.close(f)


# --------------------------------------------------------------------------------------------- figure 4
def qubits(n):
    p = os.path.join(ROOT, R + n[1], "qubits.csv")
    return list(csv.DictReader(open(p))) if os.path.exists(p) else None


def fig4():
    groups = [("fez", [n for n in NIGHTS if n[2] == "fez" and qubits(n)]),
              ("kingston", [n for n in NIGHTS if n[2] == "kingston" and qubits(n)])]
    f, axs = plt.subplots(3, 1, figsize=(W_IN, 6.4), gridspec_kw=dict(height_ratios=[1, 1, 1.5]))
    for ax, (dev, ns) in zip(axs, groups):
        phys = sorted({int(r["physical"]) for n in ns for r in qubits(n) if r["t"] == "4"})
        for k, n in enumerate(ns):
            Q = [r for r in qubits(n) if r["t"] == "4"]
            for q in phys:
                rs = [r for r in Q if int(r["physical"]) == q]
                if not rs:
                    continue
                lo = min(float(r["mirror_z"]) for r in rs)
                low = any(r["MIRROR_LOW"] == "True" for r in rs)
                rlow = any(r["R_LOW"] == "True" for r in rs)
                g = min(max(lo, 0.0), 1.0)                   # grey level: the value clipped to [0, 1]
                ax.scatter(phys.index(q), k, s=60, c=[[g, g, g]], marker="s", edgecolors="black", linewidths=0.3)
                if low:
                    ax.scatter(phys.index(q), k, s=30, marker="x", c="white" if g < 0.5 else "black", linewidths=0.9)
                if rlow:
                    ax.scatter(phys.index(q), k + 0.36, s=12, marker="v", c="black")
                rec("4", dev, n[0], q, lo, None, R + n[1] + "/qubits.csv",
                    "min over arms of mirror_z at t=4" + ("; MIRROR_LOW" if low else "") + ("; R_LOW" if rlow else ""))
        ax.set_yticks(range(len(ns)), [n[0] for n in ns])
        ax.set_xticks(range(len(phys)), phys, rotation=90)
        ax.set_ylim(-0.6, len(ns) - 0.2)
        ax.set_xlabel("physical qubit")
        ax.set_title(f"{dev}: |0> mirror at t = 4, lowest over arms (dark = low); x = MIRROR_LOW, "
                     "triangle = R_LOW")
    ax = axs[2]
    fez = [n for n in NIGHTS if n[2] == "fez" and qubits(n)]
    xs = 0
    labels = []
    for n in fez:
        for t in (3, 4):
            for arm in ARMS:
                rs = [r for r in qubits(n) if r["t"] == str(t) and r["arm"] == arm and r["physical"] == "104"]
                if not rs:
                    continue
                r = rs[0]
                for key, mk, fill in (("mirror_z", "o", "black"), ("r_q", "s", "white"), ("e_q", "^", "white")):
                    if r.get(key) not in (None, ""):
                        ax.plot([xs], [float(r[key])], marker=mk, mfc=fill, mec="black", ls="none", ms=4,
                                label=key if xs == 0 else None)
                        rec("4", "physical 104", n[0], f"{arm} t={t}", float(r[key]), None, R + n[1] + "/qubits.csv",
                            f"physical 104, {arm}, t={t}, {key}")
                labels.append(f"{n[0]}\n{arm} t{t}")
                xs += 1
    ax.set_xticks(range(len(labels)), labels, rotation=90)
    lo = min([0.0] + [float(r["y"]) for r in ROWS if r["figure"] == "4" and r["panel"] == "physical 104"])
    ax.set_ylim(lo - 0.05, 1.05)                  # the negative values of 104 are drawn (the workplace VS, 2026-12-02)
    ax.axhline(0, color="black", lw=0.4)
    ax.set_title("physical 104 (fez): mirror_z, r_q, e_q per night, arm and depth")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(0.0, 0.42), ncol=3)
    f.tight_layout()
    f.savefig(os.path.join(OUT, "fig4_qubit_record.pdf"))
    plt.close(f)


# --------------------------------------------------------------------------------------------- tables 2 to 4
SHORT = {"WINDOW SHRINKS LESS": "LESS", "WINDOW SHRINKS MORE": "MORE", "NOT SEEN": "NOT SEEN"}


def tab2():
    use = [n for n in NIGHTS if n[0] != "11-24"]
    lines = []
    for t in (3, 4):
        for arm in ARMS:
            c = cell(arm, t)
            row = [f"{arm} t={t}"]
            for n in use:
                a = s3(n).get("direction", {}).get(c, {}).get("word")
                ap = s5(n)["direction"].get(c, {}).get("judged_a_prime", {}).get("word") if n[4] else None
                row.append(f"{SHORT.get(a, a or '-')} / {SHORT.get(ap, ap or '-')}")
                rec("T2", c, n[0], "rho_a / rho_a'", f"{a} / {ap}", None, R + n[1] + "/" + n[3] + (" and " + n[4] if n[4] else ""),
                    f"direction.{c}.word / direction.{c}.judged_a_prime.word")
            lines.append(" & ".join(row) + r" \\")
    write_tab("tab2_direction.tex", "l" + "c" * len(use), "cell & " + " & ".join(f"{n[0]}" for n in use) + r" \\",
              lines)


def tab3():
    src = "notes/calib_compare_2026-11-26/tables.md"
    lines = []
    for ln in open(os.path.join(ROOT, src), encoding="utf-8"):
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(c) == 11 and c[1] == "all" and c[0] in ("mirror_low", "scan_listed", "sentinel_dead", "r_low") \
                and c[4] in ("readout_error", "T1", "T2", "cz", "any"):
            lines.append(c)
    kinds = ["mirror_low", "r_low", "scan_listed", "sentinel_dead"]
    cols = ["readout_error", "T1", "T2", "cz", "any"]
    out = []
    for k in kinds:
        row = [k.replace("_", r"\_")]
        for col in cols:
            m = [c for c in lines if c[0] == k and c[4] == col]
            v = m[0][8] if m else "-"
            row.append(v)
            rec("T3", k, col, "hit / chance", v, None, src, "section 1, column hit / chance")
        miss = [c for c in lines if c[0] == k and c[4] == "any"]
        row.append(miss[0][9] if miss else "-")
        rec("T3", k, "any", "IBM miss", miss[0][9] if miss else "-", None, src, "section 1, column IBM miss (any)")
        out.append(" & ".join(row) + r" \\")
    write_tab("tab3_calibration.tex", "lcccccc", r"kind & readout & T1 & T2 & CZ & any & IBM miss (any) \\", out)


def tab4():
    src = R + "ohm-ruler6-night-2026-12-01/side_by_side/pooled.csv"
    P = list(csv.DictReader(open(os.path.join(ROOT, src))))
    lines = []
    for t in (1, 3, 4):
        for arm in ARMS:
            c = cell(arm, t)
            row = [f"{arm} t={t}"]
            for dev in ("ibm_fez", "ibm_kingston"):
                for key in ("de", "a_prime"):
                    m = [p for p in P if p["group"].startswith(dev) and p["cell"] == c and p["ruler"] == key]
                    if not m:
                        row.append("-")
                        continue
                    p = m[0]
                    row.append(f"{float(p['d_pooled']):+.3f} ({float(p['d_pooled_se']):.3f}); {float(p['night_diff_over_se']):.2f}")
                    rec("T4", c, f"{dev} {key}", "d_pooled (se); night diff / shot error", p["d_pooled"],
                        float(p["d_pooled_se"]), src, f"{p['group']} {c} {key}: d_pooled, d_pooled_se, night_diff_over_se")
            lines.append(" & ".join(row) + r" \\")
    head = (r"cell & fez (de) & fez (a') & kingston (de)$^{*}$ & kingston (a')$^{*}$ \\")
    write_tab("tab4_two_devices.tex", "lcccc", head, lines)


def main():
    os.makedirs(OUT, exist_ok=True)
    fig1()
    tab1()
    fig2()
    fig3()
    fig4()
    tab2()
    tab3()
    tab4()
    p = os.path.join(ROOT, "notes", "paper12", "fig_data.csv")
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["figure", "panel", "series", "x", "y", "err", "source", "field"],
                           lineterminator="\n")                       # LF, as every committed text file
        w.writeheader()
        w.writerows(ROWS)
    print(f"{len(ROWS)} rows -> notes/paper12/fig_data.csv; figures and tables -> notes/paper12/figs/")


if __name__ == "__main__":
    main()
