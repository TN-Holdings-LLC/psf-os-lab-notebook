"""Tables, Q1-Q3 and the nine device nights beside, from sensitivity.json and the earlier simulations (exploratory).

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-28)
Q1: kappa (first order, slope of S over steps 4, 8, 12, A over mirror) within 10% of the previous simulation's
    ln q_A / ln q_mirror at p = 0.005; counted over N 12 (against the trajectories run, the instruction's method) and
    N 14 (against the density-matrix run) x the noise kinds Z, XY, dep; N 12 against the density-matrix run beside.
Q2: S_twin / S_A (slopes) in [0.9, 1.1] for every noise kind (Z, XY, dep) and N.
Q3: kappa < 1 for every error kind (X, Y, Z alone) and N; the noise kinds Z, XY, dep beside.
Device nights: ln q_A / ln q_mirror per night from the notebook's decay_fit_table.txt (built from the records'
verdict_scores.json only; no calibration number), placed beside the kappas. It does not name the device's noise.
Usage: python summarize_sens.py <this folder> <vs_sim_mirror folder> <decay_fit_table.txt>
"""
import json
import math
import os
import sys

here, prev, table = sys.argv[1:4]
sens = json.load(open(os.path.join(here, "sensitivity.json")))
SIMS = {("12", "trajectories"): "sim_N12.json", ("12", "density matrix"): "sim_N12_dm.json",
        ("14", "density matrix"): os.path.join("pod_N14", "sim_N14_dm.json")}
PRIMARY = {"12": "trajectories", "14": "density matrix"}
sim = {k: json.load(open(os.path.join(prev, f))) for k, f in SIMS.items()}
L, out = [], dict(q1=[], q2=[], q3=[], device=[], tables={})


def sim_kappa(N, how, noise, p=0.005):
    r = sim[(N, how)]["runs"][f"N{N} {noise} p{p}"]["fit"]
    return math.log(r["A"]["q"]) / math.log(r["mirror"]["q"]), r


L.append("First-order sensitivities (sum over the error locations of the circuit(s); slope over steps 4, 8, 12 = per step)")
L.append(f"{'N':3s} {'kind':9s} {'steps':5s} | {'S_A':8s} {'S_twin':8s} {'S_mir':8s} {'S_mir lit':9s} | {'kappa':7s} {'twin/A':7s}")
for N, d in sens["by_N"].items():
    for kd, v in d["summary"].items():
        for s in ("4", "8", "12"):
            t = d["by_steps"][s]["totals"]
            k = {"noise_Z": "noise_Z", "noise_XY": "noise_XY", "noise_dep": "noise_dep"}.get(kd, kd)
            a, tw, m, ml = t["A"][k], t["twin"][k], t["mirror_first_order"][k], t["mirror_literal"][k]
            L.append(f"{N:3s} {kd:9s} {s:5s} | {a:8.3f} {tw:8.3f} {m:8.3f} {ml:9.3f} | {a / m:.4f}  {tw / a:.4f}")
        sl = v["slope"]
        L.append(f"{N:3s} {kd:9s} slope | {sl['A']:8.3f} {sl['twin']:8.3f} {sl['mirror_first_order']:8.3f} {sl['mirror_literal']:9.3f} | "
                 f"{v['kappa']:.4f}  {v['twin_over_A']:.4f}   (kappa literal {v['kappa_literal']:.4f})")
    L.append("")

L.append("Q1: kappa (first order) against the simulation's ln q_A / ln q_mirror at p = 0.005 (within 10%)")
for N in ("12", "14"):
    for noise, kd in (("Z", "noise_Z"), ("XY", "noise_XY"), ("dep", "noise_dep")):
        kap = sens["by_N"][N]["summary"][kd]["kappa"]
        for how in ("trajectories", "density matrix"):
            if (N, how) not in sim:
                continue
            ks, r = sim_kappa(N, how, noise)
            ok = abs(kap / ks - 1) <= 0.10
            row = dict(N=N, noise=noise, sim=how, primary=how == PRIMARY[N], kappa=kap, sim_kappa=ks,
                       ratio=kap / ks, holds=ok,
                       predicted_q_at_p0005=dict(A=math.exp(-0.005 * sens["by_N"][N]["summary"][kd]["slope"]["A"] * (0.75 if noise == "dep" else 1)),
                                                 mirror=math.exp(-0.005 * sens["by_N"][N]["summary"][kd]["slope"]["mirror_first_order"] * (0.75 if noise == "dep" else 1))),
                       sim_q=dict(A=r["A"]["q"], mirror=r["mirror"]["q"]))
            out["q1"].append(row)
            L.append(f"  N {N} {noise:3s} vs {how:14s}{' (counted)' if row['primary'] else ' (beside) '}: kappa {kap:.4f}, sim {ks:.4f}, "
                     f"ratio {kap / ks:.3f} -> {'holds' if ok else 'does not hold'} | predicted q A {row['predicted_q_at_p0005']['A']:.4f} "
                     f"mirror {row['predicted_q_at_p0005']['mirror']:.4f}; sim q A {r['A']['q']:.4f} mirror {r['mirror']['q']:.4f}")
