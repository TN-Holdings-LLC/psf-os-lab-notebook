"""Planted faults for the wall, echo and demon drafts as re-placed on 2026-12-08 (avoid list): each fault goes into a
copy of one built circuit, the tool's check runs on the copy, and it must FAIL on the named items.
usage: python plant_faults.py OUT_WALL OUT_ECHO OUT_DEMON DEV AVOID.json"""
import json
import os
import shutil
import subprocess
import sys

from qiskit import qpy
from qiskit.circuit.library import CZGate, XGate

HERE = os.path.dirname(os.path.abspath(__file__))
GPU = os.path.join(HERE, "..", "..", "gpu")


def plant(out, name, how, avoid):
    p = os.path.join(out, "runs", name + ".qpy")
    qc = qpy.load(open(p, "rb"))[0]
    rec = json.load(open(os.path.join(out, "runs", name + ".json")))
    ch = rec["chain"]
    if how == "drop_cz":
        del qc.data[next(k for k, x in enumerate(qc.data) if x.operation.name == "cz")]
    elif how == "extra_x":
        qc.data.insert(0, qc.data[0].replace(operation=XGate(), qubits=[qc.qubits[ch[0]]], clbits=[]))
    elif how == "cz_on_avoided":  # two CZ on an avoided edge (the identity): count, qubits and avoided must FAIL
        e = json.load(open(avoid))["edges"][0]["qubits"]
        for _ in range(2):
            qc.data.insert(0, qc.data[0].replace(operation=CZGate(), qubits=[qc.qubits[e[0]], qc.qubits[e[1]]],
                                                 clbits=[]))
    with open(p, "wb") as fh:
        qpy.dump([qc], fh)


def main(o_wall, o_echo, o_demon, dev, avoid):
    cases = [("wall_night.py", o_wall, "wall_xx_t2", "drop_cz", ["cz_count"]),
             ("wall_night.py", o_wall, "wall_xxz_t1", "cz_on_avoided", ["cz_count", "qubits", "avoided"]),
             ("echo_night.py", o_echo, "echo_t1_rz_end_e1o4", "extra_x", ["as_answers"]),
             ("echo_night.py", o_echo, "echo_t3_none_none_e0", "cz_on_avoided", ["cz_count", "qubits", "avoided"]),
             ("demon_night.py", o_demon, "demon_th1o4_ff", "drop_cz", ["cz_count"]),
             ("demon_night.py", o_demon, "demon_th1o2_rec", "cz_on_avoided", ["qubits", "avoided"])]
    ok_all = True
    for tool, out, name, how, want in cases:
        cp = out.rstrip("/") + "_fault"
        shutil.rmtree(cp, ignore_errors=True)
        shutil.copytree(out, cp)
        plant(cp, name, how, avoid)
        p = subprocess.run([sys.executable, os.path.join(GPU, tool), "check", cp, dev], capture_output=True, text=True)
        line = next((l for l in p.stdout.splitlines() if l.startswith(f"FAIL {name}")), "")
        hit = p.returncode != 0 and all(w in line for w in want)
        ok_all &= hit
        print(f"{tool} {name} {how}: {'FAIL as planted' if hit else 'NOT CAUGHT'} ({line[:160]})")
        shutil.rmtree(cp)
    print("planted faults: all caught" if ok_all else "planted faults: NOT ALL CAUGHT")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:6]))
