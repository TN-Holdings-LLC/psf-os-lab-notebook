"""Planted faults for the three question drafts of 2026-12-07 g: each fault is written into a copy of one built
circuit, the tool's check is run on the copy, and the check must FAIL on the named item.
usage: python plant_faults.py OUT_RETURN OUT_SIZE OUT_ARROW DEV   (copies are made next to each OUT)."""
import json
import os
import shutil
import subprocess
import sys

from qiskit import qpy
from qiskit.circuit.library import HGate, SXGate, XGate

HERE = os.path.dirname(os.path.abspath(__file__))
GPU = os.path.join(HERE, "..", "..", "gpu")


def plant(out, name, how):
    p = os.path.join(out, "runs", name + ".qpy")
    qc = qpy.load(open(p, "rb"))[0]
    rec = json.load(open(os.path.join(out, "runs", name + ".json")))
    ch = rec["chain"]
    if how == "drop_cz":
        i = next(k for k, x in enumerate(qc.data) if x.operation.name == "cz")
        del qc.data[i]
    elif how == "extra_x":
        qc.data.insert(next(k for k, x in enumerate(qc.data) if x.operation.name == "measure"),
                       qc.data[0].replace(operation=XGate(),
                                          qubits=[qc.qubits[ch[1]]], clbits=[]))
    elif how == "h_gate":
        qc.data.insert(0, qc.data[0].replace(operation=HGate(),
                                             qubits=[qc.qubits[ch[0]]], clbits=[]))
    elif how == "off_chain":  # four sx on a qubit off the chain (the identity there)
        off = next(q for q in range(qc.num_qubits) if q not in ch)
        for k in range(4):
            qc.data.insert(k, qc.data[0].replace(operation=SXGate(), qubits=[qc.qubits[off]], clbits=[]))
    elif how == "two_x":  # two x on one chain qubit: the same unitary, one more gate pair and a longer circuit
        for _ in range(2):
            qc.data.insert(0, qc.data[0].replace(operation=XGate(), qubits=[qc.qubits[ch[0]]], clbits=[]))
    with open(p, "wb") as fh:
        qpy.dump([qc], fh)


def run(tool, out, dev):
    p = subprocess.run([sys.executable, os.path.join(GPU, tool), "check", out, dev], capture_output=True, text=True)
    return p.returncode, [l for l in p.stdout.splitlines() if l.startswith("FAIL")]


def main(o_ret, o_size, o_arr, dev):
    cases = [("return_night.py", o_ret, "ret_alt01_s2", "drop_cz", ["cz_count"]),
             ("return_night.py", o_ret, "ret_alt01_s2", "extra_x", ["as_answers"]),
             ("return_night.py", o_ret, "ret_zeros_s1", "h_gate", ["gates"]),
             ("size_night.py", o_size, "size_A_n8_mirror", "drop_cz", ["cz_count", "ideal"]),
             ("size_night.py", o_size, "size_B_n12_mirror", "extra_x", ["ideal"]),
             ("size_night.py", o_size, "size_A_n4_mirror", "off_chain", ["qubits"]),
             ("arrow_night.py", o_arr, "arrow_A_s2_B", "drop_cz", ["cz_count", "ideal", "pair_gates"]),
             ("arrow_night.py", o_arr, "arrow_B_s1_F", "extra_x", ["ideal", "pair_gates"]),
             ("arrow_night.py", o_arr, "arrow_A_s1_F", "two_x", ["pair_gates", "pair_length"])]
    ok_all = True
    for tool, out, name, how, want in cases:
        cp = out.rstrip("/") + "_fault"
        shutil.rmtree(cp, ignore_errors=True)
        shutil.copytree(out, cp)
        plant(cp, name, how)
        code, fails = run(tool, cp, dev)
        line = next((l for l in fails if name in l), "")
        hit = code != 0 and all(w in line for w in want)
        ok_all &= hit
        print(f"{tool} {name} {how}: {'FAIL as planted' if hit else 'NOT CAUGHT'} ({line[:150]})")
        shutil.rmtree(cp)
    print("planted faults: all caught" if ok_all else "planted faults: NOT ALL CAUGHT")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
