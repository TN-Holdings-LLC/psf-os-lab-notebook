# Second hand (home VS), paper 13, item 5: are the edges drawn in figure 3 the device record's couplers?
# Reads the committed SVG (not the figure tool): line segments and qubit markers, joins each segment end to the
# nearest marker, and compares the drawn graph with the couplers of the device record (count, isomorphism, and
# how many are drawn in colour (scored) and how many dotted grey (not scored)).
# Author: The Architect <love.os.architect@proton.me>
import json, re, sys
from pathlib import Path
import numpy as np
import rustworkx as rx

NB = Path(sys.argv[1])
OUT = Path(sys.argv[2])
svg = (NB / "notes/paper13/figures/figure3_scan_graph.svg").read_text()
dev = json.loads((NB / "results/edge-scan-2026-12-07/fetch_in/ibm_fez/dev/device.json").read_text())
score = json.loads((NB / "results/edge-scan-2026-12-07/edges/score.json").read_text())

# markers: <use xlink:href="#m..." x=".." y=".."> inside PathCollection_1
pc = svg[svg.index('id="PathCollection_1"'):]
pc = pc[:pc.index("</g>")]
marks = np.array([(float(x), float(y)) for x, y in re.findall(r'<use[^>]*?x="([-\d.]+)"[^>]*?y="([-\d.]+)"', pc)])

segs = []
for gid, body in re.findall(r'<g id="(line2d_\d+)">(.*?)</g>', svg, flags=re.S):
    m = re.search(r'<path d="M ([-\d.]+) ([-\d.]+)\s*L ([-\d.]+) ([-\d.]+)\s*"[^>]*style="([^"]*)"', body)
    if m:
        x0, y0, x1, y1 = map(float, m.groups()[:4])
        segs.append(((x0, y0), (x1, y1), m.group(5)))


def nearest(p):
    d = np.hypot(marks[:, 0] - p[0], marks[:, 1] - p[1])
    i = int(d.argmin())
    return i, float(d[i])


drawn, far = set(), 0.0
grey = 0
for a, b, style in segs:
    (i, da), (j, db) = nearest(a), nearest(b)
    far = max(far, da, db)
    drawn.add((min(i, j), max(i, j)))
    if "dasharray" in style or "#d3d3d3" in style:
        grey += 1

coup = {(min(a, b), max(a, b)) for a, b in dev["couplers"]}
g1 = rx.PyGraph()
g1.add_nodes_from(range(len(marks)))
g1.add_edges_from_no_data(sorted(drawn))
g2 = rx.PyGraph()
g2.add_nodes_from(range(dev["num_qubits"]))
g2.add_edges_from_no_data(sorted(coup))
iso = rx.is_isomorphic(g1, g2)
lines = [
    f"qubit markers in the SVG: {len(marks)}; device num_qubits: {dev['num_qubits']}",
    f"line segments drawn: {len(segs)}; distinct marker pairs: {len(drawn)}; largest end-to-marker distance: {far:.3f} pt",
    f"couplers in the device record (undirected): {len(coup)}",
    f"drawn graph isomorphic to the coupler graph: {iso}",
    f"drawn in colour (scored): {len(segs) - grey}; dotted grey: {grey}; scored edges in score.json: {score['edges']}",
    f"scored edges that are couplers: {sum(1 for r in score['rows'] if tuple(sorted(map(int, r['edge'].split('-')))) in coup)} of {score['edges']}",
]
(OUT / "figure3_edges.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
