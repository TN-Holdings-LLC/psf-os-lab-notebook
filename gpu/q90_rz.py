"""DRAFT (not declared), 2026-12-22e: is there a sign to an rz insertion on qubit 90 of chain 84..95 (ibm_fez)?

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22e, item 2 (the owner's decision of
the same morning: after the detection night, a small declared test, no prediction, the reading fixed before the data).
Drafts: prereg/drafts-2026-12-22e/q90_rz_alone.md (form 1) and q90_rz_ride_demon.md (form 2).

The pattern that prompts it was read AFTER the echo night's data (notes/echo_beside_2026-12-22/): it cannot ground a
prediction, and none is made.

Circuits: the echo night's depth-1 circuit on its chain (gpu/echo_night.py's `logical` and `exact`, imported read only:
U of seed 20261207, a barrier, rz(eps) on one qubit, a barrier, U-dagger, every chain qubit measured), with eps of both
signs on qubit 90 and, for comparison, on its chain neighbours 89 and 91; and the plain mirror (eps = 0).
Noise-free, P(all 0 | +eps) = P(all 0 | -eps) exactly (|<psi|Rz(eps)|psi>|^2 = cos^2(eps/2) + sin^2(eps/2) <Z_j>^2 is
even in eps); a coherent Z-type error at the insertion would make the two differ, with a sign.

  build  DEV OUT [--avoid results/edge-scan-2026-12-07/avoid_edges.json] [--start-at 84] [--n 12] [--places 89,90,91]
               [--eps 1/16,1/8,1/4] [--shots 4000] [--max-seconds 60]
  check  OUT DEV
  score  OUT          per (place, |eps|): D = P(all 0 | +eps) - P(all 0 | -eps), SE = the two binomial SEs in
                      quadrature: + SIGN / - SIGN when |D| > 2 SE, NO SIGN SEEN otherwise; beside, per place the mean D
                      over the three |eps| and R = P / P(eps = 0) for each circuit
  ride   A_OUT B_OUT RIDE_OUT DEV   one job holding both builds' circuits (form 2: A = the demon night's build;
                                    psf-os takes one shot count per job, so both builds need the same, 4 000)
  unride RIDE_OUT A_OUT B_OUT       after collect: each part's raw counts written back into its own OUT/job, in the
                                    shape its own scorer reads (form 2 runs it as `score OUT --unride RIDE_OUT A_OUT`,
                                    one procedure line, before the demon's score)
  fake   OUT [--seed N] [--delta D]  made-up counts (never a result): a coherent rz(D) error added at the insertion
"""
import argparse
import json
import math
import os
import random
import shutil
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import echo_night as EN  # noqa: E402  (read only: logical, exact, tag)
import hyp_common as H  # noqa: E402
import split1014 as S  # noqa: E402  (read only)

DRAFT = "prereg/drafts-2026-12-22e/q90_rz_alone.md"
DEPTH = 1


def name_of(j, e):
    return "q90_t1_rz_e0" if not e else f"q90_t1_rz_q{j}_{'p' if e > 0 else 'm'}{EN.tag(abs(e))}"


