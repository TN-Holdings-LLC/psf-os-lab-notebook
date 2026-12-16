"""Paper 13: figures 6 to 9, made from the committed records only (no number typed in).

usage: python notes/paper13/make_figures.py [OUT_DIR]      (default: notes/paper13/figures)
Needs matplotlib. Author: The Architect (workplace, 2026-12-16; home's instruction of 2026-12-16d, paper 13 item 4).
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
    ax.set_ylabel("D = P_F - P_B")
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
    ax.set_ylabel("D = P_F - P_B (s = 2)")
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

    # Figure 9: does avoiding pay, m per chain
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
    made.append(_save(fig, out, "figure9_avoid_pays"))
    plt.close(fig)
    print("make_figures: " + ", ".join(made))
    return 0


def _save(fig, out, name):
    path = os.path.join(out, name + ".svg")
    fig.savefig(path, metadata={"Date": None})
    fig.savefig(os.path.join(out, name + ".png"), metadata={"Software": None})
    return name


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figures")))
