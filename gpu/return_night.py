"""Question 1 of 2026-12-07 g (DRAFT, not declared): does a chain return to its start more than the exact evolution says?

Workplace Claude, 2026-12-07; author The Architect. Home's instruction g of 2026-12-07 (the owner's decision at 14:53).

No mirror: a start state, s symmetric Trotter steps of the transverse-field Ising chain (newq_common.tfim_step,
J = h = 0.25), then every qubit of the chain measured; the count of shots that read the start state again is the
return. Starts: |0101...>, |1010...> (half the qubits in |1>, so relaxation toward |0> does not by itself push the
count toward the start) and |00...0> (a copy whose return relaxation can raise). For each start a readout circuit
(the start prepared and measured at once) sits in the same job.

  build   DEV OUT [--n 12] [--steps 1,2,4,6,8] [--edges SCORE.json] [--drop-top 0.25] [--shots 4000] [--max-seconds S]
  check   OUT DEV
  score   OUT
  fake    OUT [--seed N] [--lift NAME:X]   made-up counts (never a result); --lift adds X to one circuit's return

Answers (sealed at build, OUT/answers.json and its sha256): the exact return P_exact of every circuit by a state vector
on the chain, and 1 / 2^n. The exact return of |0101...> and |1010...> equals that of |00...0> at every step (the
chain's symmetry; checked at build).

The reading (fixed before the data; binomial SEs, 2 SE), only where P_exact >= 10 / 2^n:
  - per (start, s): FOLLOWS THE EXACT when |P - P_exact| <= 2 SE; BELOW THE EXACT or ABOVE THE EXACT otherwise.
  - beside, no word: D = P(alternating start) - P(|00...0>) at the same s (exact D = 0); the readout return of each
    start; the model numbers of newq_common.model_p at both retentions.
"""
import argparse
import hashlib
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hyp_common as H  # noqa: E402
import newq_common as N  # noqa: E402
import split1014 as S  # noqa: E402  (read only)

DRAFT = "prereg/drafts-2026-12-07g/return_night.md"


