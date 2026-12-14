"""Planted faults (copy kept in notes/drafts_2026-12-14) for the 2026-12-14 avoid-pays draft (test only). usage: plant14.py NB PRE_DIR PAYS_DIR DEV WORK"""
import json
import os
import shutil
import subprocess
import sys

from qiskit import qpy, QuantumCircuit

NB, PRE, PAYS, DEV, WORK = sys.argv[1:6]


def load(d, name):
    r = json.load(open(os.path.join(d, "runs", name + ".json")))
    p = os.path.join(d, "runs", r["export"]["qpy"])
    return p, qpy.load(open(p, "rb"))[0]


def save(p, qc):
    with open(p, "wb") as fh:
        qpy.dump(qc, fh)


def rebuild(qc, keep=lambda i, x: True, extra_front=(), extra_end=()):
    new = QuantumCircuit(*qc.qregs, *qc.cregs)
    for g, qs in extra_front:
        getattr(new, g)(*qs)
    for i, x in enumerate(qc.data):
        if keep(i, x):
            new.append(x.operation, x.qubits, x.clbits)
    for g, qs in extra_end:
        getattr(new, g)(*qs)
    return new


def run(tool, d, label):
    out = subprocess.run([sys.executable, os.path.join(NB, tool), "check", d, DEV], capture_output=True, text=True)
    lines = [l for l in out.stdout.splitlines() if l.startswith("FAIL") or " of " in l]
    print(f"-- {label}: exit {out.returncode}")
    for l in lines:
        print("   " + l)


def fresh(src, tag):
    d = os.path.join(WORK, tag)
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(src, d)
    return d


def names(d):
    return sorted(f[:-5] for f in os.listdir(os.path.join(d, "runs")) if f.endswith(".json"))


ro0 = [n for n in names(PRE) if json.load(open(os.path.join(PRE, "runs", n + ".json")))["role"] == "readout0"][0]
ro1 = [n for n in names(PRE) if json.load(open(os.path.join(PRE, "runs", n + ".json")))["role"] == "readout1"][0]
print("== readout_pre planted faults")
d = fresh(PRE, "f_x_in_ro0"); p, qc = load(d, ro0); save(p, rebuild(qc, extra_front=[("x", (5,))])); run("gpu/readout_pre.py", d, "an x in readout0")
d = fresh(PRE, "f_x_missing"); p, qc = load(d, ro1)
first_x = next(i for i, x in enumerate(qc.data) if x.operation.name == "x")
save(p, rebuild(qc, keep=lambda i, x: i != first_x)); run("gpu/readout_pre.py", d, "one x missing in readout1")
d = fresh(PRE, "f_meas_missing"); p, qc = load(d, ro0)
last_m = max(i for i, x in enumerate(qc.data) if x.operation.name == "measure")
save(p, rebuild(qc, keep=lambda i, x: i != last_m)); run("gpu/readout_pre.py", d, "one measurement missing in readout0")
d = fresh(PRE, "f_cz"); p, qc = load(d, ro0); save(p, rebuild(qc, extra_front=[("cz", (0, 1))])); run("gpu/readout_pre.py", d, "a cz in readout0")
d = fresh(PRE, "f_failed"); p, qc = load(d, ro1); save(p, rebuild(qc, extra_front=[("x", (72,)), ("x", (72,))])); run("gpu/readout_pre.py", d, "two x on failed qubit 72 in readout1")
d = fresh(PRE, "f_x_after"); p, qc = load(d, ro1)
save(p, rebuild(qc, keep=lambda i, x: i != first_x, extra_end=[("x", (qc.find_bit(qc.data[first_x].qubits[0]).index,))]))
run("gpu/readout_pre.py", d, "an x moved after the measurements in readout1")

print("== avoid_pays planted faults (G by a,b,c,e; W by a,b,c)")
g1 = "pays_G1_mirror"
d = fresh(PAYS, "f_g1_e_edge"); p, qc = load(d, g1); save(p, rebuild(qc, extra_front=[("cz", (90, 91)), ("cz", (90, 91))]))
run("gpu/avoid_pays.py", d, "a CZ pair on the (e) edge 90-91 in G1")
d = fresh(PAYS, "f_w_cz_removed"); p, qc = load(d, "pays_W1_mirror")
cz0 = next(i for i, x in enumerate(qc.data) if x.operation.name == "cz")
save(p, rebuild(qc, keep=lambda i, x: i != cz0)); run("gpu/avoid_pays.py", d, "a CZ removed in W1")
d = fresh(PAYS, "f_ro_extra_x"); p, qc = load(d, "pays_G0_ro0"); save(p, rebuild(qc, extra_front=[("x", (51,))]))
run("gpu/avoid_pays.py", d, "an extra x in G0's readout0")