c = [r for r in out["q1"] if r["primary"]]
L.append(f"  Q1 counted: holds {sum(r['holds'] for r in c)} of {len(c)}")
L.append("")
L.append("Q2: S_twin / S_A in [0.9, 1.1]")
for N in ("12", "14"):
    for kd in ("noise_Z", "noise_XY", "noise_dep"):
        v = sens["by_N"][N]["summary"][kd]["twin_over_A"]
        ok = 0.9 <= v <= 1.1
        out["q2"].append(dict(N=N, kind=kd, twin_over_A=v, holds=ok))
        L.append(f"  N {N} {kd:9s}: {v:.4f} -> {'holds' if ok else 'does not hold'}")
L.append(f"  Q2: holds {sum(r['holds'] for r in out['q2'])} of {len(out['q2'])}")
L.append("")
L.append("Q3: kappa < 1 for each error kind (X, Y, Z alone); noise kinds beside")
for N in ("12", "14"):
    for kd in ("X", "Y", "Z", "noise_Z", "noise_XY", "noise_dep"):
        v = sens["by_N"][N]["summary"][kd]["kappa"]
        counted = kd in ("X", "Y", "Z")
        out["q3"].append(dict(N=N, kind=kd, kappa=v, holds=v < 1, counted=counted))
        L.append(f"  N {N} {kd:9s}: kappa {v:.4f} -> {'holds' if v < 1 else 'does not hold'}{'' if counted else ' (beside)'}")
c = [r for r in out["q3"] if r["counted"]]
L.append(f"  Q3 counted: holds {sum(r['holds'] for r in c)} of {len(c)}")
L.append("")
L.append("Device nights beside (ln q_A / ln q_mirror from decay_fit_table.txt; the kappas of N 12 and N 14 for comparison)")
for line in open(table, encoding="utf-8"):
    if not line.startswith("ibm_"):
        continue
    w = line.split()
    qa, qm = float(w[3]), float(w[9])
    k = math.log(qa) / math.log(qm)
    out["device"].append(dict(device=w[0], night=w[1], q_A=qa, q_mirror=qm, ln_ratio=k))
    L.append(f"  {w[0]:13s} {w[1]}: q_A {qa:.4f} q_mirror {qm:.4f} -> ln q_A / ln q_mirror {k:.3f}")
kap = {f"N{N} {kd}": sens["by_N"][N]["summary"][kd]["kappa"] for N in ("12", "14") for kd in ("noise_Z", "noise_XY", "noise_dep")}
L.append("  kappas: " + ", ".join(f"{k} {v:.3f}" for k, v in kap.items()))
for dev in ("ibm_fez", "ibm_kingston"):
    v = [r["ln_ratio"] for r in out["device"] if r["device"] == dev]
    L.append(f"  {dev}: {min(v):.3f} to {max(v):.3f} over {len(v)} nights")
sk = {f"N{N} {n} ({h})": sim_kappa(N, h, n)[0] for (N, h) in SIMS for n in ("Z", "XY", "dep")}
L.append("  simulations' ln q_A / ln q_mirror at p 0.005: " + ", ".join(f"{k} {v:.3f}" for k, v in sk.items()))
out["kappas"], out["sim_kappas_p0005"] = kap, sk
L.append("")
L.append("Beside (not asked): first order made exponential, against the simulations' q at every p")
L.append("  A, twin: Q(steps) = exp(-p w S(steps)); mirror per qubit: s(steps) = mean_i exp(-p w (dF_i + dM_i) / 2), dF_i, dM_i the")
L.append("  summed per-qubit changes of <Z_i>; w: Z -> Z; XY -> (X + Y)/2; dep -> 0.75 (X + Y + Z)/3 (the simulation's 2-qubit p).")
L.append("  Fit ln Q over steps 4, 8, 12 as in the simulation. A |S| sum shows how much A's signed sum cancels.")


