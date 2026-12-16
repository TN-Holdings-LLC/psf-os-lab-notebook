"""Second hand: do the points drawn in figures 6 to 9 (svg) sit at the records' values? Each figure's marker heights are
fitted by one straight line against the values; a wrong point would leave a residual. usage: vs_figures.py NOTEBOOK"""
import json, re, sys
import numpy as np
R = sys.argv[1]
J = lambda p: json.load(open(f"{R}/{p}"))
a, p, z, v, c = (J("results/" + x) for x in ("arrow-night-2026-12-09/arrow/score.json", "arrow-phase-2026-12-11/phase/score.json",
    "size-night-2026-12-11/size/score.json", "avoid-pays-2026-12-14/pays/score.json", "arrow-night-2026-12-09/arrow/score.json"))
W = {"figure6_q3_two_explanations": [[a[f"{q}_s{s}"]["D"] for s in (1, 2, 4)] for q in "AB"],
     "figure7_arrow_phase": [[x["D"] for x in p[f"{q}_s2"]["points"]] for q in "AB"],
     "figure8_size": [x for q in "AB" for x in ([z[f"size_{q}_n{n}_mirror"]["interior_mean"] for n in (4, 8, 12, 16)], [z[f"size_{q}_n16_blocks4"]["interior_mean"]])],
     "figure9_avoid_pays": [[v["chains"][k]["m"] for k in ("G0", "G1", "G2", "W0", "W1", "W2")]]}
for f, series in W.items():
    svg = open(f"{R}/notes/paper13/figures/{f}.svg", encoding="utf-8").read()
    groups = {}                                    # marker groups inside the axes, by the marker they use
    ax = svg.split('id="legend_1"')[0]
    for i, g in enumerate(re.findall(r'<g clip-path[^>]*>(.*?)</g>', ax, re.S)):
        u = [(float(x), float(y)) for x, y in re.findall(r'<use [^>]*x="([-\d.]+)" y="([-\d.]+)"', g)]
        if u:
            groups[i] = u
    want = [len(s) for s in series]
    g = list(groups.values())
    best = None
    import itertools
    for pick in itertools.permutations(range(len(g)), len(series)) if len(g) < 13 else []:
        if [len(g[i]) for i in pick] != want:
            continue
        y = np.array([q[1] for i in pick for q in g[i]]); x = np.array([q for s in series for q in s])
        k = np.polyfit(x, y, 1); r = np.abs(np.polyval(k, x) - y).max() / abs(k[0])
        if k[0] < 0 and (best is None or r < best):
            best = r
    print(f, "marker groups", [len(q) for q in g], "largest distance from the record, in the value's unit:", None if best is None else f"{best:.1e}")
