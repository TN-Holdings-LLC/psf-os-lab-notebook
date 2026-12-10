"""DRAFT (not declared), 2026-12-10: is question 3's difference a one-way phase? Question 3's mirrors with an
error-free rz(phi) added to every Trotter step.

Workplace Claude, 2026-12-10; author The Architect. Home's instruction of 2026-12-10, item 3; draft text
prereg/drafts-2026-12-10/arrow_phase.md. Built on gpu/arrow_night.py's circuits (question 3, declared 161f419c; that
tool is not changed and is imported read only).

The circuits: question 3's two mirrors from |0...0> on a 12-qubit chain, F = U then U-dagger and B = U-dagger then U,
U = s symmetric Trotter steps of the transverse-field Ising chain (J = h = 0.25), with one change: after every step,
in both halves and with the same sign, rz(phi) on every chain qubit. rz is a change of frame on IBM's devices (no pulse,
no duration), so the added turn carries no error of its own. phi = 0 is question 3's circuit. Noise-free, P_F(all 0)
and P_B(all 0) are equal for every phi (every factor is a symmetric matrix and the rz layer is diagonal; checked on a
state vector at build), and below 1 when phi is not 0.

In home's model (relaxation together with a one-way Z turn eps per step; notes/arrow_night_2026-12-09/,
notes/drafts_2026-12-10/arrow_phase_model.py) D(phi) = P_F - P_B is odd about phi = -eps: it crosses 0 where the added
turn cancels the device's, and has the other sign beyond it. If question 3's difference is such a phase, D moves with
phi and can change sign; if D does not move with phi, the added phase does not reach it.

  build   DEV OUT [--n 12] [--steps 2] [--phis -0.2,-0.1,-0.05,0,0.05,0.1,0.2] [--edges SCORE.json] [--drop-top 0.25]
          [--shots 3000] [--max-seconds S] [--fault rz_only_in_F|phi_negated_in_B_second_half]   (faults: for the
          planted-fault test only)
  check   OUT DEV      as arrow_night's, and: noise-free P_F(all 0) = P_B(all 0) for each phi; phi = 0 returns to 1
  score   OUT
  fake    OUT [--seed N] [--slope X] [--d0 Y]   made-up counts (never a result): D(phi) = d0 + slope x phi

The reading (draft; the owner names the words and any bet before a declaration; binomial SEs, 2 SE):
  - per place and s, at each phi: D(phi) = P_F(all 0) - P_B(all 0) and its SE;
  - per place and s: the slope of D against phi over |phi| <= 0.1 (weighted least squares, weights 1 / SE^2) and its
    SE; D MOVES WITH THE PHASE when |slope| > 2 SE, D DOES NOT MOVE WITH THE PHASE otherwise;
  - per place and s: THE SIGN TURNS when some phi has D(phi) beyond 2 SE on the side opposite to D(0) (itself beyond
    2 SE), THE SIGN DOES NOT TURN otherwise (and NO SIGN AT 0 when |D(0)| <= 2 SE);
  - beside, no word: the phi where a straight line through the |phi| <= 0.1 points crosses 0.
  - the prediction AP-1 (owner, 2026-12-10 01:21 CET): D MOVES WITH THE PHASE at both places (s = 2); score prints
    HOLDS or DOES NOT HOLD. A failure is read as no move seen at this sensitivity.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hyp_common as H  # noqa: E402
import newq_common as N  # noqa: E402
import split1014 as S  # noqa: E402  (read only)

DRAFT = "prereg/drafts-2026-12-10/arrow_phase.md"
FIT_RANGE = 0.1


def half(qc, chain, steps, sign, phi, J=N.J_DEFAULT, h=N.H_DEFAULT):
    """s steps of U (sign +1) or U-dagger (sign -1, the reversed sequence with negated angles), each followed by
    rz(phi) on every chain qubit (phi not negated in U-dagger: the added turn goes one way)."""
    bonds = N.bonds_of(chain)
    for _ in range(steps):
        for q in chain:
            qc.rx(sign * h, q)
        for i in (bonds if sign > 0 else list(reversed(bonds))):
            qc.rzz(sign * 2 * J, chain[i], chain[i + 1])
        for q in chain:
            qc.rx(sign * h, q)
        if phi:
            for q in chain:
                qc.rz(phi, q)


def mirror(nq, chain, steps, first, phi, fault=None, n_clbits=None):
    from qiskit import ClassicalRegister, QuantumCircuit
    qc = QuantumCircuit(nq)
    qc.add_register(ClassicalRegister(n_clbits or len(chain), "meas"))
    s1, s2 = (1, -1) if first == "F" else (-1, 1)
    p1 = phi if not (fault == "rz_only_in_F" and first == "B") else 0.0
    p2 = phi if not (fault == "rz_only_in_F" and first == "B") else 0.0
    if fault == "phi_negated_in_B_second_half" and first == "B":
        p2 = -phi
    half(qc, chain, steps, s1, p1)
    qc.barrier(*chain)
    half(qc, chain, steps, s2, p2)
    qc.barrier(*chain)
    return qc


def ideal_p0(n, steps, first, phi, fault=None):
    """Noise-free P(all 0) of the mirror on n qubits (state vector)."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    qc = mirror(n, list(range(n)), steps, first, phi, fault)
    pure = QuantumCircuit(n)
    for x in qc.data:
        if x.operation.name != "barrier":
            pure.append(x.operation, [qc.find_bit(q).index for q in x.qubits])
    return float(abs(Statevector(pure).data[0]) ** 2)


