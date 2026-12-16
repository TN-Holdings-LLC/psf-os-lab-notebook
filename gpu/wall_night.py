"""Draft 6-3 of 2026-12-07 (not declared): when does resistance appear? A domain wall on a chain, free and interacting.

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 6-3, after the Ohm records
(results/ohm-2026-11-12 "Where Ohm's law appears, raw, 6 cycles", and the Ohm ruler nights).

A chain of n qubits (hyp_common.chain_of) starts as a domain wall: the left half |0>, the right half |1> (x). Then t
Trotter steps of a brickwork (even bonds, then odd bonds) of exp(-i J dt (XX + YY) / 2) per bond (the XX chain: free
fermions, no collisions) or the same with exp(-i Delta J dt ZZ / 2) added (the XXZ chain: interacting). Every qubit is
measured. M(t), the magnetisation carried across the wall, is the number of 1s in the left half. Without collisions
the wall spreads in proportion to t (ballistic); with them, the spread can slow toward sqrt(t) (diffusive, the regime
of Ohm's law). At readable depths only the start may show; the question is at which depth the two chains differ.

  build   DEV OUT [--n 12] [--steps 1,2,3] [--jdt 1/4] [--delta 1] [--shots 4000] [--max-seconds S]
          [--avoid AVOID_EDGES.json [--start-at Q]]
  check   OUT DEV
  score   OUT
  fake    OUT [--seed N]

Answers: the exact <Z> per qubit and M per circuit, by a state vector on the chain (n <= 20), in OUT/answers.json with
its sha256 (sealed as the declaration will say).

The reading (fixed before the data; SEs from the shot-by-shot spread of M, 2 SE):
  - WQ-1 per step t: M of the XX chain minus M of the XXZ chain on the device: CHAINS DIFFER when beyond 2 SE (with
    the sign written), NO DIFFERENCE SEEN otherwise; the exact difference beside it.
  - beside, no word: per circuit, whether the device's <Z> pattern reads against the exact one (mean square error at
    most half the exact pattern's mean square, the READS line of psf-verify's words), and M(t) of each chain, device
    and exact.
"""
import argparse
import hashlib
import json
import math
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hyp_common as H  # noqa: E402
import split1014 as S  # noqa: E402  (read only)


