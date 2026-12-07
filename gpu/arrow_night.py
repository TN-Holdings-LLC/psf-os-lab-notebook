"""Question 3 of 2026-12-07 g (DRAFT, not declared): does "forward, then back" return as well as "back, then forward"?

Workplace Claude, 2026-12-07; author The Architect. Home's instruction g of 2026-12-07 (the owner's decision at 14:53).

Two mirrors on the same chain from |0...0>: F = U then U-dagger, B = U-dagger then U, with U = s symmetric Trotter
steps of the transverse-field Ising chain (newq_common; a real Hamiltonian, J = h = 0.25) and U-dagger written as the
reversed sequence with negated angles. Noise-free both return to |0...0>. Because U^T = U, the middle states U|0...0>
and U-dagger|0...0> give the same probability to every outcome, so the two mirrors hold the same amount of |1> in the
middle (relaxation acts on both alike); checked on a state vector at build. Each pair on two places (the chain
scanned from the bottom, A, and from the top, B), so that a difference can be seen to follow the circuit or the place.

  build   DEV OUT [--n 12] [--steps 1,2,4] [--edges SCORE.json] [--drop-top 0.25] [--shots 4000] [--max-seconds S]
  check   OUT DEV      also: F and B of a pair have the same CZ count, the same count of every other gate, and the
                       same length in dt (psf_os.compiled.schedule on the record's instruction lengths)
  score   OUT
  fake    OUT [--seed N] [--tilt X]    made-up counts (never a result); --tilt X lowers every B mirror's return by X

The reading (fixed before the data; binomial SEs, 2 SE):
  - per place and s: D = P_F(all 0) - P_B(all 0); SAME BOTH WAYS when |D| <= 2 SE; FORWARD FIRST RETURNS MORE when
    D > 2 SE; BACKWARD FIRST RETURNS MORE when D < -2 SE.
  - beside, no word: whether D has the same sign at both places for each s; each qubit's own return in F and B.
"""
import argparse
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hyp_common as H  # noqa: E402
import newq_common as N  # noqa: E402
import split1014 as S  # noqa: E402  (read only)

DRAFT = "prereg/drafts-2026-12-07g/arrow_night.md"