def w_of(noise, d):
    if noise == "Z":
        return lambda P: 1.0 if P == "Z" else 0.0
    if noise == "XY":
        return lambda P: 0.5 if P in "XY" else 0.0
    return lambda P: 0.25


def fitq(vals):
    import numpy as np
    x = np.array([4, 8, 12], float)
    return float(math.exp(np.polyfit(x, np.log(np.array(vals)), 1)[0]))


out["exponential_beside"] = []
for N in ("12", "14"):
    bs = sens["by_N"][N]["by_steps"]
    for noise in ("Z", "XY", "dep"):
        w = w_of(noise, None)
        absA = {s: sum(w(P) * bs[s]["totals"]["A"]["abs"][P] for P in "XYZ") for s in ("4", "8", "12")}
        sgnA = {s: sum(w(P) * bs[s]["totals"]["A"][P] for P in "XYZ") for s in ("4", "8", "12")}
        for p in (0.005, 0.01, 0.02):
            pred = {}
            for Q in ("A", "twin"):
                pred[Q] = fitq([math.exp(-p * sum(w(P) * bs[s]["totals"][Q][P] for P in "XYZ")) for s in ("4", "8", "12")])
            ms = []
            for s in ("4", "8", "12"):
                dq = bs[s]["per_qubit_dz"]
                n = len(dq["floor"]["Z"])
                ms.append(sum(math.exp(-p * sum(w(P) * (dq["floor"][P][i] + dq["mirror"][P][i]) for P in "XYZ") / 2) for i in range(n)) / n)
            pred["mirror"] = fitq(ms)
            how = PRIMARY[N]
            r = sim[(N, how)]["runs"][f"N{N} {noise} p{p}"]["fit"]
            row = dict(N=N, noise=noise, p=p, sim=how, predicted_q=pred, sim_q={k: r[k]["q"] for k in ("A", "twin", "mirror")},
                       predicted_ln_ratio=math.log(pred["A"]) / math.log(pred["mirror"]),
                       sim_ln_ratio=math.log(r["A"]["q"]) / math.log(r["mirror"]["q"]),
                       A_signed_over_abs_12=sgnA["12"] / absA["12"])
            out["exponential_beside"].append(row)
            L.append(f"  N {N} {noise:3s} p {p:<5} ({how:14s}): q A {pred['A']:.4f}/{r['A']['q']:.4f}  twin {pred['twin']:.4f}/{r['twin']['q']:.4f}"
                     f"  mirror {pred['mirror']:.4f}/{r['mirror']['q']:.4f}  (predicted/sim) | A signed/|S| sum at 12 steps {row['A_signed_over_abs_12']:+.3f}")
L.append("")
L.append("Amplitude damping (simulation only; N 12; not in the first-order formula: not a Pauli error)")
L.append(f"  {'run':26s} {'gamma':6s} | {'A f':6s} {'A q':7s} | {'twin f':6s} {'twin q':7s} | {'mir f':6s} {'mir q':7s} | {'mir/A':7s} {'twin/A':7s} | ln qA/ln qM | s12 floor, mirror")
out["amplitude_damping"] = []
for f, how in (("sim_AD_N12_dm.json", "density matrix"), ("sim_AD_N12.json", "trajectories")):
    p = os.path.join(here, f)
    if not os.path.exists(p):
        continue
    for key, v in json.load(open(p))["runs"].items():
        fa, ft, fm = v["fit"]["A"], v["fit"]["twin"], v["fit"]["mirror"]
        s12 = v["by_steps"]["12"]
        lr = math.log(fa["q"]) / math.log(fm["q"])
        out["amplitude_damping"].append(dict(run=how, gamma=v["p"], fit=v["fit"], mirror_over_A=v["mirror_q_over_A_q"],
                                             twin_over_A=v["twin_q_over_A_q"], ln_ratio=lr))
        L.append(f"  N12 AD {how:19s} {v['p']:<6} | {fa['f']:.3f}  {fa['q']:.4f} | {ft['f']:.3f}  {ft['q']:.4f} | {fm['f']:.3f}  {fm['q']:.4f} | "
                 f"{v['mirror_q_over_A_q']:.4f}  {v['twin_q_over_A_q']:.4f} | {lr:.3f} | {s12['floor_mean']:.4f}, {s12['mirror_mean']:.4f}")
json.dump(out, open(os.path.join(here, "summary_sens.json"), "w"), indent=1)
open(os.path.join(here, "table_sens.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