def steps_circuit(nq, chain, t, jdt, delta):
    from qiskit import QuantumCircuit
    n = len(chain)
    qc = QuantumCircuit(nq)
    for q in chain[n // 2:]:
        qc.x(q)
    for _ in range(t):
        for start in (0, 1):
            for i in range(start, n - 1, 2):
                a, b = chain[i], chain[i + 1]
                qc.rxx(jdt, a, b)
                qc.ryy(jdt, a, b)
                if delta:
                    qc.rzz(delta * jdt, a, b)
    return qc


def logical(dev, chain, t, jdt, delta):
    from qiskit import ClassicalRegister
    qc = steps_circuit(dev.num_qubits, chain, t, jdt, delta)
    qc.add_register(ClassicalRegister(len(chain), "meas"))
    qc.barrier(*chain)
    for k, q in enumerate(chain):
        qc.measure(q, k)
    return qc


def exact(chain, t, jdt, delta):
    from qiskit.quantum_info import Statevector
    n = len(chain)
    small = steps_circuit(n, list(range(n)), t, jdt, delta)
    p = Statevector(small).probabilities()
    z = [float(sum(pp * (1 - 2 * ((b >> i) & 1)) for b, pp in enumerate(p))) for i in range(n)]
    M = sum((1 - z[i]) / 2 for i in range(n // 2))
    return dict(z=z, M=M)


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    bad, av = H.avoid_list(a.avoid)
    chain = H.chain_avoiding(dev, a.n, bad, a.start_at) if av else H.chain_of(dev, a.n)
    steps = [int(x) for x in a.steps.split(",")]
    jdt = float(Fraction(a.jdt)) * math.pi
    items, answers = [], {}
    for t in steps:
        for name, delta in (("xx", 0.0), ("xxz", a.delta)):
            nm = f"wall_{name}_t{t}"
            qc = H.to_device(logical(dev, chain, t, jdt, delta))
            answers[nm] = exact(chain, t, jdt, delta)
            items.append((nm, qc, dict(chain=chain, measured=chain, steps=t, chain_kind=name, jdt=jdt, delta=delta,
                                       cz_planned=H.count_ops_deep(qc).get("cz", 0))))
    H.write_records(dev, a.out, items, "wall_night", "prereg/drafts-2026-12-07/wall_night.md", a.shots,
                    extra_rec=dict(avoided_edges=av["avoided"] if av else [], avoid_source=av["source"] if av else None))
    json.dump(answers, open(os.path.join(a.out, "answers.json"), "w"), indent=1)
    open(os.path.join(a.out, "answers.sha256"), "w").write(
        hashlib.sha256(open(os.path.join(a.out, "answers.json"), "rb").read()).hexdigest() + "\n")
    est = H.assemble(dev, a.out, a.shots, len(items), dict(wall_night=dict(steps=steps, jdt=jdt, delta=a.delta,
                                                                            chain=chain)), a.max_seconds)
    cz = {i[0]: i[2]["cz_planned"] for i in items}
    print(f"wall_night build: chain {chain[0]}..{chain[-1]} ({a.n} qubits), steps {steps}, J dt {jdt:.4f}, Delta "
          f"{a.delta}; {len(items)} circuits x {a.shots} shots; CZ {cz}; formula {est['seconds_formula']} s, with the "
          f"delays' term {est['seconds_formula_plus_delays']} s; psf-os model {est['psf_os_model']} s")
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
            p = Statevector(small).probabilities()
            z = [float(sum(pp * (1 - 2 * ((b >> i) & 1)) for b, pp in enumerate(p))) for i in range(len(pos))]
            err = max(abs(u - v) for u, v in zip(z, answers[f[:-5]]["z"]))
            c["as_answers"] = "PASS" if err < 1e-9 else f"FAIL max |dZ| {err:.2e}"
        c["ok"] = all(v == "PASS" for v in c.values())
        res[f[:-5]] = c
    json.dump(res, open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    print(f"wall_night check {len(res) - len(fails)} of {len(res)} PASS")
    print("wall_night check ALL PASS" if not fails else "wall_night check FAILED")
    return 0 if not fails else 1


def _M(counts, measured, left):
    """Mean and SE of M (1s among the left-half qubits) from the shot-by-shot values."""
    idx = [measured.index(q) for q in left]
    n = sum(counts.values())
    s1 = s2 = 0.0
    for key, v in counts.items():
        m = sum(1 for i in idx if key[len(key) - 1 - i] == "1")
        s1 += m * v
        s2 += m * m * v
    mean = s1 / n
    var = max(s2 / n - mean * mean, 0.0)
    return mean, math.sqrt(var / n)


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    ans = json.load(open(os.path.join(a.out, "answers.json")))
    steps = sorted({r["steps"] for r in recs.values()})
    rows, lines = [], ["wall_night score: WQ-1, M of the XX chain minus M of the XXZ chain, per step"]
    for t in steps:
        out = {}
        for kind in ("xx", "xxz"):
            nm = f"wall_{kind}_t{t}"
            r = recs[nm]
            n = len(r["chain"])
            m, se = _M(cnt[nm], r["measured"], r["chain"][: n // 2])
            zd = [H.z_of(cnt[nm], r["measured"], q)[0] for q in r["chain"]]
            zx = ans[nm]["z"]
            ms = sum(v * v for v in zx) / n
            mse = sum((u - v) ** 2 for u, v in zip(zd, zx)) / n
            out[kind] = dict(M=m, se=se, M_exact=ans[nm]["M"], reads=bool(mse <= ms / 2), mse=mse, mean_square=ms)
        d = out["xx"]["M"] - out["xxz"]["M"]
        se = math.hypot(out["xx"]["se"], out["xxz"]["se"])
        dx = out["xx"]["M_exact"] - out["xxz"]["M_exact"]
        w = "CHAINS DIFFER" if abs(d) > 2 * se else "NO DIFFERENCE SEEN"
        rows.append(dict(steps=t, d=d, se=se, d_exact=dx, word=w, sign="+" if d > 0 else "-", chains=out))
        lines.append(f"  t {t}: M xx {out['xx']['M']:.3f} xxz {out['xxz']['M']:.3f}, difference {d:+.3f} (SE {se:.3f}) "
                     f"exact {dx:+.3f}: {w}; reads xx {out['xx']['reads']} xxz {out['xxz']['reads']}")
    json.dump(rows, open(os.path.join(a.out, "score.json"), "w"), indent=1)
    # 2026-12-17 (the owner's decision 3 of 2026-12-16): the same numbers unrounded with the word's rule, beside
    json.dump(dict(rule="CHAINS DIFFER when |d| > 2 x se, else NO DIFFERENCE SEEN; d = M(xx) - M(xxz), se the two "
                        "SEs in quadrature", rows=[dict(steps=r["steps"], d=r["d"], se=r["se"], two_se=2 * r["se"],
                                                       word=r["word"]) for r in rows]),
              open(os.path.join(a.out, "score_exact.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    """Made-up counts: each qubit's <Z> = the exact <Z> shrunk by 0.9^steps (never a result)."""
    ans = json.load(open(os.path.join(a.out, "answers.json")))
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}

    def z(r, q):
        nm = next(k for k, v in recs.items() if v["export"]["qpy"] == r["export"]["qpy"])
        return ans[nm]["z"][r["chain"].index(q)] * 0.9 ** r["steps"]
    H.fake_counts(a.out, z, a.seed)
    print("wall_night fake: made-up counts written (exact <Z> x 0.9^steps, qubits independent)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--n", type=int, default=12)
    b.add_argument("--steps", default="1,2,3")
    b.add_argument("--jdt", default="1/4", help="J dt in units of pi")
    b.add_argument("--delta", type=float, default=1.0)
    b.add_argument("--shots", type=int, default=4000)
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
