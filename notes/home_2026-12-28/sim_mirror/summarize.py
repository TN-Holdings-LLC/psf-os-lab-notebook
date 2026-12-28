"""Table and the three predictions from the simulation outputs (exploratory; predictions as fixed before running).

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-28)
Runs: N 12 by trajectories (statevector, 20,000 shots, the instruction's method; home GPU); N 12 and N 14 by the exact
noisy density matrix with 20,000 shots drawn from it (N 12 at home as a check of the two methods; N 14 on a pod).
P1 Z only: mirror q / A q < 0.98.  P2 XY only: mirror q / A q >= 0.98.  P3 every noise: twin q / A q in [0.98, 1.02].
Usage: python summarize.py <folder>   (writes summary.json and table.txt there)
"""
import json
import os
import sys

d = sys.argv[1]
RUNS = (("N12 trajectories", "sim_N12.json"), ("N12 density matrix", "sim_N12_dm.json"), ("N14 density matrix", "pod_N14/sim_N14_dm.json"))
L, out = [], dict(runs={}, predictions={})
hdr = (f"{'run':19s} {'noise':5s} {'p':6s} | {'A f':6s} {'A q':7s} | {'twin f':6s} {'twin q':7s} | {'mir f':6s} {'mir q':7s} | "
       f"{'mir/A':7s} {'twin/A':7s} | s12: floor mean, mirror mean")
L.append(hdr)
pred = {"P1": [], "P2": [], "P3": []}
for name, f in RUNS:
    r = json.load(open(os.path.join(d, f)))
    out["runs"][name] = dict(file=f, method=r.get("method", "statevector"), shots=r["shots"], seconds=r["seconds"])
    for key, v in r["runs"].items():
        fa, ft, fm = v["fit"]["A"], v["fit"]["twin"], v["fit"]["mirror"]
        mA, tA = v["mirror_q_over_A_q"], v["twin_q_over_A_q"]
        s12 = v["by_steps"]["12"]
        L.append(f"{name:19s} {v['noise']:5s} {v['p']:<6} | {fa['f']:.3f}  {fa['q']:.4f} | {ft['f']:.3f}  {ft['q']:.4f} | "
                 f"{fm['f']:.3f}  {fm['q']:.4f} | {mA:.4f}  {tA:.4f} | {s12['floor_mean']:.4f}, {s12['mirror_mean']:.4f}")
        row = dict(run=name, noise=v["noise"], p=v["p"], mirror_over_A=mA, twin_over_A=tA)
        if v["noise"] == "Z":
            pred["P1"].append(dict(row, holds=mA < 0.98))
        if v["noise"] == "XY":
            pred["P2"].append(dict(row, holds=mA >= 0.98))
        pred["P3"].append(dict(row, holds=0.98 <= tA <= 1.02))
    L.append("")
L.append("predictions (fixed before running), counted per run:")
for P, rows in pred.items():
    for name, _ in RUNS:
        rr = [x for x in rows if x["run"] == name]
        held = sum(x["holds"] for x in rr)
        miss = [f"{x['noise']} p{x['p']} ({x['mirror_over_A'] if P != 'P3' else x['twin_over_A']:.4f})" for x in rr if not x["holds"]]
        L.append(f"  {P} {name}: holds {held} of {len(rr)}; not: {miss or 'none'}")
out["predictions"] = pred
json.dump(out, open(os.path.join(d, "summary.json"), "w"), indent=1)
open(os.path.join(d, "table.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
