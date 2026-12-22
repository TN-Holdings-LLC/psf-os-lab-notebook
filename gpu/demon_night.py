"""Draft 6-2 of 2026-12-07 (not declared): making order locally, a quantum Maxwell's demon with feed-forward.

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 6-2, built on the feed-forward
nights of 2026-11-16 and 2026-11-17 (prereg/feedforward_2026-11-16.md, prereg/ff_night_2026-11-17.md): the form
"a success the record's post-processing cannot reach".

Three qubits of a chain (hyp_common.chain_of, n = 3), B - A - C: A in the middle, coupled to B and to C.
  1. A is disordered on purpose: rx(theta) on A (P(A = 1) = sin^2(theta / 2)).
  2. B reads A: a CNOT A -> B (sx, CZ, sx-dagger on B), then B is measured mid-circuit (the record).
  3. Arm "FF": if B read 1, x on A (A is put back to |0> by the record). Arm "record only": nothing is done; the
     record is kept for after the job.
  4. A is used: a controlled ry(phi) from A on C (two CZ), so that C stays |0> only if A really is |0> when it is
     used. Then A and C are measured.
In the FF arm the noise-free C is |0> on every shot. In the record-only arm C reads 1 with probability
P(B = 1) sin^2(phi / 2), and no processing of the records afterwards restores those shots (the records can only tell
which shots to drop): the post-processing ceiling is 1 - P(B = 1) sin^2(phi / 2) without dropping shots.
The bookkeeping, per theta: order gained by A (P(A = 0) after, against before), the record's entropy (binary entropy
of P(B = 1)), and C's success.

  build   DEV OUT [--thetas 1/4,1/2,3/4,1] [--phi 1] [--shots 4000] [--max-seconds S]
          [--avoid AVOID_EDGES.json]   (angles in units of pi)
          [--place-readout READOUT.json --place-avoid LIST.json [--place-avoid LIST2.json] [--place-not-on OUT]]
          (2026-12-22g: B, A, C by gpu/demon_place.py's rule instead of the chain rule; without these options the
          build is unchanged)
  check   OUT DEV
  score   OUT
  fake    OUT [--seed N]

The reading (fixed before the data; binomial SEs, 2 SE):
  - DQ-1 per theta: P(C = 0) in the FF arm against the record-only arm's post-processing ceiling 1 - P(B = 1)
    sin^2(phi / 2) (computed from that arm's own record): BEYOND THE CEILING when above it by more than 2 SE,
    NOT BEYOND otherwise. A word on the FF arm's C, never a verdict on the device.
  - beside, no word: P(A = 0) before (exact) and after (FF arm), the record's entropy h(P(B = 1)) in bits, and the
    noise-free values (answers.json).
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
import demon_place as P  # noqa: E402  (2026-12-22g)


def logical(dev, chain, theta, phi, ff):
    from qiskit import ClassicalRegister, QuantumCircuit
    B, A, C = chain                                       # A in the middle: coupled to both B and C
    qc = QuantumCircuit(dev.num_qubits)
    # one classical register, as the feed-forward nights of 2026-11-16 and 11-17 (c[0] = B mid-circuit, c[1] = A,
    # c[2] = C): psf-os collects join_data().get_counts(), so a key is "C A B" with no space (rightmost = c[0])
    c = ClassicalRegister(3, "c")
    qc.add_register(c)
    qc.rx(theta * math.pi, A)
    qc.cx(A, B)
    qc.measure(B, c[0])
    if ff:
        with qc.if_test((c[0], 1)):
            qc.x(A)
    qc.barrier(A, B, C)
    qc.cry(phi * math.pi, A, C)
    qc.barrier(A, B, C)
    qc.measure(A, c[1])
    qc.measure(C, c[2])
    return qc


def exact(theta, phi, ff):
    p1 = math.sin(theta * math.pi / 2) ** 2               # P(B = 1) = P(A = 1) before
    pa0 = 1.0 if ff else 1 - p1                            # A after
    pc1 = 0.0 if ff else p1 * math.sin(phi * math.pi / 2) ** 2
    return dict(p_b1=p1, p_a0_before=1 - p1, p_a0_after=pa0, p_c0=1 - pc1,
                ceiling_without_dropping=1 - p1 * math.sin(phi * math.pi / 2) ** 2)


def h2(p):
    return 0.0 if p <= 0 or p >= 1 else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def tag(x):
    f = Fraction(x).limit_denominator(64)
    return f"{f.numerator}o{f.denominator}"


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    prec = None
    if a.place_readout:
        if a.avoid:
            raise SystemExit("STOP: --avoid and the placement rule's options together")
        chain, prec = P.place(dev, a.place_readout, a.place_avoid or [], a.place_not_on, rel_to=a.out)
        av = dict(avoided=prec["avoided_edges"], source=prec["avoid_lists"])
    else:
        bad, av = H.avoid_list(a.avoid)
        chain = H.chain_avoiding(dev, 3, bad) if av else H.chain_of(dev, 3)
    thetas = [float(Fraction(x)) for x in a.thetas.split(",")]
    phi = float(Fraction(a.phi))
    items, answers = [], {}
    for th in thetas:
        for ff in (1, 0):
            nm = f"demon_th{tag(th)}_{'ff' if ff else 'rec'}"
            qc = H.to_device(logical(dev, chain, th, phi, ff))
            answers[nm] = exact(th, phi, ff)
            ops = H.count_ops_deep(qc)
            items.append((nm, qc, dict(theta_over_pi=th, phi_over_pi=phi, ff=bool(ff), chain=chain,
                                       roles=dict(A=chain[1], B=chain[0], C=chain[2]), cz_planned=ops.get("cz", 0),
                                       clbits="one register c: c[0] = B mid-circuit, c[1] = A, c[2] = C")))
    extra = dict(avoided_edges=av["avoided"] if av else [], avoid_source=av["source"] if av else None)
    if prec:
        extra["placement"] = {k: v for k, v in prec.items() if k != "avoided_edges"}
    H.write_records(dev, a.out, items, "demon_night", "prereg/drafts-2026-12-07/demon_night.md", a.shots,
                    extra_rec=extra)
    if prec:
        json.dump(prec, open(os.path.join(a.out, "placement.json"), "w"), indent=1)
        for st in prec["steps"]:
            print(f"  placement rule, {st['step']}: {st['triples']}")
    json.dump(answers, open(os.path.join(a.out, "answers.json"), "w"), indent=1)
    open(os.path.join(a.out, "answers.sha256"), "w").write(
        hashlib.sha256(open(os.path.join(a.out, "answers.json"), "rb").read()).hexdigest() + "\n")
    est = H.assemble(dev, a.out, a.shots, len(items), dict(demon_night=dict(thetas=thetas, phi=phi, chain=chain)),
                     a.max_seconds)
    print(f"demon_night build: B, A, C = {chain}; thetas {thetas} pi, phi {phi} pi; {len(items)} circuits x {a.shots} "
          f"shots; formula {est['seconds_formula']} s, with the delays' term {est['seconds_formula_plus_delays']} s; "
          f"psf-os model {est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


def cmd_check(a):
    from qiskit import qpy
    dev = S.load_dev(a.dev)
    runs = os.path.join(a.out, "runs")
    res = {}
    for f in sorted(os.listdir(runs)):
        if not f.endswith(".json"):
            continue
        r = json.load(open(os.path.join(runs, f)))
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        c = H.common_checks(qc, dev, r["chain"], r["cz_planned"])
        c["avoided"] = H.avoided_cz_check(qc, r.get("avoided_edges"))
        ops = H.count_ops_deep(qc)
        c["feed_forward"] = "PASS" if (ops.get("if_else", 0) == 1) == r["ff"] else f"FAIL if_else {ops.get('if_else', 0)}"
        c["cz_is_three"] = "PASS" if ops.get("cz", 0) == 3 else f"FAIL {ops.get('cz', 0)} CZ (CNOT 1 + controlled ry 2)"
        c["ok"] = all(v == "PASS" for v in c.values())
        res[f[:-5]] = c
    st = self_test(a.out)
    for k, v in st.items():
        for path in ("aer", "join_data"):
            w = v[path]
            print(f"bit order, noise-free {k} ({path}): P(C=0) {w['p_c0']:.3f} (exact {v['exact_p_c0']:.3f}), "
                  f"P(B=1) {w['p_b1']:.3f} (exact {v['exact_p_b1']:.3f}): {'PASS' if w['ok'] else 'FAIL'}")
        b = v["backwards"]
        need = "must not read as exact" if b["required_to_fail"] else "not decisive on this arm"
        print(f"bit order, noise-free {k} (join_data read backwards, {need}): P(C=0) {b['p_c0']:.3f}, "
              f"P(B=1) {b['p_b1']:.3f}: {'PASS' if b['ok'] else 'FAIL'}")
        res[k]["bit_order"] = "PASS" if v["ok"] else "FAIL"
        res[k]["ok"] = res[k]["ok"] and v["ok"]
    json.dump(dict(results=res, bit_order=st), open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    print(f"demon_night check {len(res) - len(fails)} of {len(res)} PASS")
    print("demon_night check ALL PASS" if not fails else "demon_night check FAILED")
    return 0 if not fails else 1


def _split(counts):
    """{(B's record, A, C): n} from keys "C A B" of the one register c (rightmost character = c[0] = B), the form of
    the feed-forward nights' raw counts (results/ff-night-2026-11-17/*/job/raw_counts.json: one register "c", keys
    such as "001", no space)."""
    out = {}
    for key, v in counts.items():
        k = key.replace(" ", "")
        if len(k) != 3 or set(k) - {"0", "1"}:
            raise ValueError(f"a key that is not three bits: {key!r}")
        rec, aa, c = int(k[2]), int(k[1]), int(k[0])
        out[(rec, aa, c)] = out.get((rec, aa, c), 0) + v
    return out


def _probs(g):
    """P(C = 0) and P(B read 1) from _split's {(B's record, A, C): n}."""
    n = sum(g.values())
    return (sum(v for (b, aa, c), v in g.items() if c == 0) / n,
            sum(v for (b, aa, c), v in g.items() if b == 1) / n)


def self_test(out):
    """The order of the bits, fixed: a parse of known keys, then noise-free runs of the theta = pi/2 pair read through
    _split against the exact values (within 0.03), on two paths:
    - "aer": AerSimulator(...).run(...).result().get_counts() (the local path; keys may carry spaces, _split drops them);
    - "join_data": qiskit_aer.primitives.SamplerV2, result[0].join_data().get_counts() (the form psf-os's collect
      writes from a device, home's instruction f of 2026-12-07).
    On the join_data path the keys are also read backwards: on the feed-forward arm that must FAIL (C would follow B's
    record, P(C = 0) about 0.5 against 1). The record-only arm cannot tell the order (its keys are "000" and "111"), so
    its backward reading is recorded and not required to fail."""
    from qiskit import qpy
    from qiskit_aer import AerSimulator
    from qiskit_aer.primitives import SamplerV2
    assert _split({"001": 5}) == {(1, 0, 0): 5}           # B read 1, A 0, C 0
    assert _split({"100": 2, "010": 3}) == {(0, 0, 1): 2, (0, 1, 0): 3}
    runs = os.path.join(out, "runs")
    res = {}
    for nm in sorted(f[:-5] for f in os.listdir(runs) if f.endswith(".json")):
        r = json.load(open(os.path.join(runs, nm + ".json")))
        if abs(r["theta_over_pi"] - 0.5) > 1e-9:
            continue
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        e = exact(r["theta_over_pi"], r["phi_over_pi"], r["ff"])
        cnt_aer = AerSimulator(method="matrix_product_state").run(
            qc, shots=4000, seed_simulator=20261207).result().get_counts()
        job = SamplerV2(seed=20261207, options=dict(backend_options=dict(method="matrix_product_state")))
        cnt_jd = job.run([qc], shots=4000).result()[0].join_data().get_counts()
        row = dict(exact_p_c0=e["p_c0"], exact_p_b1=e["p_b1"], ff=r["ff"])
        for path, cnt in (("aer", cnt_aer), ("join_data", cnt_jd)):
            pc0, pb1 = _probs(_split(cnt))
            row[path] = dict(p_c0=pc0, p_b1=pb1, ok=abs(pc0 - e["p_c0"]) < 0.03 and abs(pb1 - e["p_b1"]) < 0.03)
        row["join_data_keys"] = dict(sorted(cnt_jd.items(), key=lambda kv: -kv[1])[:4])
        pc0, pb1 = _probs(_split({k.replace(" ", "")[::-1]: v for k, v in cnt_jd.items()}))
        bw_ok = abs(pc0 - e["p_c0"]) < 0.03 and abs(pb1 - e["p_b1"]) < 0.03
        row["backwards"] = dict(p_c0=pc0, p_b1=pb1, reads_as_exact=bw_ok,
                                required_to_fail=bool(r["ff"]), ok=(not bw_ok) if r["ff"] else True)
        row["ok"] = row["aer"]["ok"] and row["join_data"]["ok"] and row["backwards"]["ok"]
        res[nm] = row
    return res


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    ans = json.load(open(os.path.join(a.out, "answers.json")))
    rows, lines = [], ["demon_night score: DQ-1, P(C = 0) with feed-forward against the record-only ceiling"]
    for nm in sorted(n for n in recs if n.endswith("_ff")):
        rn = nm[:-3] + "_rec"
        f, g = _split(cnt[nm]), _split(cnt[rn])
        N, M = sum(f.values()), sum(g.values())
        pc0 = sum(v for (rb, aa, c), v in f.items() if c == 0) / N
        pa0 = sum(v for (rb, aa, c), v in f.items() if aa == 0) / N
        pb1 = sum(v for (rb, aa, c), v in g.items() if rb == 1) / M
        s2 = math.sin(recs[nm]["phi_over_pi"] * math.pi / 2) ** 2
        ceil = 1 - pb1 * s2
        se = math.sqrt(pc0 * (1 - pc0) / N + (s2 ** 2) * pb1 * (1 - pb1) / M)
        w = "BEYOND THE CEILING" if pc0 - ceil > 2 * se else "NOT BEYOND"
        rows.append(dict(theta_over_pi=recs[nm]["theta_over_pi"], p_c0_ff=pc0, ceiling=ceil, se=se, word=w,
                         p_a0_after_ff=pa0, p_a0_before_exact=ans[nm]["p_a0_before"], record_entropy_bits=h2(pb1),
                         exact=dict(ff=ans[nm], rec=ans[rn])))
        lines.append(f"  theta {recs[nm]['theta_over_pi']:.3f} pi: P(C=0) FF {pc0:.4f} against ceiling {ceil:.4f} "
                     f"(SE {se:.4f}): {w}; A order {ans[nm]['p_a0_before']:.3f} -> {pa0:.3f}, record {h2(pb1):.3f} bit")
    json.dump(rows, open(os.path.join(a.out, "score.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    """Made-up counts from the exact model with a little noise (5 % of shots flip C, 3 % flip A): never a result."""
    import random
    rng = random.Random(a.seed)
    runs = os.path.join(a.out, "runs")
    man = json.load(open(os.path.join(a.out, "job", "manifest.json")))
    rows = []
    for i, p in enumerate(man["pubs"]):
        nm = man["cells"][p["cell"]]["name"]
        r = json.load(open(os.path.join(runs, nm + ".json")))
        e = exact(r["theta_over_pi"], r["phi_over_pi"], r["ff"])
        counts = {}
        for _ in range(r["shots"]):
            b = int(rng.random() < e["p_b1"])
            aa = 0 if r["ff"] else b
            c = int(aa == 1 and rng.random() < math.sin(r["phi_over_pi"] * math.pi / 2) ** 2)
            aa ^= int(rng.random() < 0.03)
            c ^= int(rng.random() < 0.05)
            key = f"{c}{aa}{b}"                          # "C A B", one register
            counts[key] = counts.get(key, 0) + 1
        rows.append(dict(pub=i, counts=counts))
    json.dump(dict(fetched="FAKE (made-up counts for a dry run of score; never a result)", job_id="FAKE",
                   status="FAKE", rows=rows), open(os.path.join(a.out, "job", "raw_counts.json"), "w"))
    print("demon_night fake: made-up counts written (exact model, 5 % C flips, 3 % A flips)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--thetas", default="1/4,1/2,3/4,1")
    b.add_argument("--phi", default="1")
    b.add_argument("--shots", type=int, default=4000)
    b.add_argument("--max-seconds", type=float, default=120)
    b.add_argument("--avoid", default=None, help="tools/avoid_edges.py's list: no bond on an edge with reason a, b or c")
    b.add_argument("--place-readout", default=None, help="2026-12-22g rule: the readout job's readout.json")
    b.add_argument("--place-avoid", action="append", default=None, help="2026-12-22g rule: an avoid list (any reason)")
    b.add_argument("--place-not-on", action="append", default=[], help="2026-12-22g rule: another build's OUT")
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
