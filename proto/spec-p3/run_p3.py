"""P9 to P14 (README.md). python proto/spec-p3/run_p3.py [--out FILE]"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "gpu"))
sys.path.insert(0, os.path.join(ROOT, "notes", "spec_draft_2026-12-14"))
import p3                                                   # noqa: E402


def p9(lines):
    import avoid_edges as A
    import vectors as V
    got = {}
    for n in (174, 170):
        tmp = tempfile.mkdtemp()
        scan = os.path.join(tmp, "scan")
        meas = [0, 1]
        V.job_folder(scan, {"g_k01": V.counts_with_ones(meas, [0, 0], 10)},
                     {"g_k01": dict(k=1, edges=[[0, 1]], measured=meas)})
        rows = [dict(edge=f"{2 * i}-{2 * i + 1}", d=round(1 - i / 1000, 4), se=0.001, word="FALLS WITH CZ",
                     mean_z_at_kmax=0.5, negative_at_kmax=False) for i in range(n)]
        json.dump(dict(k=[0, 1], edges=n, falls=n, negative_at_kmax=[], rows=rows),
                  open(os.path.join(scan, "score.json"), "w"))
        out = os.path.join(tmp, "avoid.json")
        A.main(scan, out, 0.25, 0.5)
        got[n] = json.load(open(out))["counts"]["b"]
        shutil.rmtree(tmp)
    ok = got == {174: 44, 170: 42}
    lines.append(f"P9 (b) at share 0.25: 174 edges -> {got[174]} (round(43.5) = 44), 170 edges -> {got[170]} "
                 f"(round(42.5) = 42): {'PASS' if ok else 'FAIL'}")
    return ok


def p10(lines):
    from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
    from qiskit_aer.primitives import SamplerV2
    q, a, b = QuantumRegister(4, "q"), ClassicalRegister(2, "a"), ClassicalRegister(2, "b")
    qc = QuantumCircuit(q, a, b)
    qc.x(q[0])
    qc.x(q[3])                                               # a[0] = 1, a[1] = 0, b[0] = 0, b[1] = 1
    qc.measure(q[0], a[0])
    qc.measure(q[1], a[1])
    qc.measure(q[2], b[0])
    qc.measure(q[3], b[1])
    joined = SamplerV2().run([qc], shots=100).result()[0].join_data().get_counts()
    key = next(iter(joined))
    want = {qc.find_bit(x).index: v for x, v in zip([a[0], a[1], b[0], b[1]], [1, 0, 0, 1])}
    proposed = {i: int(key.replace(" ", "")[-1 - i]) for i in range(qc.num_clbits)}
    spaced = "10 01"                                         # the older per-register form: last register first
    words = spaced.split(" ")
    by_words = {}                                            # the other reading: words left to right = registers in order
    i = 0
    for reg, w in zip(qc.cregs, words):
        for j, ch in enumerate(reversed(w)):
            by_words[qc.find_bit(reg[j]).index] = int(ch)
        i += 1
    prop_spaced = {i: int(spaced.replace(" ", "")[-1 - i]) for i in range(qc.num_clbits)}
    ok = proposed == want and prop_spaced == want and len(joined) == 1
    lines.append(f"P10 two registers a(2), b(2): join_data key {key!r}; the proposed rule (spaces removed, rightmost = "
                 f"clbit 0 over qc.clbits) gives {proposed}, wanted {want}; on the spaced form {spaced!r} it gives "
                 f"{prop_spaced}; the other reading (words left to right as qc.cregs) gives {by_words}: "
                 f"{'PASS' if ok else 'FAIL'}")
    return ok


def p11(lines):
    from qiskit import QuantumCircuit
    res = []
    big = QuantumCircuit(15, 1)
    for k in range(15):
        big.h(k)
    big.measure(0, 0)
    try:
        p3.simulate(big)
        res.append("15 qubits: no stop")
    except p3.BoundExceeded as e:
        res.append(f"15 qubits: BoundExceeded ({e})")
    work = QuantumCircuit(14, 14)
    for k in range(14):
        work.h(k)
    work.measure(range(14), range(14))
    try:
        p3.simulate(work)
        res.append("14 qubits, 14 measurements: no stop")
    except p3.BoundExceeded as e:
        res.append(f"14 qubits, 14 measurements: BoundExceeded ({e})")
    inner = QuantumCircuit(2, 2)
    inner.h(0)
    inner.measure(0, 0)
    with inner.if_test((inner.clbits[0], 1)):
        inner.measure(1, 1)
    try:
        p3.simulate(inner)
        res.append("measure inside if: no stop")
    except p3.Unsupported as e:
        res.append(f"measure inside if: Unsupported ({e})")
    small = QuantumCircuit(2, 1)
    small.h(0)
    small.measure(0, 0)
    from psf_os import footprint as F
    same = len(p3.simulate(small)[0]) == len(F._simulate(small, ())[0]) == 2
    ok = res[0].startswith("15 qubits: Bound") and "Bound" in res[1] and "Unsupported" in res[2] and same
    lines.append(f"P11 {'; '.join(res)}; an ordinary circuit as psf-os: {same}: {'PASS' if ok else 'FAIL'}")
    return ok


def p12(lines):
    job = os.path.join(ROOT, "results", "avoid-pays-2026-12-14", "pays", "job")
    runs = os.path.join(ROOT, "results", "avoid-pays-2026-12-14", "pays", "runs")
    lst = os.path.join(ROOT, "results", "avoid-pays-2026-12-14", "avoid_edges_e.json")
    cli = subprocess.run([sys.executable, "-m", "psf_os", "cost", "--job", job, "--avoid", lst], capture_output=True,
                         text=True)
    fails_cli = [x for x in cli.stdout.splitlines() if "FAIL" in x]
    rows = p3.cost_per_circuit(job, runs)
    fails = [r["name"] for r in rows if r["layers"] == "FAIL"]
    # planted: a G mirror with one of its listed edges taking a CZ
    from psf_os import cost as C
    circuits, dev, _ = C.load_job(job)
    man = json.load(open(os.path.join(job, "manifest.json")))
    names = [man["cells"][p["cell"]]["name"] for p in man["pubs"]]
    i = names.index("pays_G0_mirror")
    rec = json.load(open(os.path.join(runs, "pays_G0_mirror.json")))
    e = rec["listed"][0]
    qc = circuits[i].copy()
    qc.cz(e[0], e[1])
    planted = C.circuit_row(qc, dev, avoid=[tuple(x) for x in rec["listed"]])["layers"]
    ok = not fails and planted == "FAIL"
    lines.append(f"P12 psf-os cost --avoid (one list for the job): exit {cli.returncode}, FAIL lines {len(fails_cli)}; "
                 f"per circuit with its own record's listed edges: FAIL on {fails or 'none'} of {len(rows)}; a CZ "
                 f"planted on G0's listed edge {e}: {planted}: {'PASS' if ok else 'FAIL'}")
    for x in fails_cli[:4]:
        lines.append(f"    psf-os cost: {x.strip()}")
    return ok


def p13(lines):
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import random_unitary
    import hyp_common as H
    two = QuantumCircuit(2)
    two.cz(0, 1)
    two.cz(0, 1)
    one = QuantumCircuit(2)
    one.cz(0, 1)
    rzz_half_pi = H.to_device(_rzz(math.pi / 2))
    rzz_tfim = H.to_device(_rzz(0.5))
    r = {"two CZ in a row": (2, p3.min_cz(two)), "one CZ": (1, p3.min_cz(one)),
         "rzz(pi/2) as compiled": (rzz_half_pi.count_ops().get("cz", 0), p3.min_cz(rzz_half_pi)),
         "rzz(0.5) as compiled (the TFIM step)": (rzz_tfim.count_ops().get("cz", 0), p3.min_cz(rzz_tfim)),
         "random unitary (seed 1217)": (None, p3.min_cz(random_unitary(4, seed=1217)))}
    ok = r["two CZ in a row"][1] == 0 and r["one CZ"][1] == 1 and r["random unitary (seed 1217)"][1] == 3
    lines.append("P13 the CZ as written, and the least by KAK: " +
                 "; ".join(f"{k}: written {w}, least {m}" for k, (w, m) in r.items()) + f": {'PASS' if ok else 'FAIL'}")
    return ok


def _rzz(t):
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(2)
    qc.rzz(t, 0, 1)
    return qc


def p14(lines):
    cases = {"/somewhere/else/edges": "OUT/edges", os.path.join(ROOT, "results", "x"): os.path.join("results", "x"),
             "results/y": os.path.join("results", "y")}
    got = {k: p3.where(k) for k in cases}
    ok = got == cases and not any(os.path.isabs(v) for v in got.values())
    lines.append(f"P14 where(): {len(cases)} cases as wanted, none absolute: {'PASS' if ok else 'FAIL'}")
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    import psf_os
    import qiskit
    lines = [f"psf-os {psf_os.__version__}, qiskit {qiskit.__version__}", ""]
    res = {}
    for nm, fn in (("P9", p9), ("P10", p10), ("P11", p11), ("P12", p12), ("P13", p13), ("P14", p14)):
        try:
            res[nm] = fn(lines)
        except Exception as e:                              # noqa: BLE001  (one item stops; the others go on)
            res[nm] = False
            lines.append(f"{nm} stopped: {type(e).__name__}: {e}")
    lines.append("")
    lines.append("; ".join(f"{k} {'PASS' if v else 'FAIL'}" for k, v in res.items()))
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    return 0 if all(res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
