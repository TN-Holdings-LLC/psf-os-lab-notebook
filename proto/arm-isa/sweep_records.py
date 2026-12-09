"""Every recorded job's circuits through the edge-layer form (prototype B's sweep; read only of results/).

For each results/<night>/[<tool>/]job/circuits.qpy[.gz]: does every circuit fit the form (CZ and one-qubit
operations only), is the rebuilt circuit the same on every wire, and, where the night's own device record is in
results/<night>/fetch_in/<device>/dev, does the check pass (CZ on working couplers, no failed qubit). Prints one
line per job and a total; with --out, a JSON of the same.

  python proto/arm-isa/sweep_records.py [--out SWEEP.json] [NIGHT_GLOB]
"""
import glob
import gzip
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "gpu"))
import layers as Ly  # noqa: E402


def load(path):
    from qiskit import qpy
    raw = gzip.open(path).read() if path.endswith(".gz") else open(path, "rb").read()
    return list(qpy.load(io.BytesIO(raw)))


def device_record(job_dir):
    man = os.path.join(job_dir, "manifest.json")
    name = None
    if os.path.isfile(man):
        d = json.load(open(man)).get("device")
        name = d.get("name") if isinstance(d, dict) else d
    night = os.path.relpath(job_dir, os.path.join(ROOT, "results")).split(os.sep)[0]
    for cand in ([name] if name else []) + ["ibm_fez", "ibm_kingston", "ibm_marrakesh"]:
        p = os.path.join(ROOT, "results", night, "fetch_in", cand, "dev")
        if os.path.isfile(os.path.join(p, "device.json")):
            return p
    return None


def main(argv):
    import split1014 as S
    out = None
    if "--out" in argv:
        i = argv.index("--out")
        out = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    pat = argv[0] if argv else "*"
    jobs = sorted(set(glob.glob(os.path.join(ROOT, "results", pat, "job", "circuits.qpy*")) +
                      glob.glob(os.path.join(ROOT, "results", pat, "*", "job", "circuits.qpy*"))))
    rows, tot = [], {"jobs": 0, "circuits": 0, "fit": 0, "same": 0, "dev_checked": 0, "dev_pass": 0}
    misfit_names = {}
    for j in jobs:
        rel = os.path.relpath(os.path.dirname(os.path.dirname(j)), os.path.join(ROOT, "results"))
        try:
            circs = load(j)
        except Exception as e:  # a record that does not load in this qiskit is reported, not hidden
            rows.append({"job": rel, "error": f"{type(e).__name__}: {e}"[:160]})
            print(f"{rel}: does not load here ({type(e).__name__})")
            continue
        dpath = device_record(os.path.dirname(j))
        dev = S.load_dev(dpath) if dpath else None
        fit = same = dpass = 0
        names = {}
        for qc in circs:
            try:
                lay = Ly.from_circuit(qc)
                if not lay.not_fitting:
                    fit += 1
                    same += Ly.same_wires(qc, Ly.to_circuit(lay))
                for nm, _ in lay.not_fitting:
                    names[nm] = names.get(nm, 0) + 1
                if dev is not None and not Ly.check(lay, dev):
                    dpass += 1
            except Exception as e:  # reported, not hidden
                k = f"error {type(e).__name__}"
                names[k] = names.get(k, 0) + 1
        r = {"job": rel, "circuits": len(circs), "fit": fit, "same": same,
             "dev": os.path.relpath(dpath, ROOT) if dpath else None, "dev_pass": dpass if dev else None,
             "not_fitting": names}
        rows.append(r)
        tot["jobs"] += 1
        tot["circuits"] += len(circs)
        tot["fit"] += fit
        tot["same"] += same
        if dev is not None:
            tot["dev_checked"] += len(circs)
            tot["dev_pass"] += dpass
        for k, v in names.items():
            misfit_names[k] = misfit_names.get(k, 0) + v
        devtxt = f"; device check {dpass} of {len(circs)}" if dev else "; no device record beside"
        print(f"{rel}: fit {fit} of {len(circs)}, same wires {same}{devtxt}" + (f"; not fitting {names}" if names else ""))
    print(f"sweep: {tot['jobs']} jobs, {tot['circuits']} circuits; fit {tot['fit']}; same wires {tot['same']}; "
          f"device check {tot['dev_pass']} of {tot['dev_checked']}" + (f"; not fitting {misfit_names}" if misfit_names else ""))
    if out:
        json.dump({"total": tot, "not_fitting": misfit_names, "jobs": rows}, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
