"""Paper 13: figures 1 to 10, made from the committed records only (no number typed in).

usage: python notes/paper13/make_figures.py [OUT_DIR]      (default: notes/paper13/figures)
Needs matplotlib. Author: The Architect (workplace, 2026-12-16; home's instruction of 2026-12-16d, paper 13 item 4).
2026-12-17 (handover, item 2): figures 1 to 5 added and every figure also written as PDF (for paper13.tex). Figure 3
places the qubits from the device record's couplers only (rows of the heavy-hex graph found by walking the record).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load(rel):
    return json.load(open(os.path.join(ROOT, rel)))


def main(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    matplotlib.rcParams.update({"font.size": 9, "svg.hashsalt": "paper13", "figure.dpi": 150})
    os.makedirs(out, exist_ok=True)
    made = []
    _figures_1_to_5(plt, out, made)

    # Figure 6: question 3's D against s, the device beside the CZ-wise turn (computation)
    sc = load("results/arrow-night-2026-12-09/arrow/score.json")
    cz = load("notes/coherent_cz_2026-12-17/out_2026-12-16.json")
    S = [1, 2, 4]
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    for pl, mk in (("A", "o"), ("B", "s")):
        ax.errorbar(S, [sc[f"{pl}_s{s}"]["D"] for s in S], yerr=[2 * sc[f"{pl}_s{s}"]["se"] for s in S], marker=mk,
                    capsize=3, label=f"device, place {pl} (2 SE)")
    for eps, ls in (("0.05", "--"), ("0.1", ":")):
        ax.plot(S, [cz["plain"][f"both_{eps}_s{s}"]["D"] for s in S], ls, color="grey",
                label=f"Z turn {eps} on every CZ (computation)")
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks(S)
    ax.set_xlabel("Trotter steps s")
    ax.set_ylabel("D = $P_F - P_B$")
    ax.set_ylim(-0.30, 0.02)
    ax.legend(fontsize=6.5, loc="lower right")
    fig.tight_layout()
    made.append(_save(fig, out, "figure6_q3_two_explanations"))
    plt.close(fig)

    # Figure 7: the arrow-phase test, D against phi
    ph = load("results/arrow-phase-2026-12-11/phase/score.json")
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    for pl, mk in (("A", "o"), ("B", "s")):
        pts = ph[f"{pl}_s2"]["points"]
        ax.errorbar([p["phi"] for p in pts], [p["D"] for p in pts], yerr=[2 * p["se"] for p in pts], marker=mk,
                    capsize=3, label=f"place {pl} (2 SE)")
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xlabel("added phase phi (radians)")
    ax.set_ylabel("D = $P_F - P_B$ (s = 2)")
    ax.legend(fontsize=7)
    fig.tight_layout()
    made.append(_save(fig, out, "figure7_arrow_phase"))
    plt.close(fig)

    # Figure 8: question 2, interior mean against n
    sz = load("results/size-night-2026-12-11/size/score.json")
    N = [4, 8, 12, 16]
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    for ar, mk in (("A", "o"), ("B", "s")):
        ax.errorbar(N, [sz[f"size_{ar}_n{n}_mirror"]["interior_mean"] for n in N],
                    yerr=[2 * sz[f"size_{ar}_n{n}_mirror"]["se"] for n in N], marker=mk, capsize=3,
                    label=f"arrangement {ar} (2 SE)")
        b = sz[f"size_{ar}_n16_blocks4"]
        ax.errorbar([16.4], [b["interior_mean"]], yerr=[2 * b["se"]], marker=mk, mfc="white", capsize=3, color="grey")
    ax.set_xticks(N)
    ax.set_xlabel("chain length n (open marker: n = 16 in blocks of 4)")
    ax.set_ylabel("interior mean P(0) on the mirror")
    ax.legend(fontsize=7)
    fig.tight_layout()
    made.append(_save(fig, out, "figure8_size"))
    plt.close(fig)

    # Figure 10 (figure 9 before 2026-12-18 d): does avoiding pay, m per chain
    ap = load("results/avoid-pays-2026-12-14/pays/score.json")
    ks = ["G0", "G1", "G2", "W0", "W1", "W2"]
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    ax.errorbar(range(6), [ap["chains"][k]["m"] for k in ks], yerr=[2 * ap["chains"][k]["se"] for k in ks], fmt="o",
                capsize=3)
    ax.set_xticks(range(6))
    ax.set_xticklabels(ks)
    ax.set_ylabel("m: interior mean P(0) on the mirror (2 SE)")
    ax.set_xlabel("chain (G avoids the list, W runs through it)")
    fig.tight_layout()
    made.append(_save(fig, out, "figure10_avoid_pays"))
    plt.close(fig)
    # Figure 9 (2026-12-18 d): the twirl test, the device beside the two explanations' computations
    tw = load("results/twirl-arrow-2026-12-17/twirl/score.json")
    mi = load("notes/paper13/twirl_models_2026-12-18/model_i_twirl_2026-12-18.json")
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    for j, (pl, mk) in enumerate((("A", "o"), ("B", "s"))):
        r = tw[f"{pl}_s2"]
        ax.errorbar([0 + 0.06 * j, 1 + 0.06 * j], [r["plain"]["D"], r["twirled"]["D"]],
                    yerr=[2 * r["plain"]["se"], 2 * r["twirled"]["se"]], marker=mk, capsize=3,
                    label=f"device, place {pl} (2 SE)")
    for e, ls in (("0.05", "--"), ("0.1", ":")):
        ax.plot([0, 1], [mi["ii"][e]["plain"], mi["ii"][e]["twirled"]], ls, color="grey",
                label=f"(ii) Z turn {e} on every CZ (computation)")
    for key, ls in (("relaxation + Z turn", "-."), ("relaxation + Z turn, other sign", "-.")):
        ax.plot([0, 1], [mi["plain"][key]["2"], mi["twirled"][key]["2"]["mean"]], ls, color="silver", lw=1)
    ax.plot([], [], "-.", color="silver", lw=1, label="(i) per step, both turn signs (computation)")
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["plain", "twirled"])
    ax.set_xlim(-0.3, 1.3)
    ax.set_ylabel("D = $P_F - P_B$ (s = 2)")
    ax.legend(fontsize=6.2, loc="lower right")
    fig.tight_layout()
    made.append(_save(fig, out, "figure9_twirl_test"))
    plt.close(fig)
    print("make_figures: " + ", ".join(made))
    return 0


def _save(fig, out, name):
    path = os.path.join(out, name + ".svg")
    fig.savefig(path, metadata={"Date": None})
    fig.savefig(os.path.join(out, name + ".png"), metadata={"Software": None})
    fig.savefig(os.path.join(out, name + ".pdf"), metadata={"CreationDate": None, "ModDate": None, "Producer": None,
                                                           "Creator": None})
    return name


def _layout(couplers, n):
    """Positions for a heavy-hex device from its couplers only: a qubit with two neighbours on its own row is a row
    qubit; rows are the connected runs of row qubits joined by such links; a qubit linking two rows sits between them
    at its neighbours' mean x. Rows are numbered from the run holding qubit 0 downwards."""
    nb = {q: set() for q in range(n)}
    for a, b in couplers:
        nb[a].add(b)
        nb[b].add(a)
    # row links: consecutive qubit numbers (the heavy-hex numbering of these devices runs along the rows)
    row_of, rows = {}, []
    for q in range(n):
        if q in row_of:
            continue
        if q - 1 in nb[q] and (q - 1) in row_of:
            row_of[q] = row_of[q - 1]
            rows[row_of[q]].append(q)
        elif q + 1 in nb[q]:
            row_of[q] = len(rows)
            rows.append([q])
    pos = {}
    for r, qs in enumerate(rows):
        for i, q in enumerate(qs):
            pos[q] = (float(i), -2.0 * r)
    for q in range(n):
        if q in pos:
            continue
        ys = [pos[x] for x in nb[q] if x in pos]
        if ys:
            pos[q] = (sum(p[0] for p in ys) / len(ys), sum(p[1] for p in ys) / len(ys))
        else:
            pos[q] = (-1.0, 1.0)
    return pos


