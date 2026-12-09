"""The cost of a built job, in one line, before it is sent (prototype A; home's instruction 2026-12-09 c).

Workplace Claude, 2026-12-09; author The Architect. A prototype, not adopted: nothing here changes a declared tool, and
the gate of 2026-10-15 (circuits that the formulas cannot place are refused with a reason) is unchanged.

From the built circuits of any tool (a job folder's circuits.qpy, a runs/ folder of .qpy, or one .qpy) and the device
record (couplers, failed lists, instruction lengths; no error number), it prints:
  - circuits and shots; CZ per circuit (min..max) and in all; the distinct edges that take a CZ;
  - the length per circuit (dt, min..max), from psf_os.compiled.schedule on the record's instruction lengths;
  - the model retention L = r^(2 N_cz) of the circuit with the most CZ, for r from the project's own split night
    (gpu/newq_common.retention_from_split_night, about 1 - 6.8e-3 to 1 - 1.9e-3, used unrounded), the declarations'
    model (newq_common.model_p);
  - beside it, for readings of one qubit (the edge scan reads each edge's own <Z>): the most CZ that touch one qubit
    in one circuit, and r^(that number), the split night's own meaning of r (per CZ, one end's <Z>). The whole-circuit
    L above is for readings of the whole register; for a circuit of many CZ in parallel it is far below what one
    qubit sees;
  - the seconds by the formula 2.6 + 2.69e-4 x circuits x shots.
With --min-retention X it also says SEND or DO NOT SEND: DO NOT SEND when the low end of L (r = the low r) for the
circuit with the most CZ is below X (exit code 3). The threshold is the reader's; this prototype sets none.

  python proto/arm-isa/cost.py JOB_OR_RUNS_OR_QPY DEV_FOLDER [--shots N] [--min-retention X] [--json OUT.json]
"""
import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "gpu"))
import newq_common as N  # noqa: E402  (read only: retention_from_split_night, length_dt)
import split1014 as S  # noqa: E402  (read only: load_dev)

SECONDS = (2.6, 2.69e-4)


def r_text(r_lo, r_hi):
    """r written as 1 - x (x in e-notation), so that no long decimal is written in the records."""
    return f"1 - {1 - r_lo:.1e} .. 1 - {1 - r_hi:.1e}"


def seconds_formula(n_circuits, shots):
    return SECONDS[0] + SECONDS[1] * n_circuits * shots


def retention(n_cz, r):
    """The declarations' model factor L = r^(2 N_cz) (newq_common.model_p)."""
    return r ** (2 * n_cz)


def load_circuits(path):
    """(circuits, shots or None) from a job folder, a runs/ folder, a night's tool folder or one .qpy file."""
    from qiskit import qpy
    shots = None
    if os.path.isdir(path):
        for job in (os.path.join(path, "circuits.qpy"), os.path.join(path, "job", "circuits.qpy")):
            if os.path.isfile(job):
                man = os.path.join(os.path.dirname(job), "manifest.json")
                if os.path.isfile(man):
                    shots = json.load(open(man)).get("shots")
                with open(job, "rb") as f:
                    return list(qpy.load(f)), shots
        runs = os.path.join(path, "runs") if os.path.isdir(os.path.join(path, "runs")) else path
        files = sorted(glob.glob(os.path.join(runs, "*.qpy")))
        if not files:
            raise SystemExit(f"STOP: no circuits.qpy and no .qpy under {path}")
        out = []
        for fn in files:
            with open(fn, "rb") as f:
                out += list(qpy.load(f))
        return out, shots
    with open(path, "rb") as f:
        return list(qpy.load(f)), shots


def count_cz(qc):
    return sum(1 for x in qc.data if x.operation.name == "cz")


def cz_per_qubit_max(qc):
    """The most CZ that touch one qubit in qc."""
    seen = {}
    for x in qc.data:
        if x.operation.name == "cz":
            for q in x.qubits:
                i = qc.find_bit(q).index
                seen[i] = seen.get(i, 0) + 1
    return max(seen.values()) if seen else 0


def cost(circuits, dev, shots, r_range=None):
    r_lo, r_hi = r_range or N.retention_from_split_night()
    czs = [count_cz(qc) for qc in circuits]
    edges = set()
    for qc in circuits:
        edges |= N.cz_pairs(qc)
    work = {tuple(sorted(e)) for e in dev.working_couplers()}
    lengths = [N.length_dt(qc, dev) for qc in circuits]
    known = [x for x in lengths if x is not None]
    worst = max(czs) if czs else 0
    local = max((cz_per_qubit_max(qc) for qc in circuits), default=0)
    return {
        "circuits": len(circuits), "shots": shots,
        "cz_min": min(czs) if czs else 0, "cz_max": worst, "cz_total": sum(czs),
        "edges": len(edges), "edges_not_working": sorted(edges - work),
        "length_dt_min": min(known) if known else None, "length_dt_max": max(known) if known else None,
        "length_unknown": len(lengths) - len(known),
        "r_low": r_lo, "r_high": r_hi,
        "retention_low": retention(worst, r_lo), "retention_high": retention(worst, r_hi),
        "cz_per_qubit_max": local, "one_qubit_low": r_lo ** local, "one_qubit_high": r_hi ** local,
        "seconds": None if shots is None else seconds_formula(len(circuits), shots),
    }


def line(c):
    ln = (f"{c['length_dt_min']}..{c['length_dt_max']} dt" if c["length_dt_max"] is not None else "length unknown")
    sec = "seconds unknown (no shots)" if c["seconds"] is None else \
        f"{c['circuits']} x {c['shots']} shots: {c['seconds']:.1f} s by the formula"
    bad = f"; {len(c['edges_not_working'])} CZ edges NOT on working couplers" if c["edges_not_working"] else ""
    return (f"cost: {c['circuits']} circuits; CZ {c['cz_min']}..{c['cz_max']} per circuit ({c['cz_total']} in all) on "
            f"{c['edges']} edges{bad}; length {ln}; model retention of the circuit with the most CZ "
            f"{c['retention_low']:.2f}..{c['retention_high']:.2f} (L = r^(2 N_cz), r {r_text(c['r_low'], c['r_high'])}); "
            f"one qubit: at most {c['cz_per_qubit_max']} CZ, r^that {c['one_qubit_low']:.2f}..{c['one_qubit_high']:.2f}; {sec}")


def verdict(c, min_retention):
    return "SEND" if c["retention_low"] >= min_retention else "DO NOT SEND"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("circuits")
    ap.add_argument("dev")
    ap.add_argument("--shots", type=int)
    ap.add_argument("--min-retention", type=float)
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    circs, shots = load_circuits(a.circuits)
    shots = a.shots or shots
    c = cost(circs, S.load_dev(a.dev), shots)
    print(line(c))
    rc = 0
    if a.min_retention is not None:
        v = verdict(c, a.min_retention)
        c["min_retention"], c["verdict"] = a.min_retention, v
        print(f"cost: {v} (low end {c['retention_low']:.2f} against the threshold {a.min_retention})")
        rc = 3 if v == "DO NOT SEND" else 0
    if a.json:
        json.dump(c, open(a.json, "w"), indent=1)
    return rc


if __name__ == "__main__":
    sys.exit(main())
