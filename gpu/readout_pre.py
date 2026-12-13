"""DRAFT (not declared), 2026-12-14: the small readout job run before a placement night, for the avoid list's readout
rule (e) (the owner's decision of 2026-12-13: threshold 0.90, from a small readout job run first).

Workplace Claude, 2026-12-14; author The Architect. Home's instruction of 2026-12-14, item 1.

Two circuits on every working qubit of the device (every qubit not marked failed in the device record), measured at
once: readout0 prepares |0...0>, readout1 prepares |1...1> (one x on each qubit). No two-qubit gate. Per qubit,
P(0 | |0>) and P(1 | |1>) are read from the counts. The records carry role readout0 / readout1 and the measured
qubits, the same shape as the readout pairs of the size night, so tools/avoid_edges_v2.py's readout_shares reads them
(the definition of rule (e) is that function's).

  build   DEV OUT [--shots 4000] [--max-seconds S]
  check   OUT DEV      gates (x, measure, barrier only), every working qubit measured once, readout1 one x per qubit
                       before its measurement, readout0 no x; no failed qubit touched
  score   OUT [--below 0.90]   per qubit P(0 | |0>), P(1 | |1>) and their SEs (readout.json, score.txt); beside, the
                       qubits whose smaller share is below the threshold
  fake    OUT [--seed N] [--bad Q:P0:P1,...]   made-up counts (never a result): every qubit 0.98 / 0.96 unless named

Reads the device record's couplers, failed lists and instruction lengths only; no error number. 2 circuits x 4 000
shots: 2.6 + 2.69e-4 x 2 x 4 000 = 4.8 s by the formula.
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hyp_common as H  # noqa: E402
import split1014 as S  # noqa: E402  (read only)

DRAFT = "prereg/drafts-2026-12-14/avoid_pays.md"


def working_qubits(dev):
    failed = set(dev.failed_qubits)
    return [q for q in range(dev.num_qubits) if q not in failed]


def circuit(dev, qubits, ones):
    from qiskit import ClassicalRegister, QuantumCircuit
    qc = QuantumCircuit(dev.num_qubits)
    qc.add_register(ClassicalRegister(len(qubits), "meas"))
    if ones:
        for q in qubits:
            qc.x(q)
    qc.barrier(*qubits)
    for k, q in enumerate(qubits):
        qc.measure(q, k)
    return qc


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    qs = working_qubits(dev)
    items = []
    for ones in (0, 1):
        items.append((f"readout_pre_ro{ones}", H.to_device(circuit(dev, qs, ones)),
                      dict(role=f"readout{ones}", chain=qs, measured=qs, cz_planned=0)))
    H.write_records(dev, a.out, items, "readout_pre", DRAFT, a.shots)
    est = H.assemble(dev, a.out, a.shots, len(items), dict(readout_pre=dict(qubits=len(qs))), a.max_seconds)
    print(f"readout_pre build: {len(qs)} working qubits of {dev.num_qubits} (failed {sorted(dev.failed_qubits)}); "
          f"{len(items)} circuits x {a.shots} shots; formula {est['seconds_formula']} s, with the delays' term "
          f"{est['seconds_formula_plus_delays']} s; psf-os model {est['psf_os_model']} s")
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
        c = {}
        ops = H.count_ops_deep(qc)
        bad = sorted(set(ops) - {"x", "measure", "barrier"})
        c["gates"] = "PASS" if not bad else f"FAIL {bad}"
        failed = set(dev.failed_qubits)
        want = set(working_qubits(dev))
        seen_m, seen_x, order_ok, used = {}, {}, True, set()
        for x in qc.data:
            q = [qc.find_bit(b).index for b in x.qubits]
            if x.operation.name == "barrier":
                continue
            used |= set(q)
            if x.operation.name == "x":
                seen_x[q[0]] = seen_x.get(q[0], 0) + 1
                if q[0] in seen_m:
                    order_ok = False
            elif x.operation.name == "measure":
                seen_m[q[0]] = seen_m.get(q[0], 0) + 1
        c["measured"] = "PASS" if set(seen_m) == want and all(v == 1 for v in seen_m.values()) and \
            r["measured"] == sorted(want) else f"FAIL {len(seen_m)} measured, {len(want)} working"
        if r["role"] == "readout1":
            c["prepared"] = "PASS" if set(seen_x) == want and all(v == 1 for v in seen_x.values()) and order_ok \
                else f"FAIL x on {len(seen_x)} qubits, {len(want)} working"
        else:
            c["prepared"] = "PASS" if not seen_x else f"FAIL x on {len(seen_x)} qubits"
        c["failed_qubits"] = "PASS" if not (used & failed) else f"FAIL {sorted(used & failed)[:6]}"
        c["ok"] = all(v == "PASS" for v in c.values())
        res[f[:-5]] = c
    json.dump(res, open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    print(f"readout_pre check {len(res) - len(fails)} of {len(res)} PASS")
    print("readout_pre check ALL PASS" if not fails else "readout_pre check FAILED")
    return 0 if not fails else 1


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    share = {}
    for nm, r in recs.items():
        meas = r["measured"]
        counts = cnt[nm]
        n = sum(counts.values())
        for j, q in enumerate(meas):
            n1 = sum(v for key, v in counts.items() if key.replace(" ", "")[-1 - j] == "1")
            p = (n - n1) / n if r["role"] == "readout0" else n1 / n
            share.setdefault(q, {})["p0_given_0" if r["role"] == "readout0" else "p1_given_1"] = p
            share[q]["se0" if r["role"] == "readout0" else "se1"] = math.sqrt(p * (1 - p) / n)
    low = sorted(q for q, v in share.items() if min(v["p0_given_0"], v["p1_given_1"]) < a.below)
    out = dict(below=a.below, qubits={str(q): v for q, v in sorted(share.items())}, low_qubits=low)
    json.dump(out, open(os.path.join(a.out, "readout.json"), "w"), indent=1)
    mins = sorted(min(v["p0_given_0"], v["p1_given_1"]) for v in share.values())
    lines = [f"readout_pre score: {len(share)} qubits; the smaller share P(0 | |0>), P(1 | |1>) per qubit: lowest "
             f"{mins[0]:.3f}, median {mins[len(mins) // 2]:.3f}, highest {mins[-1]:.3f}",
             f"  below {a.below}: {low if low else 'none'}"]
    for q in low:
        v = share[q]
        lines.append(f"  qubit {q}: P(0 | |0>) {v['p0_given_0']:.3f} ({v['se0']:.3f}), P(1 | |1>) {v['p1_given_1']:.3f} "
                     f"({v['se1']:.3f})")
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    bad = {}
    for item in (a.bad.split(",") if a.bad else []):
        q, p0, p1 = item.split(":")
        bad[int(q)] = (float(p0), float(p1))

    def z(r, q):
        p0, p1 = bad.get(q, (0.98, 0.96))
        return 2 * p0 - 1 if r["role"] == "readout0" else 1 - 2 * p1
    H.fake_counts(a.out, z, a.seed)
    print(f"readout_pre fake: made-up counts written (named qubits {sorted(bad)})")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--shots", type=int, default=4000)
    b.add_argument("--max-seconds", type=float, default=30)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    s = sub.add_parser("score")
    s.add_argument("out")
    s.add_argument("--below", type=float, default=0.90)
    k = sub.add_parser("fake")
    k.add_argument("out")
    k.add_argument("--seed", type=int, default=20261214)
    k.add_argument("--bad", default="")
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
