"""psf-os 0.4.1 beside the prototype, on small hand-made circuits with delays inside control flow (no device).

Each case goes through the same path a job takes: rewrite delays in dt (psf_os.job.delays_to_dt, or delays_cf.to_dt),
export and load through QPY (as the record and the job file do), then the three checks psf_os.job.assemble makes
before it writes anything: the 100 us limit (delay_record), the time grid (delay_grid_problems), and the price of the
delays in seconds. dt and the grid come from the device record of the avoid-pays night (ibm_fez, dt 4e-9 s,
min_length 2 dt). Nothing is sent.

    python proto/delays-time/compare_delays.py [--out FILE]
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import delays_cf as P                                       # noqa: E402
import time_model as T                                      # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(HERE, "..", "..", "results", "avoid-pays-2026-12-14", "pays", "job", "manifest.json")
SHOTS = 4000


def device():
    d = json.load(open(REC))["device"]
    return d["dt"], d["timing"]


def roundtrip(cs):
    from qiskit import qpy
    b = io.BytesIO()
    qpy.dump(list(cs), b)
    b.seek(0)
    return list(qpy.load(b))


def written(c):
    """Every delay as it sits in the circuit: (depth in blocks, duration, unit)."""
    out = []

    def rec(cc, depth):
        for x in cc.data:
            op = x.operation
            if op.name == "delay":
                out.append(f"{'>' * depth}{op.duration} {op.unit}")
            for b in P._blocks(op):
                rec(b, depth + 1)
    rec(c, 0)
    return out


def current(cs, dt, timing):
    from psf_os import job as J
    try:
        a = J.delays_to_dt(cs, dt)
        b = roundtrip(a)
        rec = J.delay_record(b, dt) or []
        lim = [d for d in rec if d["us"] > J.DELAY_LIMIT_US]
        grid = J.delay_grid_problems(b, timing)
        sec = sum(d["dt"] for d in rec) * dt * SHOTS
        return dict(written=written(b[0]), delay_us=[d["us"] for d in rec], over_limit=len(lim), off_grid=len(grid),
                    delay_seconds=round(sec, 3), refused=None)
    except Exception as e:                                  # noqa: BLE001
        return dict(refused=f"{type(e).__name__}: {e}")


def proto(cs, dt, timing, branch="max"):
    try:
        reasons = [r for c in cs for r in P.refusals(c)]
        if reasons:
            return dict(refused="; ".join(reasons))
        a = P.to_dt(cs, dt)
        b = roundtrip(a)
        rec = P.delay_record(b, dt, branch) or []
        lim = P.limit_problems(b, dt, 100.0, branch)
        grid = P.grid_problems(b, timing)
        sec = sum(d["dt"] for d in rec) * dt * SHOTS
        return dict(written=written(b[0]), delay_us=[d["us"] for d in rec], over_limit=len(lim), off_grid=len(grid),
                    delay_seconds=round(sec, 3), refused=None)
    except Exception as e:                                  # noqa: BLE001
        return dict(refused=f"{type(e).__name__}: {e}")


def cases():
    from qiskit import QuantumCircuit
    from qiskit.circuit import Parameter  # noqa: F401
    out = []

    def base(name):
        qc = QuantumCircuit(2, 1, name=name)
        qc.h(0)
        qc.measure(0, 0)
        return qc

    qc = base("1 top level 30000 dt")
    qc.delay(30000, 1, unit="dt")
    out.append((qc, "the control: psf-os already refuses it (120 us)"))

    qc = base("2 if_else, 30000 dt inside")
    with qc.if_test((qc.clbits[0], 1)):
        qc.delay(30000, 1, unit="dt")
    out.append((qc, "same delay, inside a conditional block"))

    qc = base("3 if_else, 3 us inside")
    with qc.if_test((qc.clbits[0], 1)):
        qc.delay(3, 1, unit="us")
    out.append((qc, "a delay in us inside a block: QPY keeps 3, drops us"))

    qc = base("4 if_else, 1 us inside")
    with qc.if_test((qc.clbits[0], 1)):
        qc.delay(1, 1, unit="us")
    out.append((qc, "as 3; 1 dt is below min_length 2, so the grid check catches it by chance"))

    qc = base("5 if/else 60 us | 70 us")
    with qc.if_test((qc.clbits[0], 1)) as other:
        qc.delay(60, 1, unit="us")
    with other:
        qc.delay(70, 1, unit="us")
    out.append((qc, "two branches on one qubit: max gives 70 us, all gives 130 us"))

    qc = base("6 for loop 3 x 40 us")
    with qc.for_loop(range(3)):
        qc.delay(40, 1, unit="us")
    out.append((qc, "a for loop: 120 us in all"))

    qc = base("7 for loop, 1 dt inside")
    with qc.for_loop(range(2)):
        qc.delay(1, 1, unit="dt")
    out.append((qc, "off the grid inside a for loop: psf-os opens if_else only"))

    qc = base("8 while loop with a delay")
    with qc.while_loop((qc.clbits[0], 1)):
        qc.delay(10, 1, unit="us")
        qc.measure(1, 0)
    out.append((qc, "no known length: the prototype refuses it"))

    qc = base("9 top level only, 2 x 20 us")
    qc.delay(20, 1, unit="us")
    qc.delay(20, 1, unit="us")
    out.append((qc, "no control flow: both must give the same"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    import psf_os
    import qiskit
    dt, timing = device()
    lines = [f"psf-os {psf_os.__version__}, qiskit {qiskit.__version__}; dt {dt:g} s, grid {timing['constraints']}; "
             f"{SHOTS} shots for the price", ""]
    for qc, note in cases():
        cur = current([qc], dt, timing)
        pr = proto([qc], dt, timing, "max")
        pa = proto([qc], dt, timing, "all")
        lines.append(f"== {qc.name}  ({note})")
        for tag, r in (("psf-os 0.4.1", cur), ("proto max", pr), ("proto all", pa)):
            if r.get("refused"):
                lines.append(f"  {tag:13s} refused: {r['refused']}")
            else:
                sec = T.both(1, SHOTS, r["delay_seconds"] / SHOTS)
                lines.append(f"  {tag:13s} job file: {', '.join(r['written'])}; delay {r['delay_us'] or '-'} us; "
                             f"over 100 us: {r['over_limit']}; off grid: {r['off_grid']}; "
                             f"delays priced {r['delay_seconds']} s (model {sec['model']:.2f} s, "
                             f"formula {sec['formula']:.2f} s)")
        lines.append("")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")


if __name__ == "__main__":
    main()