def name_of(place, steps, phi, first):
    tag = ("p" if phi >= 0 else "m") + f"{abs(phi):.3f}".replace(".", "")
    return f"phase_{place}_s{steps}_{tag}_{first}"


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    bad, src = N.bad_edges_from(a.edges, a.drop_top)
    steps = [int(x) for x in a.steps.split(",")]
    phis = [float(x) for x in a.phis.split(",")]
    if 0.0 not in phis:
        raise SystemExit("STOP: phi = 0 (question 3's circuit) must be among the phis")
    items, chains, ideal = [], {}, {}
    for s in steps:
        for p in phis:
            pf, pb = ideal_p0(a.n, s, "F", p, a.fault), ideal_p0(a.n, s, "B", p, a.fault)
            ideal[f"s{s}_phi{p:+.3f}"] = dict(P_F=pf, P_B=pb, diff=pf - pb)
    for place, top in (("A", False), ("B", True)):
        ch = N.path_scan(dev, a.n, bad, from_top=top, avoid_qubits=set(chains.get("A", [])) if top else ())
        if ch is None:
            raise SystemExit(f"STOP: no chain of {a.n} for place {place} (B shares no qubit with A)")
        chains[place] = ch
        for s in steps:
            for p in phis:
                for first in ("F", "B"):
                    qc = mirror(dev.num_qubits, ch, s, first, p, a.fault)
                    for k, q in enumerate(ch):
                        qc.measure(q, k)
                    items.append((name_of(place, s, p, first), H.to_device(qc),
                                  dict(place=place, steps=s, phi=p, first=first, chain=ch, measured=ch,
                                       avoided_edges=src.get("edges", []), cz_planned=2 * 2 * s * (a.n - 1),
                                       ideal_p0=ideal[f"s{s}_phi{p:+.3f}"]["P_F" if first == "F" else "P_B"],
                                       fault=a.fault)))
    H.write_records(dev, a.out, items, "arrow_phase", DRAFT, a.shots)
    json.dump(ideal, open(os.path.join(a.out, "ideal.json"), "w"), indent=1)
    est = H.assemble(dev, a.out, a.shots, len(items),
                     dict(arrow_phase=dict(steps=steps, phis=phis, chains=chains, edges=src, fault=a.fault)),
                     a.max_seconds)
    worst = max(abs(v["diff"]) for v in ideal.values())
    print(f"arrow_phase build: places A {chains['A']} and B {chains['B']} ({a.n} qubits), steps {steps}, phis {phis}; "
          f"noise-free |P_F - P_B| at most {worst:.1e}; {len(items)} circuits x {a.shots} shots; formula "
          f"{est['seconds_formula']} s, with the delays' term {est['seconds_formula_plus_delays']} s; psf-os model "
          f"{est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


def cmd_check(a):
    from qiskit import qpy
    dev = S.load_dev(a.dev)
    runs = os.path.join(a.out, "runs")
    res, info = {}, {}
    for f in sorted(os.listdir(runs)):
        if not f.endswith(".json"):
            continue
        r = json.load(open(os.path.join(runs, f)))
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        c = H.common_checks(qc, dev, r["chain"], r["cz_planned"])
        c["avoided"] = N.avoided_check(qc, r.get("avoided_edges", []))
        small = N.on_chain(qc, r["chain"])
        if small is None:
            c["ideal"] = "FAIL an operation off the chain"
        else:
            p0 = float(N.probs(small)[0])
            if r["phi"] == 0 and abs(p0 - 1) > 1e-9:
                c["ideal"] = f"FAIL phi = 0 but P(all 0) {p0:.6f}"
            else:
                c["ideal"] = "PASS" if abs(p0 - r["ideal_p0"]) < 1e-9 else \
                    f"FAIL P(all 0) {p0:.6f} against the build's {r['ideal_p0']:.6f}"
            r["_p0"] = p0
        info[f[:-5]] = dict(ops={k: v for k, v in H.count_ops_deep(qc).items() if k not in ("barrier", "measure")},
                            length_dt=N.length_dt(qc, dev), p0=r.get("_p0"), first=r["first"])
        res[f[:-5]] = c
    for nm, i in info.items():
        if i["first"] != "F":
            continue
        other = nm[:-1] + "B"
        same_ops = i["ops"] == info[other]["ops"]
        same_len = i["length_dt"] is not None and i["length_dt"] == info[other]["length_dt"]
        same_p0 = i["p0"] is not None and info[other]["p0"] is not None and abs(i["p0"] - info[other]["p0"]) < 1e-9
        for k in (nm, other):
            res[k]["pair_gates"] = "PASS" if same_ops else f"FAIL {i['ops']} against {info[other]['ops']}"
            res[k]["pair_length"] = "PASS" if same_len else \
                f"FAIL {i['length_dt']} dt against {info[other]['length_dt']} dt"
            res[k]["pair_ideal"] = "PASS" if same_p0 else \
                f"FAIL noise-free P(all 0) {i['p0']} against {info[other]['p0']}"
    for k, c in res.items():
        c["ok"] = all(v == "PASS" for v in c.values())
    json.dump(dict(results=res, gates_and_lengths=info), open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails[:6]:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False))[:300])
    print(f"arrow_phase check {len(res) - len(fails)} of {len(res)} PASS")
    print("arrow_phase check ALL PASS" if not fails else "arrow_phase check FAILED")
    return 0 if not fails else 1