def starts_of(n):
    return {"alt01": "01" * (n // 2), "alt10": "10" * (n // 2), "zeros": "0" * n}


def prep(qc, chain, bits):
    """bits is written as a key: its rightmost character is chain[0]."""
    for i, c in enumerate(reversed(bits)):
        if c == "1":
            qc.x(chain[i])


def logical(dev, chain, bits, steps):
    from qiskit import ClassicalRegister, QuantumCircuit
    qc = QuantumCircuit(dev.num_qubits)
    qc.add_register(ClassicalRegister(len(chain), "meas"))
    prep(qc, chain, bits)
    qc.barrier(*chain)
    if steps:
        qc.compose(N.tfim_u(dev.num_qubits, chain, steps), inplace=True)
        qc.barrier(*chain)
    for k, q in enumerate(chain):
        qc.measure(q, k)
    return qc


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    bad, src = N.bad_edges_from(a.edges, a.drop_top)
    chain = N.path_scan(dev, a.n, bad)
    if chain is None:
        raise SystemExit(f"STOP: no chain of {a.n} after the dropped edges")
    steps = [int(x) for x in a.steps.split(",")]
    items, answers = [], dict(one_over_2n=1 / 2 ** a.n, circuits={})
    for sname, bits in starts_of(a.n).items():
        for s in [0] + steps:
            nm = f"ret_{sname}_s{s}" if s else f"ret_{sname}_readout"
            lq = logical(dev, chain, bits, s)
            pe = float(N.probs(N.on_chain(lq, chain))[int(bits, 2)])
            answers["circuits"][nm] = dict(p_exact=pe)
            items.append((nm, H.to_device(lq), dict(start=sname, start_bits=bits, steps=s, chain=chain,
                                                    measured=chain, cz_planned=2 * s * (a.n - 1),
                                                    avoided_edges=src.get("edges", []))))
    for s in steps:
        z = answers["circuits"][f"ret_zeros_s{s}"]["p_exact"]
        for sn in ("alt01", "alt10"):
            if abs(answers["circuits"][f"ret_{sn}_s{s}"]["p_exact"] - z) > 1e-9:
                raise SystemExit(f"STOP: the exact return of {sn} differs from zeros at s = {s}")
    H.write_records(dev, a.out, items, "return_night", DRAFT, a.shots)
    json.dump(answers, open(os.path.join(a.out, "answers.json"), "w"), indent=1)
    open(os.path.join(a.out, "answers.sha256"), "w").write(
        hashlib.sha256(open(os.path.join(a.out, "answers.json"), "rb").read()).hexdigest() + "\n")
    est = H.assemble(dev, a.out, a.shots, len(items), dict(return_night=dict(steps=steps, chain=chain, edges=src)),
                     a.max_seconds)
    print(f"return_night build: chain {chain} ({a.n} qubits; edges {src['source']} drop_top {src.get('drop_top')} "
          f"dropped {src.get('dropped')}), steps {steps}, {len(items)} circuits x "
          f"{a.shots} shots; formula {est['seconds_formula']} s, with the delays' term "
          f"{est['seconds_formula_plus_delays']} s; psf-os model {est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


def cmd_check(a):
    from qiskit import qpy
    dev = S.load_dev(a.dev)
    runs = os.path.join(a.out, "runs")
    ans = json.load(open(os.path.join(a.out, "answers.json")))["circuits"]
    res = {}
    for f in sorted(os.listdir(runs)):
        if not f.endswith(".json"):
            continue
        r = json.load(open(os.path.join(runs, f)))
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        c = H.common_checks(qc, dev, r["chain"], r["cz_planned"])
        c["avoided"] = N.avoided_check(qc, r.get("avoided_edges", []))
        small = N.on_chain(qc, r["chain"])
        if small is None:
            c["as_answers"] = "FAIL an operation off the chain"
        else:
            pe = float(N.probs(small)[int(r["start_bits"], 2)])
            c["as_answers"] = "PASS" if abs(pe - ans[f[:-5]]["p_exact"]) < 1e-9 else f"FAIL {pe:.6f}"
        meas = [qc.find_bit(x.qubits[0]).index for x in qc.data if x.operation.name == "measure"]
        c["measured"] = "PASS" if meas == r["measured"] else f"FAIL {meas[:4]}"
        c["ok"] = all(v == "PASS" for v in c.values())
        res[f[:-5]] = c
    json.dump(res, open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    print(f"return_night check {len(res) - len(fails)} of {len(res)} PASS")
    print("return_night check ALL PASS" if not fails else "return_night check FAILED")
    return 0 if not fails else 1


def _ret(counts, bits):
    n = sum(counts.values())
    k = sum(v for key, v in counts.items() if key.replace(" ", "") == bits)
    p = k / n
    return p, (p * (1 - p) / n) ** 0.5


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    A = json.load(open(os.path.join(a.out, "answers.json")))
    ans, floor = A["circuits"], A["one_over_2n"]
    rlo, rhi = N.retention_from_split_night()
    rows, lines = {}, ["return_night score: the return P against P_exact (2 SE), where P_exact >= 10 / 2^n"]
    for nm in sorted(recs):
        r = recs[nm]
        p, se = _ret(cnt[nm], r["start_bits"])
        pe = ans[nm]["p_exact"]
        row = dict(start=r["start"], steps=r["steps"], p=p, se=se, p_exact=pe,
                   model_low=N.model_p(pe, len(r["chain"]), r["cz_planned"], rlo),
                   model_high=N.model_p(pe, len(r["chain"]), r["cz_planned"], rhi))
        if r["steps"] and pe >= 10 * floor:
            row["word"] = ("FOLLOWS THE EXACT" if abs(p - pe) <= 2 * se else
                           "ABOVE THE EXACT" if p > pe else "BELOW THE EXACT")
        elif r["steps"]:
            row["word"] = None
            row["why_no_word"] = "P_exact below 10 / 2^n"
        rows[nm] = row
        if r["steps"]:
            lines.append(f"  {r['start']} s{r['steps']}: P {p:.4f} ({se:.4f}), exact {pe:.4f}, model "
                         f"{row['model_low']:.4f}-{row['model_high']:.4f}: {row.get('word') or 'no word'}")
        else:
            lines.append(f"  {r['start']} readout: P {p:.4f} ({se:.4f})")
    beside = {}
    for nm, row in rows.items():
        if row["start"] == "zeros" or not row["steps"]:
            continue
        z = rows[f"ret_zeros_s{row['steps']}"]
        beside[nm] = dict(D=row["p"] - z["p"], se=(row["se"] ** 2 + z["se"] ** 2) ** 0.5)
    json.dump(dict(rows=rows, beside_alt_minus_zeros=beside), open(os.path.join(a.out, "score.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    """Made-up counts (never a result): the start read back with probability model_p at the high retention, the rest
    of the shots spread at random over the other outcomes; --lift NAME:X adds X to one circuit's return."""
    rng = random.Random(a.seed)
    ans = json.load(open(os.path.join(a.out, "answers.json")))["circuits"]
    _, rhi = N.retention_from_split_night()
    lift = {}
    for x in a.lift or []:
        k, v = x.split(":")
        lift[k] = float(v)
    man = json.load(open(os.path.join(a.out, "job", "manifest.json")))
    rows = []
    for i, p in enumerate(man["pubs"]):
        nm = man["cells"][p["cell"]]["name"]
        r = json.load(open(os.path.join(a.out, "runs", nm + ".json")))
        n = len(r["chain"])
        q = min(1.0, N.model_p(ans[nm]["p_exact"], n, r["cz_planned"], rhi) + lift.get(nm, 0.0))
        counts = {}
        for _ in range(r["shots"]):
            key = r["start_bits"] if rng.random() < q else format(rng.randrange(2 ** n), f"0{n}b")
            counts[key] = counts.get(key, 0) + 1
        rows.append(dict(pub=i, counts=counts))
    json.dump(dict(fetched="FAKE (made-up counts for a dry run of score; never a result)", job_id="FAKE",
                   status="FAKE", rows=rows), open(os.path.join(a.out, "job", "raw_counts.json"), "w"))
    print("return_night fake: made-up counts written" + (f" (lifted: {lift})" if lift else ""))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--n", type=int, default=12)
    b.add_argument("--steps", default="1,2,4,6,8")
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
    k.add_argument("--lift", action="append")
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
