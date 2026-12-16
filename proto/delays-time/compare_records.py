"""Every recorded job of results/ through psf-os 0.4.1 and the prototype (reading only; no record changes).

For each job folder that holds manifest.json, circuits.qpy and raw_counts.json with the device's charged seconds
(metrics.usage.qpu_charge_time_seconds, a whole number of seconds as the device reports it):
  - delays: psf_os.job.delay_record (top level) beside delays_cf.delay_record (every block opened, branch max and all);
    a difference would mean a past job held delays inside control flow that psf-os did not see;
  - control flow: how many circuits hold any control-flow block;
  - seconds: the charged seconds beside both rows of time_model (each with the job's delays as psf-os priced them).
No calibration number is read. The device record is used for dt only.

    python proto/delays-time/compare_records.py [--out FILE] [--json FILE]
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import statistics as st
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import delays_cf as P                                       # noqa: E402
import time_model as T                                      # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def jobs():
    for f in sorted(glob.glob(os.path.join(ROOT, "results", "**", "raw_counts.json"), recursive=True)):
        d = os.path.dirname(f)
        if not (os.path.exists(os.path.join(d, "manifest.json")) and os.path.exists(os.path.join(d, "circuits.qpy"))):
            continue
        try:
            u = (json.load(open(f)).get("metrics") or {}).get("usage") or {}
        except Exception:                                   # noqa: BLE001
            continue
        if "qpu_charge_time_seconds" in u:
            yield d, u["qpu_charge_time_seconds"]


def has_cf(c):
    return any(P._blocks(x.operation) for x in c.data)


def one(d, charged):
    from qiskit import qpy
    from psf_os import job as J
    man = json.load(open(os.path.join(d, "manifest.json")))
    dt = (man.get("device") or {}).get("dt")
    with open(os.path.join(d, "circuits.qpy"), "rb") as fh:
        cs = list(qpy.load(fh))
    shots = man.get("shots")
    cur = J.delay_record(cs, dt) or []
    pmax = P.delay_record(cs, dt, "max") or []
    pall = P.delay_record(cs, dt, "all") or []
    s = lambda rec: sum(x["dt"] for x in rec)              # noqa: E731
    delay_s = s(cur) * dt if dt else 0.0
    return dict(job=os.path.relpath(d, ROOT), circuits=len(cs), shots=shots, charged=charged,
                cf_circuits=sum(1 for c in cs if has_cf(c)), dt=dt,
                delay_dt_psfos=s(cur), delay_dt_proto_max=s(pmax), delay_dt_proto_all=s(pall),
                model=round(T.seconds(len(cs), shots, delay_s, "model"), 2),
                formula=round(T.seconds(len(cs), shots, delay_s, "formula"), 2),
                recorded_model=man.get("qpu_seconds_model"))


def summary(rows, label):
    out = [f"{label}: {len(rows)} jobs"]
    for r in ("model", "formula"):
        e = [x[r] - x["charged"] for x in rows]
        rel = [(x[r] - x["charged"]) / x["charged"] for x in rows]
        out.append(f"  {r:8s} minus charged: median {st.median(e):+.2f} s, mean |.| {st.mean(map(abs, e)):.2f} s, "
                   f"range {min(e):+.1f} .. {max(e):+.1f} s; relative median {st.median(rel):+.1%}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    import psf_os
    import qiskit
    rows = [one(d, ch) for d, ch in jobs()]
    lines = [f"psf-os {psf_os.__version__}, qiskit {qiskit.__version__}; {len(rows)} recorded jobs with charged seconds",
             ""]
    diff = [x for x in rows if not (x["delay_dt_psfos"] == x["delay_dt_proto_max"] == x["delay_dt_proto_all"])]
    rm = [x for x in rows if x["recorded_model"] is not None and abs(x["recorded_model"] - x["model"]) > 0.051]
    lines.append(f"delays: jobs where the prototype sees a different delay than psf-os: {len(diff)}")
    for x in diff:
        lines.append(f"  {x['job']}: psf-os {x['delay_dt_psfos']} dt, proto max {x['delay_dt_proto_max']} dt, "
                     f"all {x['delay_dt_proto_all']} dt")
    lines.append(f"jobs holding control flow: {sum(1 for x in rows if x['cf_circuits'])} "
                 f"({sum(x['cf_circuits'] for x in rows)} circuits)")
    lines.append(f"recorded qpu_seconds_model that time_model 'model' does not give again (beyond rounding): {len(rm)}")
    for x in rm:
        lines.append(f"  {x['job']}: recorded {x['recorded_model']}, here {x['model']}")
    lines.append("")
    lines += summary(rows, "all")
    lines += summary([x for x in rows if not x["cf_circuits"] and not x["delay_dt_psfos"]], "no control flow, no delay")
    lines += summary([x for x in rows if x["cf_circuits"]], "with control flow")
    lines += summary([x for x in rows if x["delay_dt_psfos"]], "with delays")
    lines.append("")
    lines.append("the ten largest gaps (by the 'model' row):")
    for x in sorted(rows, key=lambda x: -abs(x["model"] - x["charged"]))[:10]:
        lines.append(f"  {x['job']}: {x['circuits']} x {x['shots']}, charged {x['charged']} s, model {x['model']}, "
                     f"formula {x['formula']}, control flow in {x['cf_circuits']}, delay {x['delay_dt_psfos']} dt")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    if a.json:
        json.dump(rows, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
