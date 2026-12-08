"""Draft 6-1 of 2026-12-07 (not declared): where does running backwards stop returning? A Loschmidt echo on a chain.

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 6-1.

The mirror the project already runs (U, then U-dagger) with one small rotation in the middle, on one qubit:
U(t), barrier, R(eps) on qubit j, barrier, U(t)-dagger, measure every qubit of the chain. eps = 0 is the plain mirror
(the machine's own errors only); how the return falls as eps grows, and where j sits, is the spread of the error
(a Loschmidt echo, a relative of out-of-time-order correlators). U(t) is t layers of: rx(a_i) and rz(b_i) on every
qubit (fixed angles, seed 20261207), CZ on the even bonds, CZ on the odd bonds. The chain is hyp_common.chain_of.

  build   DEV OUT [--n 12] [--depths 1,3] [--eps 0,1/32,1/16,1/8,1/4,1/2,1] [--axes rz,rx] [--places end,middle]
          [--shots 2000] [--max-seconds S]
          [--avoid AVOID_EDGES.json [--start-at Q]]       eps are in units of pi
  check   OUT DEV
  score   OUT                                   the words below, from OUT/job/raw_counts.json and OUT/answers.json
  fake    OUT [--seed N]                        made-up counts for a dry run of score (never a result)

Answers: the exact P(all 0) and <Z> per qubit of every circuit, by a state vector on the chain (n <= 20), written to
OUT/answers.json with its sha256 in OUT/answers.sha256 at build (sealed as the declaration will say).

The reading (fixed before the data; binomial SEs, 2 SE):
  - per (depth, axis, place, eps > 0): R = P(all 0) / P(all 0) of the same depth's eps = 0 circuit (device), against
    the exact ratio R_exact (the exact eps = 0 return is 1): FOLLOWS THE EXACT when |R - R_exact| <= 2 SE (SE of R by
    the delta method), BELOW THE EXACT / ABOVE THE EXACT otherwise. A word on how the device's echo falls with eps
    compared with the noise-free fall, never a verdict on the device.
  - beside, no word: per qubit, <Z>(eps) - <Z>(0), device and exact, inside and outside the insertion's light cone at
    depth t (|i - j| <= 2 t inside; outside the exact change is 0).
"""
import argparse
import json
import math
import os
import random
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hyp_common as H  # noqa: E402
import split1014 as S  # noqa: E402  (read only)


def unitary_layers(chain, t, seed=20261207):
    from qiskit import QuantumCircuit
    rng = random.Random(seed)
    n = len(chain)
    u = QuantumCircuit(max(chain) + 1)
    for _ in range(t):
        for q in chain:
            u.rx(rng.uniform(0.3, 2.8), q)
            u.rz(rng.uniform(0.3, 2.8), q)
        for i in range(0, n - 1, 2):
            u.cz(chain[i], chain[i + 1])
        for i in range(1, n - 1, 2):
            u.cz(chain[i], chain[i + 1])
    return u


def logical(dev, chain, t, eps, axis, j):
    from qiskit import ClassicalRegister, QuantumCircuit
    qc = QuantumCircuit(dev.num_qubits)
    qc.add_register(ClassicalRegister(len(chain), "meas"))
    u = unitary_layers(chain, t)
    big = QuantumCircuit(dev.num_qubits)
    big.compose(u, qubits=range(u.num_qubits), inplace=True)
    qc.compose(big, inplace=True)
    qc.barrier(*chain)
    if eps:
        (qc.rz if axis == "rz" else qc.rx)(eps * math.pi, j)
    qc.barrier(*chain)
    qc.compose(big.inverse(), inplace=True)
    qc.barrier(*chain)
    for k, q in enumerate(chain):
        qc.measure(q, k)
    return qc


