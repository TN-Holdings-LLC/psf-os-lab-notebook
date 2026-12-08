"""Planted faults for gpu/avoid_pays.py (draft of 2026-12-08 b): each fault goes into a copy of one built circuit, the
check runs on the copy, and it must FAIL on the named items. usage: python plant_faults.py OUT DEV"""
import json
import os
import shutil
import subprocess
import sys

from qiskit import qpy
from qiskit.circuit.library import CZGate, XGate

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "..", "gpu", "avoid_pays.py")


def plant(out, name, how):
    p = os.path.join(out, "runs", name + ".qpy")
    qc = qpy.load(open(p, "rb"))[0]
    rec = json.load(open(os.path.join(out, "runs", name + ".json")))
    ch = rec["chain"]
    if how == "drop_cz":
        del qc.data[next(k for k, x in enumerate(qc.data) if x.operation.name == "cz")]
    elif how == "extra_x":
        qc.data.insert(0, qc.data[0].replace(operation=XGate(), qubits=[qc.qubits[ch[1]]], clbits=[]))
    elif how == "cz_on_listed":  # a CZ pair (the identity) on a listed edge in a G circuit
        e = rec["listed"][0]
        for _ in range(2):
            qc.data.insert(0, qc.data[0].replace(operation=CZGate(), qubits=[qc.qubits[e[0]], qc.qubits[e[1]]],
                                                 clbits=[]))
    with open(p, "wb") as fh:
        qpy.dump([qc], fh)


def main(out, dev):
    cases = [("pays_G0_mirror", "cz_on_listed", ["cz_count", "listed"]),
             ("pays_W1_mirror", "drop_cz", ["cz_count", "ideal"]),
             ("pays_G2_ro1", "extra_x", ["ideal"])]
    ok_all = True
    for name, how, want in cases:
        cp = out.rstrip("/") + "_fault"
        shutil.rmtree(cp, ignore_errors=True)
        shutil.copytree(out, cp)
        plant(cp, name, how)
        p = subprocess.run([sys.executable, TOOL, "check", cp, dev], capture_output=True, text=True)
        line = next((l for l in p.stdout.splitlines() if l.startswith(f"FAIL {name}")), "")
        hit = p.returncode != 0 and all(w in line for w in want)
        ok_all &= hit
        print(f"avoid_pays {name} {how}: {'FAIL as planted' if hit else 'NOT CAUGHT'} ({line[:160]})")
        shutil.rmtree(cp)
    print("planted faults: all caught" if ok_all else "planted faults: NOT ALL CAUGHT")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
