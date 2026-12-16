"""M1 to M4 (README.md). M1 runs psf-os's own R5 tests with footprint._simulate wrapped (this file is also the pytest
plugin that wraps it); M2 to M4 run here.

    python proto/r5-mps/compare.py PSFOS_DIR [--out FILE]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import mps_sim as M                                         # noqa: E402

STATS = dict(calls=0, compared=0, raised=0, mismatches=[], seconds_sv=0.0, seconds_mps=0.0)


def same_branches(a, b, tol=1e-9):
    """'' when two branch lists agree (count, order, bits, probability, state up to a phase), else the first reason."""
    if len(a) != len(b):
        return f"{len(a)} branches against {len(b)}"
    for i, ((p1, sv, b1), (p2, st, b2)) in enumerate(zip(a, b)):
        if list(b1) != list(b2):
            return f"branch {i}: bits {b1} against {b2}"
        if abs(p1 - p2) > tol:
            return f"branch {i}: p {p1} against {p2}"
        v1 = np.asarray(sv.data)
        v2 = st.dense()
        if abs(abs(np.vdot(v1, v2)) - 1) > tol:
            return f"branch {i}: overlap {abs(np.vdot(v1, v2))}"
    return ""


def compare_sim(orig, qc, stops):
    t = time.time()
    r1 = orig(qc, stops)
    STATS["seconds_sv"] += time.time() - t
    t = time.time()
    r2 = M.simulate(qc, stops)
    STATS["seconds_mps"] += time.time() - t
    why = same_branches(r1[0], r2[0])
    for k in r1[1]["at"]:
        why = why or (same_branches(r1[1]["at"][k], r2[1]["at"].get(k, [])) and f"stop {k}: " +
                      same_branches(r1[1]["at"][k], r2[1]["at"].get(k, [])))
    return r1, why


# ---- the pytest plugin (M1)
def pytest_configure(config):
    from psf_os import footprint as F
    orig = F._simulate

    def wrapped(qc, stops):
        STATS["calls"] += 1
        try:
            r1, why = compare_sim(orig, qc, stops)
        except ValueError:
            STATS["raised"] += 1
            raise
        STATS["compared"] += 1
        if why:
            STATS["mismatches"].append(why)
        return r1
    F._simulate = wrapped


def pytest_unconfigure(config):
    path = os.environ.get("R5_MPS_STATS")
    if path:
        json.dump(STATS, open(path, "w"), indent=1)


# ---- M3's made-up circuits
def random_circuit(rng, n):
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(n, n)
    for _ in range(int(rng.integers(3, 7))):
        for q in range(n):
            g = int(rng.integers(0, 4))
            if g == 0:
                qc.rx(float(rng.uniform(0, np.pi)), q)
            elif g == 1:
                qc.ry(float(rng.uniform(0, np.pi)), q)
            elif g == 2:
                qc.x(q)
        for q in range(int(rng.integers(0, 2)), n - 1, 2):
            if rng.random() < 0.7:
                qc.cz(q, q + 1)
        kind = int(rng.integers(0, 4))
        m = int(rng.integers(0, n))
        if kind == 0:
            qc.measure(m, m)
            t = (m + 1) % n if n > 1 else m
            with qc.if_test((qc.clbits[m], 1)):
                qc.x(t)
                if n > 2:
                    qc.cz(t, (t + 1) % n) if abs(t - (t + 1) % n) == 1 else qc.x(t)
        elif kind == 1:
            qc.measure(m, m)
        elif kind == 2:
            qc.reset(m)
    qc.measure(0, 0)                                # one final measurement (all n would branch 2^n ways)
    return qc


def wall_like(n):
    import math
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(n, n + 1)

    def step():
        for q in range(n):
            qc.rx(0.25, q)
        for q in range(n - 1):
            qc.rzz(0.5, q, q + 1)
        for q in range(n):
            qc.rx(0.25, q)
    for q in range(0, n, 2):
        qc.x(q)
    step()
    step()
    mid = n // 2
    qc.measure(mid, n)
    with qc.if_test((qc.clbits[n], 1)):
        qc.x(mid + 1)
    step()
    step()
    qc.measure(0, 0)                                # one final measurement (all n would branch 2^n ways)
    _ = math
    return qc


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("psfos")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    import psf_os
    import qiskit
    from psf_os import footprint as F
    lines = [f"psf-os {psf_os.__version__}, qiskit {qiskit.__version__}", ""]
    ok = True

    # M1
    stats = os.path.join(HERE, ".m1_stats.json")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([HERE, a.psfos, os.environ.get("PYTHONPATH", "")]),
               R5_MPS_STATS=stats, TOQB_DIR=ROOT)
    t = time.time()
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "compare",
                        "tests/test_footprint.py", "tests/test_park_default.py", "tests/test_park_likely.py"],
                       cwd=a.psfos, env=env, capture_output=True, text=True)
    s = json.load(open(stats))
    os.remove(stats)
    tail = p.stdout.strip().splitlines()[-1]
    m1 = p.returncode == 0 and not s["mismatches"] and s["compared"] > 0
    ok &= m1
    lines.append(f"M1 psf-os's R5 tests: {tail}; _simulate calls {s['calls']}, compared {s['compared']}, raised "
                 f"(above psf-os's bounds, not compared) {s['raised']}; mismatches {len(s['mismatches'])} "
                 f"{s['mismatches'][:3]}; seconds state vector {s['seconds_sv']:.2f}, MPS {s['seconds_mps']:.2f} "
                 f"({time.time() - t:.1f} s in all): {'PASS' if m1 else 'FAIL'}")

    # M2: footprint's deciding functions (and the distribution check) run on the MPS simulation
    patch = ("import mps_sim as M, psf_os.footprint as F; F._decide_always = M.decide_always; "
             "F._decide_likely = M.decide_likely; F.exact_distribution = M.distribution; "
             "import runpy; runpy.run_path('notes/spec_draft_2026-12-14/vectors.py', run_name='__main__')")
    r5 = subprocess.run([sys.executable, "-c", patch], cwd=ROOT,
                        env=dict(env, PYTHONPATH=os.pathsep.join([HERE, a.psfos, ROOT])), capture_output=True, text=True)
    out = r5.stdout + r5.stderr
    r5_lines = [x for x in out.splitlines() if " R5 " in x]
    m2 = r5.returncode == 0 and len(r5_lines) == 3 and all(x.startswith("PASS") for x in r5_lines)
    lines.append(f"M2 the spec's vectors with footprint's deciding functions on the MPS simulation: exit {r5.returncode}; "
                 f"{out.strip().splitlines()[-1] if out.strip() else '-'}: {'PASS' if m2 else 'FAIL'}")
    for x in r5_lines:
        lines.append(f"    {x.strip()}")
    ok &= bool(m2)

    # M3
    rng = np.random.default_rng(1217)
    bad, skipped, tsv, tmps, sizes = [], [], 0.0, 0.0, []
    for i in range(200):
        n = int(rng.integers(2, 15))
        qc = random_circuit(rng, n)
        sizes.append(n)
        try:
            t = time.time()
            _ = F._simulate(F.fence_waits(qc, conditionals=True), ())
            tsv += time.time() - t
        except ValueError as e:
            skipped.append(f"circuit {i}: {e}")
            continue
        _, why = compare_sim(F._simulate, qc, ())
        t = time.time()
        a1, a2 = F._decide_always(qc)[2], M.decide_always(qc)[2]
        l1, l2 = F._decide_likely(qc)[2], M.decide_likely(qc)[2]
        tmps += time.time() - t
        if why:
            bad.append(f"circuit {i} ({n} qubits): {why}")
        if [w["qubits"] for w in a1] != [w["qubits"] for w in a2]:
            bad.append(f"circuit {i}: always plans differ")
        f1 = [[(q, round(p, 12)) for q, p in w["flip"]] for w in l1]
        f2 = [[q for q, _ in w["flip"]] for w in l2]
        if [[q for q, _ in w] for w in f1] != f2 or any(abs(p - pp) > 1e-9 for w1, w2 in zip(l1, l2)
                                                         for (_, p), (_, pp) in zip(w1["flip"], w2["flip"])):
            bad.append(f"circuit {i}: likely plans differ")
    m3 = not bad
    ok &= m3
    lines.append(f"M3 200 made-up circuits on 2 to 14 qubits (seed 1217; {sum(1 for n in sizes if n >= 12)} with 12 "
                 f"or more): compared {200 - len(skipped)}, above psf-os's bounds (not compared) {len(skipped)}; problems {len(bad)} {bad[:3]}: {'PASS' if m3 else 'FAIL'}")

    # M4
    for n in (14, 20, 24, 30):
        qc = wall_like(n)
        t = time.time()
        br, _ = M.simulate(qc, ())
        sec = time.time() - t
        tot = sum(p for p, _, _ in br)
        big = max(st.bond() for _, st, _ in br)
        dec = M.decide_always(qc)[2]
        lik = M.decide_likely(qc)[2]
        extra = ""
        if n == 14:
            t = time.time()
            _, why = compare_sim(F._simulate, qc, ())
            extra = f"; against _simulate: {'same' if not why else why} ({time.time() - t:.1f} s)"
            ok &= not why
        ok &= abs(tot - 1) < 1e-9
        lines.append(f"M4 chain of {n}: {len(br)} final branches, total probability {tot:.12f}, largest bond {big}, "
                     f"{sec:.2f} s; waits {len(dec)}, always-rule qubits {[w['qubits'] for w in dec]}, likely-rule "
                     f"{[[q for q, _ in w['flip']] for w in lik]}{extra}")
    try:
        F._simulate(wall_like(20), ())
        lines.append("    beside: psf-os's _simulate on the chain of 20 ran (unexpected)")
    except ValueError as e:
        lines.append(f"    beside: psf-os's _simulate on the chain of 20: {e}")
    lines.append(f"M1 to M4: {'PASS' if ok else 'FAIL'}")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
