"""Where home and the workplace part: the sentinel's one-qubit angles and the bytes of answers.json (home's instruction
of 2026-12-18, item 3; the owner's decision of 2026-12-17: find the cause when there is time). Reads only.
Author The Architect (workplace, 2026-12-18).

  python notes/home_desk_diff_2026-12-18/diag.py dump OUT.json [--rebuild practice-fez-2026-11-04]
      (from the notebook root, psf-os 0.4.1 and psf-verify 0.1.0 on PYTHONPATH, as for the nights)
      writes: the environment (Python, numpy and its BLAS, qiskit, the CPU's vector flags); the wall's exact answers
      on the 2026-12-17 fez record (chain 84..95, t = 1, 2, 3) with every float written exactly (float.hex); the
      sentinel record of one rebuilt run2d result: every gate with its parameters exactly, and per qubit the 2 x 2
      matrix of each stretch of one-qubit gates between two-qubit gates
  python notes/home_desk_diff_2026-12-18/diag.py compare A.json B.json
      the environment side by side; the answers: how many floats differ and by how much at most; the sentinel: how
      many one-qubit stretches differ in their angles, and of those how many are the same 2 x 2 operation up to a phase
      (to 1e-9) -- "the same operation written with other angles" -- and how many are another operation
"""
import argparse
import importlib.util
import json
import os
import platform
import sys
import tempfile

import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def env():
    import qiskit
    out = dict(python=platform.python_version(), implementation=platform.python_implementation(),
               machine=platform.machine(), system=platform.system(), numpy=np.__version__, qiskit=qiskit.__version__)
    try:
        import qiskit_aer
        out["qiskit_aer"] = qiskit_aer.__version__
    except Exception:  # noqa: BLE001
        out["qiskit_aer"] = None
    try:
        cfg = np.show_config(mode="dicts")
        out["numpy_blas"] = (cfg.get("Build Dependencies", {}).get("blas", {}) or {}).get("name")
        simd = cfg.get("SIMD Extensions", {})
        out["numpy_simd_found"] = simd.get("found")
    except Exception:  # noqa: BLE001
        out["numpy_blas"] = None
    flags = set()
    try:
        for ln in open("/proc/cpuinfo"):
            if ln.startswith("flags"):
                flags = set(ln.split(":", 1)[1].split())
                break
    except OSError:
        pass
    out["cpu_flags"] = sorted(f for f in flags if f in ("sse4_2", "avx", "avx2", "fma", "avx512f", "avx512dq",
                                                       "avx512vl", "avx512_vnni", "avx512bw"))
    return out


def wall_answers():
    sys.path.insert(0, os.path.join(ROOT, "gpu"))
    import wall_night as W
    out = {}
    chain = list(range(84, 96))
    for t in (1, 2, 3):
        for name, delta in (("xx", 0.0), ("xxz", 1.0)):
            e = W.exact(chain, t, 0.25 * np.pi, delta)
            out[f"wall_{name}_t{t}"] = dict(z=[float(x).hex() for x in e["z"]], M=float(e["M"]).hex())
    return out


def sentinel(name):
    spec = importlib.util.spec_from_file_location("reproduce", os.path.join(ROOT, "reproduce.py"))
    R = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R)
    from qiskit import qpy
    from psf_os import device as Dv, user2d as U
    run, dev_dir, circ = (os.path.join(R.ROOT, p) for p in R.REBUILD[name])
    rep = json.load(open(os.path.join(run, "report.json")))
    man = json.load(open(os.path.join(run, "job", "manifest.json")))
    items = [(t, U.load(os.path.join(circ, f"{t}.qpy"))) for t in rep["tags"]]
    f = "ksent_n40_D24-fold_rule"
    with tempfile.TemporaryDirectory() as t:
        U.build_batch(Dv.Device.load(dev_dir), items, t, shots=man["shots"], max_seconds=10 ** 6)
        cs = qpy.load(open(os.path.join(t, "runs", f + ".qpy"), "rb"))
    out = []
    for c in cs:
        gates, stretches, cur = [], [], {}
        for ins in c.data:
            qs = [c.find_bit(q).index for q in ins.qubits]
            ps = [float(x).hex() for x in ins.operation.params if isinstance(x, (int, float, np.floating))]
            gates.append([ins.operation.name, qs, ps])
            if len(qs) == 1 and ins.operation.name not in ("measure", "barrier", "delay", "reset"):
                m = np.asarray(ins.operation.to_matrix())
                cur[qs[0]] = m @ cur.get(qs[0], np.eye(2))
            elif len(qs) >= 1:
                for q in qs:
                    if q in cur:
                        stretches.append([q, len(gates), [[complex(x).real, complex(x).imag] for x in cur.pop(q).ravel()]])
        for q, m in cur.items():
            stretches.append([q, len(gates), [[complex(x).real, complex(x).imag] for x in m.ravel()]])
        out.append(dict(name=c.name, gates=gates, stretches=stretches))
    return out


def same_up_to_phase(a, b, tol=1e-9):
    a = np.array([complex(*x) for x in a]).reshape(2, 2)
    b = np.array([complex(*x) for x in b]).reshape(2, 2)
    ov = np.trace(a.conj().T @ b) / 2
    return abs(abs(ov) - 1) < tol


def compare(pa, pb):
    A, B = json.load(open(pa)), json.load(open(pb))
    print("environment:")
    for k in sorted(set(A["env"]) | set(B["env"])):
        va, vb = A["env"].get(k), B["env"].get(k)
        print(f"  {k}: {va} | {vb}" + ("" if va == vb else "   <- differs"))
    n = nd = 0
    mx = 0.0
    for key in A["answers"]:
        xa = A["answers"][key]["z"] + [A["answers"][key]["M"]]
        xb = B["answers"][key]["z"] + [B["answers"][key]["M"]]
        for u, v in zip(xa, xb):
            n += 1
            if u != v:
                nd += 1
                mx = max(mx, abs(float.fromhex(u) - float.fromhex(v)))
    print(f"wall answers: {nd} of {n} floats differ in their bits; largest difference {mx:.3e}")
    tot = dif = same_op = 0
    first = None
    for ca, cb in zip(A["sentinel"], B["sentinel"]):
        two_a = [g for g in ca["gates"] if len(g[1]) > 1]
        two_b = [g for g in cb["gates"] if len(g[1]) > 1]
        if two_a != two_b:
            print(f"  {ca['name']}: the two-qubit gates differ")
        for sa, sb in zip(ca["stretches"], cb["stretches"]):
            tot += 1
            if sa != sb:
                dif += 1
                if same_up_to_phase(sa[2], sb[2]):
                    same_op += 1
                elif first is None:
                    first = (ca["name"], sa[0], sa[1])
    print(f"sentinel: {tot} one-qubit stretches; {dif} differ; of those {same_op} are the same 2 x 2 operation up to a "
          f"phase (to 1e-9), {dif - same_op} are another operation" + (f" (the first: {first})" if first else ""))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("dump")
    d.add_argument("out")
    d.add_argument("--rebuild", default="practice-fez-2026-11-04")
    c = sub.add_parser("compare")
    c.add_argument("a")
    c.add_argument("b")
    a = ap.parse_args(argv)
    if a.cmd == "compare":
        return compare(a.a, a.b)
    doc = dict(env=env(), answers=wall_answers(), rebuild=a.rebuild, sentinel=sentinel(a.rebuild))
    json.dump(doc, open(a.out, "w"), indent=0)
    print(f"diag: written {a.out}: {len(doc['sentinel'])} sentinel circuits, {len(doc['answers'])} wall answers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