def pair(dev, chain, steps, first):
    from qiskit import ClassicalRegister, QuantumCircuit
    nq = dev.num_qubits
    u, ud = N.tfim_u(nq, chain, steps), N.tfim_u_dagger(nq, chain, steps)
    qc = QuantumCircuit(nq)
    qc.add_register(ClassicalRegister(len(chain), "meas"))
    qc.compose(u if first == "F" else ud, inplace=True)
    qc.barrier(*chain)
    qc.compose(ud if first == "F" else u, inplace=True)
    qc.barrier(*chain)
    for k, q in enumerate(chain):
        qc.measure(q, k)
    return qc


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    bad, src = N.bad_edges_from(a.edges, a.drop_top)
    steps = [int(x) for x in a.steps.split(",")]
    middle = {s: N.same_probabilities(a.n, s) for s in steps}
    if max(middle.values()) > 1e-9:
        raise SystemExit(f"STOP: U|0> and U-dagger|0> differ in their probabilities: {middle}")
    items, chains = [], {}
    for place, top in (("A", False), ("B", True)):
        ch = N.path_scan(dev, a.n, bad, from_top=top, avoid_qubits=set(chains.get("A", [])) if top else ())
        if ch is None:
            raise SystemExit(f"STOP: no chain of {a.n} for place {place} (B shares no qubit with A)")
        chains[place] = ch
        for s in steps:
            for first in ("F", "B"):
                items.append((f"arrow_{place}_s{s}_{first}", H.to_device(pair(dev, ch, s, first)),
                              dict(place=place, steps=s, first=first, chain=ch, measured=ch,
                                   avoided_edges=src.get("edges", []),
                                   cz_planned=2 * 2 * s * (a.n - 1))))
    H.write_records(dev, a.out, items, "arrow_night", DRAFT, a.shots)
    json.dump(dict(max_probability_difference_of_middle_states=middle),
              open(os.path.join(a.out, "middle.json"), "w"), indent=1)
    est = H.assemble(dev, a.out, a.shots, len(items),
                     dict(arrow_night=dict(steps=steps, chains=chains, edges=src)), a.max_seconds)
    print(f"arrow_night build: places A {chains['A']} and B {chains['B']} ({a.n} qubits), steps {steps}; "
          f"middle states' largest probability difference {max(middle.values()):.1e}; {len(items)} circuits x "
          f"{a.shots} shots; formula {est['seconds_formula']} s, with the delays' term "
          f"{est['seconds_formula_plus_delays']} s; psf-os model {est['psf_os_model']} s")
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
            c["ideal"] = "PASS" if abs(p0 - 1) < 1e-9 else f"FAIL P(all 0) {p0:.6f}"
        info[f[:-5]] = dict(ops={k: v for k, v in H.count_ops_deep(qc).items() if k not in ("barrier", "measure")},
                            length_dt=N.length_dt(qc, dev), place=r["place"], steps=r["steps"], first=r["first"])
        res[f[:-5]] = c
    for nm, i in info.items():
        if i["first"] != "F":
            continue
        other = nm[:-1] + "B"
        same_ops = i["ops"] == info[other]["ops"]
        same_len = i["length_dt"] is not None and i["length_dt"] == info[other]["length_dt"]
        for k in (nm, other):
            res[k]["pair_gates"] = "PASS" if same_ops else f"FAIL {i['ops']} against {info[other]['ops']}"
            res[k]["pair_length"] = "PASS" if same_len else \
                f"FAIL {i['length_dt']} dt against {info[other]['length_dt']} dt"
    for k, c in res.items():
        c["ok"] = all(v == "PASS" for v in c.values())
    json.dump(dict(results=res, gates_and_lengths=info), open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    print(f"arrow_night check {len(res) - len(fails)} of {len(res)} PASS")
    print("arrow_night check ALL PASS" if not fails else "arrow_night check FAILED")
    return 0 if not fails else 1


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    out, lines = {}, ["arrow_night score: D = P_F(all 0) - P_B(all 0) (2 SE)"]
    for nm in sorted(recs):
        r = recs[nm]
        if r["first"] != "F":
            continue
        pf, sf = H.p_all_zero(cnt[nm], r["measured"], r["chain"])
        nb = nm[:-1] + "B"
        pb, sb = H.p_all_zero(cnt[nb], recs[nb]["measured"], r["chain"])
        d, se = pf - pb, (sf ** 2 + sb ** 2) ** 0.5
        w = ("SAME BOTH WAYS" if abs(d) <= 2 * se else
             "FORWARD FIRST RETURNS MORE" if d > 0 else "BACKWARD FIRST RETURNS MORE")
        key = f"{r['place']}_s{r['steps']}"
        out[key] = dict(place=r["place"], steps=r["steps"], p_F=pf, p_B=pb, D=d, se=se, word=w)
        lines.append(f"  {r['place']} s{r['steps']}: P_F {pf:.4f}, P_B {pb:.4f}, D {d:+.4f} ({se:.4f}): {w}")
    for s in sorted({v["steps"] for v in out.values()}):
        a_, b_ = out.get(f"A_s{s}"), out.get(f"B_s{s}")
        if a_ and b_:
            same = (a_["D"] > 0) == (b_["D"] > 0)
            lines.append(f"  beside, s{s}: D has {'the same sign' if same else 'opposite signs'} at A and B")
            out[f"sign_s{s}"] = "same" if same else "opposite"
    json.dump(out, open(os.path.join(a.out, "score.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    """Made-up counts (never a result): each qubit returns with probability (1 + r^(its CZ count)) / 2 at the high
    retention; --tilt lowers every B mirror's qubits by tilt / n each."""
    _, rhi = N.retention_from_split_night()

    def z(r, q):
        i, n = r["chain"].index(q), len(r["chain"])
        ncz = 2 * 2 * r["steps"] * (1 if i in (0, n - 1) else 2)
        p0 = (1 + rhi ** ncz) / 2 - (a.tilt / n if r["first"] == "B" else 0.0)
        return 2 * p0 - 1
    H.fake_counts(a.out, z, a.seed)
    print(f"arrow_night fake: made-up counts written (tilt {a.tilt})")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--n", type=int, default=12)
    b.add_argument("--steps", default="1,2,4")
    b.add_argument("--edges", default=None)
    b.add_argument("--drop-top", type=float, default=0.25)
    b.add_argument("--shots", type=int, default=4000)
    b.add_argument("--max-seconds", type=float, default=120)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    s = sub.add_parser("score")
    s.add_argument("out")
    k = sub.add_parser("fake")
    k.add_argument("out")
    k.add_argument("--seed", type=int, default=20261207)
    k.add_argument("--tilt", type=float, default=0.0)
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
