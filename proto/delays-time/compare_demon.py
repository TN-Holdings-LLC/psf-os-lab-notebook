"""Demon-shaped circuits (feed-forward on a mid-circuit record, a wait inside the conditional) through psf-os 0.4.1 and
the prototype (home's instruction of 2026-12-16c, item 1; the pass conditions D1 to D3 are in README section 3,
committed before this was run). No device.

The circuits follow gpu/demon_night.logical line by line (theta = pi/2, phi = pi, FF arm, B, A, C = 1, 2, 3) with
the waits of cases V1 to V4 added; V0 has none and is checked to be the very circuit demon_night.logical builds.
Each goes through gpu/hyp_common.to_device, then along the job's path as in compare_delays.py.

    python proto/delays-time/compare_demon.py [--out FILE]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "gpu"))
import compare_delays as CD                                 # noqa: E402
import delays_cf as P                                       # noqa: E402

CHAIN = (1, 2, 3)              # B, A, C: the owner's 2026-12-08 placement of the demon
THETA, PHI = 0.5, 1.0          # in units of pi
SHOTS = CD.SHOTS


def device():
    from psf_os import device as Dv
    return Dv.Device(**json.load(open(CD.REC))["device"])


def demon(dev, case):
    """demon_night.logical(dev, CHAIN, THETA, PHI, ff=1), with the case's waits."""
    from qiskit import ClassicalRegister, QuantumCircuit
    B, A, C = CHAIN
    qc = QuantumCircuit(dev.num_qubits)
    c = ClassicalRegister(3, "c")
    qc.add_register(c)
    qc.rx(THETA * math.pi, A)
    qc.cx(A, B)
    qc.measure(B, c[0])
    if case == "V2":
        with qc.if_test((c[0], 1)) as other:
            qc.x(A)
            qc.delay(60, C, unit="us")
        with other:
            qc.delay(70, C, unit="us")
    else:
        with qc.if_test((c[0], 1)):
            qc.x(A)
            if case == "V1":
                qc.delay(2, A, unit="us")
            elif case == "V3":
                qc.delay(30000, A, unit="dt")
            elif case == "V4":
                qc.delay(1, A, unit="us")
    if case == "V4":
        qc.delay(20, C, unit="us")
    qc.barrier(A, B, C)
    qc.cry(PHI * math.pi, A, C)
    qc.barrier(A, B, C)
    qc.measure(A, c[1])
    qc.measure(C, c[2])
    qc.name = f"demon_{case}"
    return qc


PLACED = {   # D3: (depth in blocks, outer qubit, duration, unit) of every wait, as put
    "V0": [],
    "V1": [(1, 2, 2, "us")],
    "V2": [(1, 3, 60, "us"), (1, 3, 70, "us")],
    "V3": [(1, 2, 30000, "dt")],
    "V4": [(1, 2, 1, "us"), (0, 3, 20, "us")],
}
EXPECT = {   # D2: job-file delays (dt, sorted), per rule (circuit delay dt, over 100 us, off grid)
    "V1": ([500], {"max": (500, 0, 0), "all": (500, 0, 0)}),
    "V2": ([15000, 17500], {"max": (17500, 0, 0), "all": (32500, 1, 0)}),
    "V3": ([30000], {"max": (30000, 1, 0), "all": (30000, 1, 0)}),
    "V4": ([250, 5000], {"max": (5000, 0, 0), "all": (5000, 0, 0)}),
}


def placed(qc):
    out = []

    def rec(c, depth, qmap):
        for x in c.data:
            op = x.operation
            qs = [qmap[c.find_bit(q).index] for q in x.qubits]
            if op.name == "delay":
                out.append((depth, qs[0], op.duration, op.unit))
            for b in P._blocks(op):
                rec(b, depth + 1, {j: qs[j] for j in range(len(qs))})
    rec(qc, 0, {i: i for i in range(qc.num_qubits)})
    return sorted(out, key=lambda t: (t[0], t[1], float(t[2])))


def job_file_dt(qc):
    """The delays in dt of a circuit after QPY (sorted)."""
    return sorted(int(d) for _, _, d, u in placed(qc) if u == "dt")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    import psf_os
    import qiskit
    import demon_night as DN
    import hyp_common as H
    dev = device()
    dt, timing = dev.dt, dev.timing
    lines = [f"psf-os {psf_os.__version__}, qiskit {qiskit.__version__}; device record {dev.name}, dt {dt:g} s, "
             f"grid {timing['constraints']}; {SHOTS} shots; B, A, C = {CHAIN}", ""]
    ok = True

    v0_logical = DN.logical(dev, CHAIN, THETA, PHI, 1)
    same0 = [(x.operation.name, [v0_logical.find_bit(q).index for q in x.qubits]) for x in v0_logical.data] == \
            [(x.operation.name, [demon(dev, "V0").find_bit(q).index for q in x.qubits]) for x in demon(dev, "V0").data]
    lines.append(f"V0 is demon_night.logical's circuit (operations and qubits, in order): {same0}")
    ok &= same0
    lines.append("")

    for case in ("V0", "V1", "V2", "V3", "V4"):
        qc = H.to_device(demon(dev, case))
        pl = placed(qc)
        d3 = sorted(PLACED[case], key=lambda t: (t[0], t[1], float(t[2]))) == \
            [(d, q, float(v) if u == "us" else int(v), u) for d, q, v, u in pl]
        cur = CD.current([qc], dt, timing)
        res = {r: CD.proto([qc], dt, timing, r) for r in ("max", "all")}
        lines.append(f"== {case}: waits after to_device {pl or '-'}; D3 {'PASS' if d3 else 'FAIL'}")
        ok &= d3
        for tag, r in (("psf-os 0.4.1", cur), ("proto max", res["max"]), ("proto all", res["all"])):
            if r.get("refused"):
                lines.append(f"  {tag:13s} refused: {r['refused']}")
                continue
            lines.append(f"  {tag:13s} job file: {', '.join(r['written']) or '-'}; delay {r['delay_us'] or '-'} us; "
                         f"over 100 us: {r['over_limit']}; off grid: {r['off_grid']}; priced {r['delay_seconds']} s")
        if case == "V0":
            d1 = all({k: v for k, v in res[rule].items()} == cur for rule in ("max", "all"))
            lines.append(f"  D1 {'PASS' if d1 else 'FAIL'}")
            ok &= d1
        else:
            jf, per = EXPECT[case]
            from qiskit import QuantumCircuit  # noqa: F401
            b = CD.roundtrip(P.to_dt([qc], dt))[0]
            got_jf = job_file_dt(b)
            d2 = got_jf == jf
            for rule in ("max", "all"):
                r = res[rule]
                got = (P.delay_dt(b, rule), r["over_limit"], r["off_grid"])
                d2 &= got == per[rule] and r["delay_seconds"] == round(per[rule][0] * dt * SHOTS, 3)
                lines.append(f"  {rule}: (delay dt, over 100 us, off grid) {got}, expected {per[rule]}")
            lines.append(f"  job file dt {got_jf}, expected {jf}; D2 {'PASS' if d2 else 'FAIL'}")
            ok &= d2
        lines.append("")
    lines.append(f"all conditions: {'PASS' if ok else 'FAIL'}")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