def _fit(points):
    """Weighted least squares of D against phi: (slope, se, intercept)."""
    w = [1 / (se ** 2) for _, _, se in points]
    sw = sum(w)
    sx = sum(wi * x for wi, (x, _, _) in zip(w, points))
    sy = sum(wi * y for wi, (_, y, _) in zip(w, points))
    sxx = sum(wi * x * x for wi, (x, _, _) in zip(w, points))
    sxy = sum(wi * x * y for wi, (x, y, _) in zip(w, points))
    den = sw * sxx - sx * sx
    slope = (sw * sxy - sx * sy) / den
    icpt = (sy - slope * sx) / sw
    return slope, (sw / den) ** 0.5, icpt


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    by = {}
    for nm in sorted(recs):
        r = recs[nm]
        if r["first"] != "F":
            continue
        nb = nm[:-1] + "B"
        pf, sf = H.p_all_zero(cnt[nm], r["measured"], r["chain"])
        pb, sb = H.p_all_zero(cnt[nb], recs[nb]["measured"], r["chain"])
        by.setdefault((r["place"], r["steps"]), []).append(
            dict(phi=r["phi"], p_F=pf, p_B=pb, D=pf - pb, se=(sf ** 2 + sb ** 2) ** 0.5))
    out, lines = {}, ["arrow_phase score: D(phi) = P_F(all 0) - P_B(all 0) (2 SE)"]
    for (place, s), pts in sorted(by.items()):
        pts.sort(key=lambda x: x["phi"])
        fit_pts = [(x["phi"], x["D"], x["se"]) for x in pts if abs(x["phi"]) <= FIT_RANGE + 1e-12]
        slope, sse, icpt = _fit(fit_pts)
        moves = "D MOVES WITH THE PHASE" if abs(slope) > 2 * sse else "D DOES NOT MOVE WITH THE PHASE"
        d0 = next(x for x in pts if x["phi"] == 0)
        if abs(d0["D"]) <= 2 * d0["se"]:
            turns = "NO SIGN AT 0"
        else:
            sg = 1 if d0["D"] > 0 else -1
            turns = "THE SIGN TURNS" if any(sg * x["D"] < -2 * x["se"] for x in pts) else "THE SIGN DOES NOT TURN"
        cross = -icpt / slope if slope else None
        key = f"{place}_s{s}"
        out[key] = dict(place=place, steps=s, points=pts, slope=slope, slope_se=sse, fit_range=FIT_RANGE,
                        word_moves=moves, word_sign=turns, beside_zero_crossing_phi=cross)
        lines.append(f"  {place} s{s}: " + ", ".join(f"phi {x['phi']:+.2f} D {x['D']:+.4f} ({x['se']:.4f})" for x in pts))
        lines.append(f"  {place} s{s}: slope {slope:+.4f} ({sse:.4f}) over |phi| <= {FIT_RANGE}: {moves}; {turns}"
                     + (f"; beside, the line crosses 0 at phi {cross:+.3f}" if cross is not None else ""))
    places = [v for v in out.values() if v.get("steps") == 2]
    if len(places) == 2:   # the prediction AP-1 (owner, 2026-12-10): D MOVES WITH THE PHASE at both places (s = 2)
        holds = all(v["word_moves"] == "D MOVES WITH THE PHASE" for v in places)
        out["AP_1"] = "HOLDS" if holds else "DOES NOT HOLD"
        lines.append(f"  AP-1 (D MOVES WITH THE PHASE at both places): {out['AP_1']}")
    json.dump(out, open(os.path.join(a.out, "score.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    """Made-up counts (never a result): every chain qubit independent, each returning to 0 with probability
    p^(1/n), so that P(all 0) = p with p = 0.45 + D/2 for F and 0.45 - D/2 for B, D = d0 + slope x phi."""
    n_runs = os.path.join(a.out, "runs")

    def z(r, q):
        d = a.d0 + a.slope * r["phi"]
        p = 0.45 + (d / 2 if r["first"] == "F" else -d / 2)
        return 2 * p ** (1 / len(r["chain"])) - 1
    H.fake_counts(a.out, z, a.seed)
    print(f"arrow_phase fake: made-up counts written (d0 {a.d0}, slope {a.slope}; {len(os.listdir(n_runs)) // 2} circuits)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--n", type=int, default=12)
    b.add_argument("--steps", default="2")
    b.add_argument("--phis", default="-0.2,-0.1,-0.05,0,0.05,0.1,0.2")
    b.add_argument("--edges", default=None)
    b.add_argument("--drop-top", type=float, default=0.25)
    b.add_argument("--shots", type=int, default=3000)
    b.add_argument("--max-seconds", type=float, default=30)
    b.add_argument("--fault", default=None, choices=("rz_only_in_F", "phi_negated_in_B_second_half"))
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    s = sub.add_parser("score")
    s.add_argument("out")
    k = sub.add_parser("fake")
    k.add_argument("out")
    k.add_argument("--seed", type=int, default=20261210)
    k.add_argument("--slope", type=float, default=0.0)
    k.add_argument("--d0", type=float, default=0.0)
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