def exact(chain, t, eps, axis, j):
    """(P(all 0), [<Z_i>]) of the noise-free circuit, on the chain alone."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    pos = {q: i for i, q in enumerate(chain)}
    n = len(chain)
    u = unitary_layers(chain, t)
    small = QuantumCircuit(n)
    for x in u.data:
        small.append(x.operation, [pos[u.find_bit(q).index] for q in x.qubits])
    qc = small.copy()
    if eps:
        (qc.rz if axis == "rz" else qc.rx)(eps * math.pi, pos[j])
    qc.compose(small.inverse(), inplace=True)
    sv = Statevector(qc)
    p = sv.probabilities()
    p0 = float(p[0])
    z = [float(sum(pp * (1 - 2 * ((b >> i) & 1)) for b, pp in enumerate(p))) for i in range(n)]
    return p0, z


def place_of(chain, place):
    return chain[0] if place == "end" else chain[len(chain) // 2]


def tag(eps):
    f = Fraction(eps).limit_denominator(64)
    return "0" if f == 0 else f"{f.numerator}o{f.denominator}"


def cmd_build(a):
    import hashlib
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    bad, av = H.avoid_list(a.avoid)
    chain = H.chain_avoiding(dev, a.n, bad, a.start_at) if av else H.chain_of(dev, a.n)
    depths = [int(x) for x in a.depths.split(",")]
    epss = [float(Fraction(x)) for x in a.eps.split(",")]
    if 0.0 not in epss:
        raise SystemExit("STOP: eps = 0 (the plain mirror) must be one of the steps")
    items, answers = [], {}
    for t in depths:
        cz = 2 * t * (a.n - 1)
        combos = [(0.0, "none", "none")] + [(e, ax, pl) for e in epss if e for ax in a.axes.split(",")
                                            for pl in a.places.split(",")]
        for e, ax, pl in combos:
            j = place_of(chain, pl) if e else None
            nm = f"echo_t{t}_{ax}_{pl}_e{tag(e)}"
            qc = H.to_device(logical(dev, chain, t, e, ax, j))
            p0, z = exact(chain, t, e, ax, j)
            answers[nm] = dict(p_all_zero=p0, z=z)
            items.append((nm, qc, dict(depth=t, eps_over_pi=e, axis=ax, place=pl, inserted_on=j, chain=chain,
                                       measured=chain, cz_planned=cz)))
    H.write_records(dev, a.out, items, "echo_night", "prereg/drafts-2026-12-07/echo_night.md", a.shots,
                    extra_rec=dict(avoided_edges=av["avoided"] if av else [], avoid_source=av["source"] if av else None))
    json.dump(answers, open(os.path.join(a.out, "answers.json"), "w"), indent=1)
    open(os.path.join(a.out, "answers.sha256"), "w").write(
        hashlib.sha256(open(os.path.join(a.out, "answers.json"), "rb").read()).hexdigest() + "\n")
    est = H.assemble(dev, a.out, a.shots, len(items), dict(echo_night=dict(depths=depths, eps=epss, chain=chain)),
                     a.max_seconds)
    print(f"echo_night build: chain {chain[0]}..{chain[-1]} ({a.n} qubits), depths {depths}, {len(items)} circuits x "
          f"{a.shots} shots; formula {est['seconds_formula']} s, with the delays' term "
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
                off = True  # reported as a FAIL, not raised (workplace 2026-12-08)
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
    json.dump(res, open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    print(f"echo_night check {len(res) - len(fails)} of {len(res)} PASS")
    print("echo_night check ALL PASS" if not fails else "echo_night check FAILED")
    return 0 if not fails else 1


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    ans = json.load(open(os.path.join(a.out, "answers.json")))
    rows, lines = [], ["echo_night score: R = P(all 0) / the same depth's eps = 0 (device) against R_exact"]
    for nm in sorted(recs):
        r = recs[nm]
        if not r["eps_over_pi"]:
            continue
        base = f"echo_t{r['depth']}_none_none_e0"
        p, sp = H.p_all_zero(cnt[nm], r["measured"], r["chain"])
        p0, sp0 = H.p_all_zero(cnt[base], recs[base]["measured"], r["chain"])
        R = p / p0 if p0 else float("nan")
        se = R * math.sqrt((sp / p) ** 2 + (sp0 / p0) ** 2) if p and p0 else float("nan")
        Rx = ans[nm]["p_all_zero"] / ans[base]["p_all_zero"]
        w = ("FOLLOWS THE EXACT" if abs(R - Rx) <= 2 * se else "BELOW THE EXACT" if R < Rx else "ABOVE THE EXACT")
        j, t, chain = r["inserted_on"], r["depth"], r["chain"]
        inside = [q for q in chain if abs(chain.index(q) - chain.index(j)) <= 2 * t]
        outside = [q for q in chain if q not in inside]

        def dz(qs):
            if not qs:
                return None, None
            dev_ = sum(H.z_of(cnt[nm], r["measured"], q)[0] - H.z_of(cnt[base], r["measured"], q)[0] for q in qs) / len(qs)
            ex = sum(ans[nm]["z"][chain.index(q)] - ans[base]["z"][chain.index(q)] for q in qs) / len(qs)
            return dev_, ex
        rows.append(dict(name=nm, depth=t, axis=r["axis"], place=r["place"], eps_over_pi=r["eps_over_pi"],
                         R=R, se=se, R_exact=Rx, word=w, dz_inside=dz(inside), dz_outside=dz(outside)))
        lines.append(f"  t{t} {r['axis']} {r['place']} eps {r['eps_over_pi']:.4f} pi: R {R:.4f} ({se:.4f}) exact "
                     f"{Rx:.4f}: {w}")
    json.dump(rows, open(os.path.join(a.out, "score.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[:10]))
    return 0


def cmd_fake(a):
    """Made-up counts: each qubit's <Z> = the exact <Z> shrunk by 0.85^depth (never a result)."""
    ans = json.load(open(os.path.join(a.out, "answers.json")))
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    def z2(r, q):
        nm = next(k for k, v in recs.items() if v["export"]["qpy"] == r["export"]["qpy"])
        return ans[nm]["z"][r["chain"].index(q)] * 0.85 ** r["depth"]
    H.fake_counts(a.out, z2, a.seed)
    print("echo_night fake: made-up counts written (exact <Z> x 0.85^depth, qubits independent)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--n", type=int, default=12)
    b.add_argument("--depths", default="1,3")
    b.add_argument("--eps", default="0,1/32,1/16,1/8,1/4,1/2,1")
    b.add_argument("--axes", default="rz,rx")
    b.add_argument("--places", default="end,middle")
    b.add_argument("--shots", type=int, default=2000)
    b.add_argument("--max-seconds", type=float, default=120)
    b.add_argument("--avoid", default=None, help="tools/avoid_edges.py's list: no bond on an edge with reason a, b or c")
    b.add_argument("--start-at", type=int, default=0, help="with --avoid: begin the scan for the chain at this qubit")
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    s = sub.add_parser("score")
    s.add_argument("out")
    k = sub.add_parser("fake")
    k.add_argument("out")
    k.add_argument("--seed", type=int, default=20261207)
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
