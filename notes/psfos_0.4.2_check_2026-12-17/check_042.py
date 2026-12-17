"""psf-os 0.4.2 (branch) against the notebook: C3 (the prototypes' lists) and C4 (the next nights' try-builds).
The pass conditions are in this folder's README, committed before this was run.

    python notes/psfos_0.4.2_check_2026-12-17/check_042.py c3 --new PSF_OS_042 [--out FILE]
    python notes/psfos_0.4.2_check_2026-12-17/check_042.py c4 --old PSF_OS_041 --new PSF_OS_042 --work DIR [--out FILE]

c3 imports psf-os from --new (first on sys.path). c4 runs each build in a subprocess with --old, then --new, first on
PYTHONPATH, into DIR/old/... and DIR/new/..., and compares the gate hashes of circuits.qpy. Reading only: no record,
declaration or declared tool is changed. No calibration number is read (the device record is used as the builders use
it).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
PROTO = os.path.join(ROOT, "proto", "delays-time")
LIMITS = (60, 120, 160)

DEV = "results/avoid-pays-2026-12-14/fetch_in/ibm_fez/dev"
BUILDS = [  # (name, argv after `python`, out folder name) as in the run scripts of the drafts
    ("readout job (form B)", ["gpu/readout_pre.py", "build", DEV, "{OUT}/pre"], "pre"),
    ("wall", ["gpu/wall_night.py", "build", DEV, "{OUT}/wall", "--avoid",
              "results/edge-scan-2026-12-07/avoid_edges.json", "--start-at", "84"], "wall"),
    ("twirl", ["gpu/twirl_arrow.py", "build", DEV, "{OUT}/twirl", "--chains-from",
               "results/arrow-night-2026-12-09/arrow/job/manifest.json", "--beside-list",
               "results/edge-repeat-F-2026-12-12/edges/avoid_edges.json", "--beside-list",
               "results/avoid-pays-2026-12-14/avoid_edges_e.json", "--steps", "2", "--k", "16", "--shots", "500",
               "--seed", "20261217"], "twirl"),
    ("G and Q", ["gpu/qubit_first.py", "build", DEV, "{OUT}/qf", "--list",
                 "results/avoid-pays-2026-12-14/avoid_edges_e.json", "--q-list",
                 "proto/avoid-qubit-first/q_list_2026-12-16.json"], "qf"),
]


def c3(a):
    sys.path.insert(0, a.new)
    sys.path.insert(0, PROTO)
    import compare_records as CR
    import delays_cf as P
    import time_model as T
    import psf_os
    from psf_os import cost as C
    from psf_os import job as J
    from qiskit import qpy
    margins_file = os.path.join(PROTO, "margins.json")
    mfile = json.load(open(margins_file))["margins"]
    lines = [f"psf-os {psf_os.__version__} from {os.path.basename(os.path.normpath(a.new))}", ""]
    rows = []
    for d, charged in CR.jobs():
        man = json.load(open(os.path.join(d, "manifest.json")))
        dt = (man.get("device") or {}).get("dt")
        with open(os.path.join(d, "circuits.qpy"), "rb") as fh:
            cs = list(qpy.load(fh))
        new = J.delay_record(cs, dt) or []
        pmax = P.delay_record(cs, dt, "max") or []
        s = sum(x["dt"] for x in new)
        delay_s = s * dt if dt else 0.0
        name = (man.get("device") or {}).get("name")
        n, shots = len(cs), man.get("shots")
        rows.append(dict(job=os.path.relpath(d, ROOT), name=name, n=n, shots=shots, dt=dt, charged=charged,
                         same_delay=(new == pmax), delay_new=s, delay_proto=sum(x["dt"] for x in pmax),
                         f_new=C.seconds_formula(n, shots, delay_s), f_proto=T.seconds(n, shots, delay_s, "formula"),
                         tested_file=J.limit_seconds(n, shots, delay_s, name, margins_file)["tested"],
                         tested_builtin=J.limit_seconds(n, shots, delay_s, name)["tested"],
                         unpriced=(not dt and s)))
    bad = 0
    d3a = [r for r in rows if not r["same_delay"]]
    lines.append(f"C3a delay_record (0.4.2) = prototype 'max' on {len(rows) - len(d3a)} of {len(rows)} jobs: "
                 f"{'PASS' if not d3a else 'FAIL'}")
    for r in d3a:
        lines.append(f"    {r['job']}: 0.4.2 {r['delay_new']} dt, prototype {r['delay_proto']} dt")
    bad += bool(d3a)
    d3b = [r for r in rows if abs(r["f_new"] - r["f_proto"]) > 1e-9]
    lines.append(f"C3b seconds_formula = time_model 'formula' within 1e-9 s on {len(rows) - len(d3b)} of {len(rows)} "
                 f"jobs: {'PASS' if not d3b else 'FAIL'}")
    for r in d3b:
        lines.append(f"    {r['job']}: 0.4.2 {r['f_new']!r}, prototype {r['f_proto']!r}")
    bad += bool(d3b)

    def proto_refused(r, L):  # margin_device.py: formula_exact + margin_for(m, device) > L, device "unnamed" if none
        dev = r["name"] or "unnamed"
        return r["f_proto"] + mfile.get(dev, mfile["no record"]) > L

    for L in LIMITS:
        p = {r["job"] for r in rows if proto_refused(r, L)}
        q = {r["job"] for r in rows if r["tested_file"] > L}
        ok = p == q
        bad += not ok
        lines.append(f"C3c limit {L} s, margins.json: prototype refuses {len(p)}, 0.4.2 refuses {len(q)}: "
                     f"{'PASS' if ok else 'FAIL'}")
        for j in sorted(p ^ q):
            r = next(x for x in rows if x["job"] == j)
            lines.append(f"    {j} (device name {r['name']!r}): prototype {'refuses' if j in p else 'lets through'}, "
                         f"0.4.2 tested {r['tested_file']} s {'refuses' if j in q else 'lets through'}")
    lines.append("")
    for L in LIMITS:
        q = {r["job"] for r in rows if r["tested_file"] > L}
        b = {r["job"] for r in rows if r["tested_builtin"] > L}
        lines.append(f"C3d (beside) limit {L} s, built-in margins against margins.json: {len(b ^ q)} differ")
        for j in sorted(b ^ q):
            r = next(x for x in rows if x["job"] == j)
            lines.append(f"    {j} (device name {r['name']!r}): file {r['tested_file']} s, built-in "
                         f"{r['tested_builtin']} s")
    lines.append("")
    lines.append(f"C3 {'ALL PASS' if not bad else 'NOT ALL PASS'}")
    return lines, bad


def c4(a):
    sys.path.insert(0, a.new)  # psf_verify's circuits_hash: the same function whichever psf-os is first
    from psf_verify.assent import circuits_hash
    from qiskit import qpy
    lines, bad = [], 0
    for name, argv, sub in BUILDS:
        got = {}
        for tag, path in (("0.4.1", a.old), ("0.4.2", a.new)):
            out = os.path.join(a.work, tag)
            os.makedirs(out, exist_ok=True)
            env = dict(os.environ, PYTHONPATH=os.pathsep.join([path, ROOT]))
            r = subprocess.run([sys.executable] + [x.replace("{OUT}", out) for x in argv], cwd=ROOT, env=env,
                               capture_output=True, text=True)
            last = [x for x in r.stdout.splitlines() if " build" in x and ":" in x]
            res = dict(rc=r.returncode, line=(last[-1] if last else ""), err=r.stderr.strip()[-400:])
            q = os.path.join(out, sub, "job", "circuits.qpy")  # harness fix: the builders write OUT/<name>/job/
            if r.returncode == 0 and os.path.exists(q):
                with open(q, "rb") as fh:
                    cs = list(qpy.load(fh))
                res.update(n=len(cs), hash=circuits_hash(cs),
                           manifest=json.load(open(os.path.join(out, sub, "job", "manifest.json"))))
            got[tag] = res
        o, n = got["0.4.1"], got["0.4.2"]
        ok = o["rc"] == 0 and n["rc"] == 0 and "hash" in o and "hash" in n and o["hash"] == n["hash"] \
            and o["n"] == n["n"]
        bad += not ok
        lines.append(f"{name}: {'PASS' if ok else 'FAIL'}")
        for tag in ("0.4.1", "0.4.2"):
            g = got[tag]
            lines.append(f"  {tag}: exit {g['rc']}, {g.get('n', '-')} circuits, gate hash {g.get('hash', '-')}")
            lines.append(f"    {g['line']}")
            if g["rc"]:
                lines.append(f"    stderr: {g['err']}")
        if "manifest" in o and "manifest" in n:
            for k in sorted(set(o["manifest"]) | set(n["manifest"])):
                if o["manifest"].get(k) != n["manifest"].get(k):
                    show = lambda v: json.dumps(v, sort_keys=True)[:160]  # noqa: E731
                    lines.append(f"    manifest key {k!r} differs: 0.4.1 {show(o['manifest'].get(k))} | "
                                 f"0.4.2 {show(n['manifest'].get(k))}")
    lines.append("")
    lines.append(f"C4 {'ALL PASS' if not bad else 'NOT ALL PASS'}")
    return lines, bad


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=("c3", "c4"))
    ap.add_argument("--old")
    ap.add_argument("--new", required=True)
    ap.add_argument("--work")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    lines, bad = (c3 if a.which == "c3" else c4)(a)
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