def cmd_build(a):
    import hashlib
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    bad, av = H.avoid_list(a.avoid)
    chain = H.chain_avoiding(dev, a.n, bad, a.start_at) if av else H.chain_of(dev, a.n)
    places = [int(x) for x in a.places.split(",")]
    if any(p not in chain for p in places):
        raise SystemExit(f"STOP: a place is not on the chain {chain}")
    mags = [float(Fraction(x)) for x in a.eps.split(",")]
    cz = 2 * DEPTH * (a.n - 1)
    combos = [(None, 0.0)] + [(j, s * m) for j in places for m in mags for s in (1, -1)]
    items, answers = [], {}
    for j, e in combos:
        nm = name_of(j, e)
        qc = H.to_device(EN.logical(dev, chain, DEPTH, e, "rz", j))
        p0, z = EN.exact(chain, DEPTH, e, "rz", j)
        answers[nm] = dict(p_all_zero=p0, z=z)
        items.append((nm, qc, dict(depth=DEPTH, eps_over_pi=e, axis="rz", inserted_on=j, chain=chain, measured=chain,
                                   cz_planned=cz)))
    H.write_records(dev, a.out, items, "q90_rz", DRAFT, a.shots,
                    extra_rec=dict(avoided_edges=av["avoided"] if av else [], avoid_source=av["source"] if av else None))
    json.dump(answers, open(os.path.join(a.out, "answers.json"), "w"), indent=1)
    open(os.path.join(a.out, "answers.sha256"), "w").write(
        hashlib.sha256(open(os.path.join(a.out, "answers.json"), "rb").read()).hexdigest() + "\n")
    est = H.assemble(dev, a.out, a.shots, len(items), dict(q90_rz=dict(chain=chain, places=places, eps=mags)),
                     a.max_seconds)
    print(f"q90_rz build: chain {chain[0]}..{chain[-1]}, places {places}, |eps| {mags} pi both signs: {len(items)} "
          f"circuits x {a.shots} shots; formula {est['seconds_formula']} s, with the delays' term "
          f"{est['seconds_formula_plus_delays']} s; psf-os model {est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


def cmd_check(a):
    from qiskit import QuantumCircuit, qpy
    from qiskit.quantum_info import Statevector
    dev = S.load_dev(a.dev)
    runs = os.path.join(a.out, "runs")
    answers = json.load(open(os.path.join(a.out, "answers.json")))
    res = {}
    for f in sorted(os.listdir(runs)):
        if not f.endswith(".json"):
            continue
        r = json.load(open(os.path.join(runs, f)))
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        c = H.common_checks(qc, dev, r["chain"], r["cz_planned"])
        c["avoided"] = H.avoided_cz_check(qc, r.get("avoided_edges"))
        pos = {q: i for i, q in enumerate(r["chain"])}
        small = QuantumCircuit(len(pos))
        off = False
        for x in qc.data:
            if x.operation.name in ("barrier", "measure", "delay"):
                continue
            qs = [qc.find_bit(q).index for q in x.qubits]
            if any(q not in pos for q in qs):
                off = True
                break
            small.append(x.operation, [pos[q] for q in qs])
        if off:
            c["as_answers"] = "FAIL an operation off the chain"
        else:
            p0 = float(Statevector(small).probabilities()[0])
            c["as_answers"] = "PASS" if abs(p0 - answers[f[:-5]]["p_all_zero"]) < 1e-9 else \
                f"FAIL {p0:.6f} against {answers[f[:-5]]['p_all_zero']:.6f}"
        c["ok"] = all(v == "PASS" for v in c.values())
        res[f[:-5]] = c
    # the exact difference between the two signs is 0 (Q1)
    sym = []
    for nm, v in answers.items():
        if "_p" in nm:
            m = nm.replace("_p", "_m")
            sym.append(abs(v["p_all_zero"] - answers[m]["p_all_zero"]))
    sym_ok = bool(sym) and max(sym) < 1e-12
    json.dump(dict(results=res, exact_sign_difference_max=max(sym) if sym else None),
              open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    print(f"q90_rz check {len(res) - len(fails)} of {len(res)} PASS; exact P(+eps) - P(-eps) at most "
          f"{max(sym) if sym else float('nan'):.1e}")
    ok = not fails and sym_ok
    print("q90_rz check ALL PASS" if ok else "q90_rz check FAILED")
    return 0 if ok else 1


def cmd_score(a):
    if getattr(a, "unride", None):                # form 2: write both parts' counts back first (one procedure line)
        cmd_unride(argparse.Namespace(ride=a.unride[0], a_out=a.unride[1], b_out=a.out))
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    pz = {}
    for nm, r in recs.items():
        pz[nm] = H.p_all_zero(cnt[nm], r["measured"], r["chain"])
    p00, s00 = pz["q90_t1_rz_e0"]
    rows, lines = [], ["q90_rz score: D = P(all 0 | +eps) - P(all 0 | -eps) per place and |eps| (2 SE)"]
    by_place = {}
    for nm in sorted(recs):
        r = recs[nm]
        if not r["eps_over_pi"] or r["eps_over_pi"] < 0:
            continue
        m = name_of(r["inserted_on"], -r["eps_over_pi"])
        (pp, sp), (pm, sm) = pz[nm], pz[m]
        d, se = pp - pm, math.hypot(sp, sm)
        w = "+ SIGN" if d > 2 * se else "- SIGN" if d < -2 * se else "NO SIGN SEEN"
        rows.append(dict(place=r["inserted_on"], eps_over_pi=r["eps_over_pi"], p_plus=pp, se_plus=sp, p_minus=pm,
                         se_minus=sm, D=d, se=se, word=w, R_plus=pp / p00 if p00 else None,
                         R_minus=pm / p00 if p00 else None))
        by_place.setdefault(r["inserted_on"], []).append((d, se))
        lines.append(f"  q{r['inserted_on']} |eps| {r['eps_over_pi']:.4f} pi: D {d:+.4f} ({se:.4f}): {w}")
    beside = {}
    for j, v in sorted(by_place.items()):
        md = sum(x for x, _ in v) / len(v)
        mse = math.sqrt(sum(s * s for _, s in v)) / len(v)
        beside[str(j)] = dict(mean_D=md, mean_D_se=mse)
        lines.append(f"  beside, no word: q{j} mean D over the |eps| {md:+.4f} ({mse:.4f})")
    lines.append(f"  beside, no word: P(all 0 | eps = 0) {p00:.4f} ({s00:.4f})")
    json.dump(dict(rows=rows, beside_mean_D=beside, p_all_zero_eps0=p00, se_eps0=s00),
              open(os.path.join(a.out, "score.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_ride(a):
    """Form 2: one job holding the circuits of two builds (A first, then B). Each build's own records stay in place."""
    from psf_os import job as J
    dev = S.load_dev(a.dev)
    if os.path.exists(a.ride):
        raise SystemExit(f"STOP: {a.ride} exists")
    runs = os.path.join(a.ride, "runs")
    os.makedirs(runs)
    part = {}
    shots = set()
    for src in (a.a_out, a.b_out):
        sr = os.path.join(src, "runs")
        for f in sorted(os.listdir(sr)):
            if f in part:
                raise SystemExit(f"STOP: {f} is in both builds")
            shutil.copy(os.path.join(sr, f), os.path.join(runs, f))
            if f.endswith(".json"):
                part[f[:-5]] = os.path.relpath(src, a.ride)
                shots.add(json.load(open(os.path.join(sr, f)))["shots"])
    man = J.assemble(dev, runs, os.path.join(a.ride, "job"), max_seconds=a.max_seconds,
                     extra=dict(ride=dict(parts=sorted(set(part.values())), of=part)))
    n = len(part)
    sh = max(shots)
    formula = 2.6 + 0.000269 * sum(json.load(open(os.path.join(runs, k + ".json")))["shots"] for k in part)
    dly = (man.get("delays") or {}).get("delay_seconds_per_shot") or 0.0
    est = dict(circuits=n, shots=sorted(shots), seconds_formula=round(formula, 1),
               seconds_formula_plus_delays=round(formula + sh * dly, 1), psf_os_model=man["qpu_seconds_model"])
    json.dump(est, open(os.path.join(a.ride, "estimate.json"), "w"), indent=1)
    print(f"q90_rz ride: one job of {n} circuits (shots {sorted(shots)}); formula {est['seconds_formula']} s, with the "
          f"delays' term {est['seconds_formula_plus_delays']} s; psf-os model {est['psf_os_model']} s")
    return 0


def cmd_unride(a):
    """After collect: write each part's rows back into its own OUT/job/raw_counts.json (pub numbers of its own
    manifest), so that each part's own scorer reads them unchanged."""
    rman = json.load(open(os.path.join(a.ride, "job", "manifest.json")))
    raw = json.load(open(os.path.join(a.ride, "job", "raw_counts.json")))
    by_name = {}
    for row in raw["rows"]:
        by_name[rman["cells"][rman["pubs"][int(row["pub"])]["cell"]]["name"]] = row["counts"]
    for out in (a.a_out, a.b_out):
        man = json.load(open(os.path.join(out, "job", "manifest.json")))
        rows = [dict(pub=i, counts=by_name[man["cells"][p["cell"]]["name"]]) for i, p in enumerate(man["pubs"])]
        json.dump(dict(fetched=raw.get("fetched"), job_id=raw.get("job_id"), status=raw.get("status"),
                       split_from=os.path.relpath(os.path.join(a.ride, "job", "raw_counts.json"), out), rows=rows),
                  open(os.path.join(out, "job", "raw_counts.json"), "w"))
        print(f"q90_rz unride: {len(rows)} rows written to {os.path.join(out, 'job', 'raw_counts.json')}")
    return 0


def cmd_fake(a):
    """Made-up counts (never a result): the circuit's exact distribution with a coherent rz(delta) added at the
    insertion point, then each qubit flipped with probability 0.02."""
    import numpy as np
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    rng = np.random.default_rng(a.seed)
    runs = os.path.join(a.out, "runs")
    man = json.load(open(os.path.join(a.out, "job", "manifest.json")))
    rows = []
    for i, p in enumerate(man["pubs"]):
        nm = man["cells"][p["cell"]]["name"]
        r = json.load(open(os.path.join(runs, nm + ".json")))
        chain = r["chain"]
        n = len(chain)
        u = EN.unitary_layers(chain, DEPTH)
        pos = {q: k for k, q in enumerate(chain)}
        small = QuantumCircuit(n)
        for x in u.data:
            small.append(x.operation, [pos[u.find_bit(q).index] for q in x.qubits])
        qc = small.copy()
        j = r["inserted_on"] if r["inserted_on"] is not None else 90
        qc.rz(r["eps_over_pi"] * math.pi + a.delta, pos[j])
        qc.compose(small.inverse(), inplace=True)
        pr = Statevector(qc).probabilities()
        out = rng.choice(len(pr), size=r["shots"], p=pr / pr.sum())
        flips = rng.random((r["shots"], n)) < 0.02
        counts = {}
        for o, fl in zip(out, flips):
            bits = [((o >> k) & 1) ^ int(fl[k]) for k in range(n)]
            key = "".join(str(b) for b in reversed(bits))
            counts[key] = counts.get(key, 0) + 1
        rows.append(dict(pub=i, counts=counts))
    json.dump(dict(fetched="FAKE (made-up counts; never a result)", job_id="FAKE", status="FAKE", rows=rows),
              open(os.path.join(a.out, "job", "raw_counts.json"), "w"))
    print(f"q90_rz fake: made-up counts written (coherent delta {a.delta})")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--avoid", default="results/edge-scan-2026-12-07/avoid_edges.json")
    b.add_argument("--start-at", type=int, default=84)
    b.add_argument("--n", type=int, default=12)
    b.add_argument("--places", default="89,90,91")
    b.add_argument("--eps", default="1/16,1/8,1/4")
    b.add_argument("--shots", type=int, default=4000)
    b.add_argument("--max-seconds", type=float, default=60)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    s = sub.add_parser("score")
    s.add_argument("out")
    s.add_argument("--unride", nargs=2, metavar=("RIDE_OUT", "A_OUT"),
                   help="form 2: first write the joined job's counts back into A_OUT (the demon) and OUT")
    r = sub.add_parser("ride")
    r.add_argument("a_out")
    r.add_argument("b_out")
    r.add_argument("ride")
    r.add_argument("dev")
    r.add_argument("--max-seconds", type=float, default=60)
    u = sub.add_parser("unride")
    u.add_argument("ride")
    u.add_argument("a_out")
    u.add_argument("b_out")
    k = sub.add_parser("fake")
    k.add_argument("out")
    k.add_argument("--seed", type=int, default=20261222)
    k.add_argument("--delta", type=float, default=0.0)
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "ride": cmd_ride, "unride": cmd_unride,
            "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