def _figures_1_to_5(plt, out, made):
    import re

    # Figure 1: the split night, each edge's mean <Z> against k
    sc = load("results/split-2026-12-04/split/score.json")
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    for e, mk in (("101-102", "o"), ("102-103", "s"), ("103-104", "^")):
        zk = sc["SQ_B"][e]["z_by_k"]
        ks = sorted(zk, key=int)
        ax.plot([int(k) for k in ks], [sum(zk[k]) / 2 for k in ks], marker=mk, label=f"edge {e}")
    ax.set_xticks(sorted(int(k) for k in sc["SQ_B"]["102-103"]["z_by_k"]))
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xlabel("CZ pairs k")
    ax.set_ylabel("mean <Z> of the edge's two qubits")
    ax.legend(fontsize=7)
    fig.tight_layout()
    made.append(_save(fig, out, "figure1_split_edges"))
    plt.close(fig)

    # Figure 2: the edge scan, d of every edge sorted, with 2 SE bars
    es = load("results/edge-scan-2026-12-07/edges/score.json")
    rows = sorted(es["rows"], key=lambda r: r["d"])
    fig, ax = plt.subplots(figsize=(6.0, 3.0))
    ax.errorbar(range(len(rows)), [r["d"] for r in rows], yerr=[2 * r["se"] for r in rows], fmt=".", ms=3, lw=0.6,
                color="grey")
    j = 0
    for i, r in enumerate(rows):
        if r["negative_at_kmax"]:
            ax.plot([i], [r["d"]], "o", mfc="none", color="black")
            ax.annotate(r["edge"], (i, r["d"]), textcoords="offset points", xytext=(-48, -14 + 10 * j), fontsize=7)
            j += 1
    ax.axhline(0, color="black", lw=0.6)
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo, hi + 0.12 * (hi - lo))  # 2026-12-18 (home): room above for the last labels
    ax.set_xlabel("edges, sorted by d (open circles: NEGATIVE AT K)")
    ax.set_ylabel("d (2 SE)")
    fig.tight_layout()
    made.append(_save(fig, out, "figure2_scan_sorted"))
    plt.close(fig)

    # Figure 3: the edge scan on the device graph, each edge shaded by d (couplers from the record only)
    dev = load("results/edge-scan-2026-12-07/fetch_in/ibm_fez/dev/device.json")
    pos = _layout([tuple(c) for c in dev["couplers"]], dev["num_qubits"])
    dmap = {r["edge"]: r["d"] for r in es["rows"]}
    import matplotlib.cm as cm
    import matplotlib.colors as mcolors
    norm = mcolors.Normalize(vmin=-0.5, vmax=1.25)
    import matplotlib
    cmap = matplotlib.colormaps["viridis_r"]
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    for a, b in dev["couplers"]:
        k = f"{min(a, b)}-{max(a, b)}"
        (x0, y0), (x1, y1) = pos[a], pos[b]
        if k in dmap:
            ax.plot([x0, x1], [y0, y1], color=cmap(norm(dmap[k])), lw=2.4, solid_capstyle="round")
        else:
            ax.plot([x0, x1], [y0, y1], color="lightgrey", lw=0.8, ls=":")
    ax.scatter([p[0] for p in pos.values()], [p[1] for p in pos.values()], s=4, color="black", zorder=3)
    for q in (82, 102, 103, 63, 64, 27, 28):
        ax.annotate(str(q), pos[q], textcoords="offset points", xytext=(2, 3), fontsize=6)
    sm = cm.ScalarMappable(norm=norm, cmap=cmap)
    fig.colorbar(sm, ax=ax, shrink=0.7, label="d")
    ax.set_axis_off()
    ax.set_aspect("equal")
    fig.tight_layout()
    made.append(_save(fig, out, "figure3_scan_graph"))
    plt.close(fig)

    # Figure 4: 82-83, each end's own <Z> at k = 0 and 16 (the second hand's output)
    rel = "notes/workplace_vs_2026-12-08/vs_30/out_q83.txt"
    z = {}
    for ln in open(os.path.join(ROOT, rel), encoding="utf-8"):
        m = re.match(r"82-83 k=\s*(\d+) ", ln)
        if m:
            zs = re.findall(r"<Z> ([+-][0-9.]+)", ln)
            z[int(m.group(1))] = (float(zs[0]), float(zs[1]))
    ks = sorted(z)
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    ax.plot(ks, [z[k][0] for k in ks], "o-", label="qubit 82")
    ax.plot(ks, [z[k][1] for k in ks], "s-", label="qubit 83")
    ax.plot(ks, [(z[k][0] + z[k][1]) / 2 for k in ks], ":", color="grey", label="the edge's mean")
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks(ks)
    ax.set_xlabel("CZ pairs k")
    ax.set_ylabel("own <Z> on edge 82-83")
    ax.legend(fontsize=7)
    fig.tight_layout()
    made.append(_save(fig, out, "figure4_82_83"))
    plt.close(fig)

    # Figure 5: question 3, D against s, with explanation (i)'s model beside (6 qubits, not fitted)
    ar = load("results/arrow-night-2026-12-09/arrow/score.json")
    S = [1, 2, 4]
    model = {}
    for ln in open(os.path.join(ROOT, "notes/arrow_night_2026-12-09/model_check_out.txt"), encoding="utf-8"):
        for tag in ("relaxation + Z turn  ", "relaxation + Z turn, other sign"):
            if ln.startswith(tag):
                model[tag.strip()] = [float(v) for v in re.findall(r"D=([+-][0-9.]+)", ln)]
    fig, ax = plt.subplots(figsize=(4.2, 3.8))
    for pl, mk in (("A", "o"), ("B", "s")):
        ax.errorbar(S, [ar[f"{pl}_s{s}"]["D"] for s in S], yerr=[2 * ar[f"{pl}_s{s}"]["se"] for s in S], marker=mk,
                    capsize=3, label=f"device, place {pl} (2 SE)")
    for tag, ls in (("relaxation + Z turn", "--"), ("relaxation + Z turn, other sign", ":")):
        ax.plot(S, model[tag], ls, color="grey", label=f"(i) per step: {tag} (model)")
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks(S)
    ax.set_xlabel("Trotter steps s")
    ax.set_ylabel("D = $P_F - P_B$")
    ax.legend(fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1, frameon=False)
    fig.tight_layout()
    made.append(_save(fig, out, "figure5_q3_per_step"))
    plt.close(fig)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figures")))
