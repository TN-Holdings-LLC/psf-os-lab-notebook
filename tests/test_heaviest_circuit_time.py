"""Tests for tools/heaviest_circuit_time.py (workplace VS, 2026-12-01; author The Architect): on a small made-up job
the heaviest circuit (most qubits on its touched qubits, then most operations) is chosen, a circuit over 28 qubits is
left out, and the report has its three lines. No device."""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

qiskit = pytest.importorskip("qiskit")
pytest.importorskip("qiskit_aer")
pytest.importorskip("psf_os")

import heaviest_circuit_time as HCT  # noqa: E402


def _ghz(width, n, depth=1):
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(width, n)
    for _ in range(depth):
        qc.h(0)
        for i in range(n - 1):
            qc.cx(i, i + 1)
    qc.barrier()
    qc.measure(range(n), range(n))
    return qc


def _job(tmp_path):
    from qiskit import qpy
    circs = [_ghz(40, 3), _ghz(40, 5, depth=1), _ghz(40, 5, depth=3), _ghz(40, 30)]   # made-up circuits
    job = tmp_path / "job"
    job.mkdir()
    with open(job / "circuits.qpy", "wb") as f:
        qpy.dump(circs, f)
    names = ["small", "five_short", "five_long", "too_wide"]
    man = dict(shots=10, cells=[dict(cell=i, name=n) for i, n in enumerate(names)],
               pubs=[dict(cell=i) for i in range(len(names))])
    (job / "manifest.json").write_text(json.dumps(man), encoding="utf-8")
    return job


def test_the_heaviest_is_chosen_and_wide_ones_left_out(tmp_path):
    r = HCT.run(str(_job(tmp_path)))
    assert r["circuits"] == 4 and r["kept"] == 3 and r["left_out"] == [3]
    assert (r["heaviest"]["pub"], r["heaviest"]["name"], r["heaviest"]["qubits"]) == (2, "five_long", 5)
    assert r["by_qubits"] == {5: 2, 3: 1}
    assert r["heaviest"]["seconds"] >= 0 and r["estimate_all_seconds"] >= r["heaviest"]["seconds"]


def test_the_report_lines(tmp_path):
    res = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "heaviest_circuit_time.py"),
                          str(_job(tmp_path))], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    lines = res.stdout.strip().splitlines()
    assert len(lines) == 3
    assert lines[0].startswith("heaviest circuit: pub 2 five_long, 5 qubits,") and "s on Aer statevector (10 shots)" in lines[0]
    assert "left out over 28 qubits: 1" in lines[1]
    assert "a guess, not measured" in lines[2]


def test_a_folder_without_circuits_stops(tmp_path):
    res = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "heaviest_circuit_time.py"), str(tmp_path)],
                         capture_output=True, text=True)
    assert res.returncode == 2
