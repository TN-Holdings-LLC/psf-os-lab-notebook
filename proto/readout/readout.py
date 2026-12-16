"""The night's readout check as one psf-os-shaped step (prototype; conditions R1 to R5 in README.md, committed before
this was run). Uses gpu/readout_pre.py, tools/avoid_edges_v2.readout_shares and tools/avoid_edges_e.make unchanged.

    python proto/readout/readout.py build DEV OUT [--shots 4000]          (gpu/readout_pre.py build)
    python proto/readout/readout.py score JOB_FOLDER [--below 0.90]       per-qubit shares, the low qubits
    python proto/readout/readout.py list LIST.json SCAN_DIR JOB_FOLDER OUT.json [--below 0.90]
    python proto/readout/readout.py exclude DEV_DIR JOB_FOLDER OUT_DEV_DIR [--below 0.90]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "gpu"))
PATH_FIELDS = ("source", "source_list", "source_scan", "readout")


def where(p):
    """A path as the notebook records it: relative to the notebook inside it, else OUT/<name> (never absolute)."""
    if not isinstance(p, str):
        return p
    ap = os.path.abspath(os.path.join(ROOT, p)) if not os.path.isabs(p) else os.path.abspath(p)
    return os.path.relpath(ap, ROOT) if ap.startswith(ROOT + os.sep) else "OUT/" + os.path.basename(ap.rstrip(os.sep))


def shares(job_folders):
    import avoid_edges_v2 as V
    ro = V.readout_shares(job_folders)
    for q, v in ro.items():
        if v["p0_given_0"] is None or v["p1_given_1"] is None:
            raise ValueError(f"qubit {q}: read in only one of readout0 / readout1 (a readout pair is needed)")
    if not ro:
        raise ValueError("no readout0 / readout1 records in " + ", ".join(job_folders))
    return ro


def low_qubits(ro, below=0.90):
    return sorted(q for q, v in ro.items() if min(v["p0_given_0"], v["p1_given_1"]) < below)


def make_list(list_path, scan_dir, job_folders, below=0.90):
    """tools/avoid_edges_e.make, with every path field written as `where` writes it."""
    import avoid_edges_e as AE
    shares(job_folders)                                       # stops on a broken readout pair
    out = AE.make(list_path, scan_dir, job_folders, below)
    for k in PATH_FIELDS:
        if k in out:
            out[k] = [where(x) for x in out[k]] if isinstance(out[k], list) else where(out[k])
    return out


def exclude(dev, low):
    """The device record with the low qubits added to its failed qubits (a copy; the record is not changed)."""
    import copy
    d = copy.deepcopy(dev)
    d.failed_qubits = sorted(set(d.failed_qubits) | set(low))
    return d


def cmd_score(a):
    ro = shares([a.job])
    low = low_qubits(ro, a.below)
    print(json.dumps(dict(below=a.below, judged=len(ro), low_qubits=low), indent=1))
    return 0


def cmd_list(a):
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    out = make_list(a.list, a.scan, [a.job], a.below)
    json.dump(out, open(a.out, "w"), indent=1)
    print(f"readout list: {len(out['edges'])} edges; low qubits {out['low_qubits_e']}")
    return 0


def cmd_exclude(a):
    import split1014 as S
    dev = S.load_dev(a.dev)
    low = low_qubits(shares([a.job]), a.below)
    d = exclude(dev, low)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    d.save(a.out)
    print(f"readout exclude: {low} marked failed in a copy of the device record")
    return 0


def cmd_build(a):
    sys.argv = ["readout_pre.py", "build", a.dev, a.out, "--shots", str(a.shots)]
    import readout_pre as R
    return R.main()


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--shots", type=int, default=4000)
    s = sub.add_parser("score")
    s.add_argument("job")
    s.add_argument("--below", type=float, default=0.90)
    li = sub.add_parser("list")
    li.add_argument("list")
    li.add_argument("scan")
    li.add_argument("job")
    li.add_argument("out")
    li.add_argument("--below", type=float, default=0.90)
    e = sub.add_parser("exclude")
    e.add_argument("dev")
    e.add_argument("job")
    e.add_argument("out")
    e.add_argument("--below", type=float, default=0.90)
    a = ap.parse_args(argv)
    return {"build": cmd_build, "score": cmd_score, "list": cmd_list, "exclude": cmd_exclude}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
