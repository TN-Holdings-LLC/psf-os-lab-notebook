"""Tests of the Arm-style prototypes (proto/arm-isa): no device, no network."""
import math
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PROTO))
sys.path.insert(0, PROTO)
sys.path.insert(0, os.path.join(ROOT, "gpu"))

import cost  # noqa: E402
import layers as Ly  # noqa: E402
import swap_network as W  # noqa: E402
import teleport_cz as Tz  # noqa: E402

FEZ = os.path.join(ROOT, "results", "edge-scan-2026-12-07", "fetch_in", "ibm_fez", "dev")
EDGES = os.path.join(ROOT, "results", "edge-scan-2026-12-07", "edges")
AVOID = os.path.join(ROOT, "results", "edge-scan-2026-12-07", "avoid_edges.json")


def test_formulas():
    assert cost.seconds_formula(15, 4000) == pytest.approx(18.74)
    assert cost.retention(198, 0.9932) == pytest.approx(0.9932 ** 396)
    lo, hi = __import__("newq_common").retention_from_split_night()
    assert 0.993 < lo < hi < 0.999


def test_cost_on_the_edge_scan_record():
    circs, shots = cost.load_circuits(os.path.join(EDGES, "job"))
    import split1014 as S
    c = cost.cost(circs, S.load_dev(FEZ), shots)
    assert (c["circuits"], c["shots"], c["edges"], c["cz_per_qubit_max"]) == (15, 4000, 173, 16)
    assert c["edges_not_working"] == []
    assert round(c["seconds"], 1) == 18.7
    assert cost.verdict(c, 0.5) == "DO NOT SEND" and cost.verdict(c, 0.0) == "SEND"


def _random_line_circuit(n, depth, rng):
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(n)
    for _ in range(depth):
        q = int(rng.integers(n))
        if rng.random() < 0.4 and n > 1:
            a = int(rng.integers(n - 1))
            qc.cz(a, a + 1)
        else:
            [qc.rz, qc.rx][int(rng.integers(2))](float(rng.uniform(-3, 3)), q)
            if rng.random() < 0.3:
                qc.sx(q)
    return qc


def test_layers_round_trip_same_operator():
    from qiskit.quantum_info import Operator
    rng = np.random.default_rng(5)
    for _ in range(20):
        qc = _random_line_circuit(5, 40, rng)
        lay = Ly.from_circuit(qc)
        back = Ly.to_circuit(lay)
        assert not lay.not_fitting
        assert Ly.same_wires(qc, back)
        assert Operator(qc).equiv(Operator(back))
        assert Ly.check(lay) == []


def test_layers_report_what_does_not_fit_and_bad_layers():
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(3)
    qc.rzz(0.3, 0, 2)
    qc.cz(0, 1)
    lay = Ly.from_circuit(qc)
    assert lay.not_fitting == [("rzz", (0, 2))]
    bad = Ly.Layered(3, 0, [Ly.Layer([], [(0, 1), (1, 2)])], [])
    assert any("twice" in p for p in Ly.check(bad))
    import split1014 as S
    dev = S.load_dev(FEZ)
    off = Ly.Layered(156, 0, [Ly.Layer([], [(0, 5)])], [])
    assert any("not on a working coupler" in p for p in Ly.check(off, dev))
    assert any("avoided" in p for p in Ly.check(Ly.Layered(156, 0, [Ly.Layer([], [(0, 1)])], []), dev, [[0, 1]]))


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6, 7])
def test_swap_network(n):
    r = W.verify(n, seed=n)
    assert r["max_amp_diff"] < 1e-9 and r["cz"] == 3 * n * (n - 1) // 2 and r["reversed"]
    assert r["pairs_met"] == n * (n - 1) // 2


def test_swap_network_against_explicit_reversal_and_a_wrong_angle():
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Operator
    n = 5
    th = W.random_thetas(n, np.random.default_rng(3))
    net, _ = W.network(n, th)
    rev = QuantumCircuit(n)
    for i in range(n // 2):
        rev.swap(i, n - 1 - i)
    assert Operator(net.compose(rev)).equiv(Operator(W.reference(n, th)))
    th[(0, 1)] += 0.1
    assert not Operator(net.compose(rev)).equiv(Operator(W.reference(n, th)))


def test_swap_network_on_the_fez_record(tmp_path):
    qc, chain, _ = W.build_on_device(FEZ, 8, str(tmp_path / "s.qpy"), avoid=AVOID)
    import split1014 as S
    lay = Ly.from_circuit(qc)
    av = [e["qubits"] for e in __import__("json").load(open(AVOID))["edges"]]
    assert Ly.check(lay, S.load_dev(FEZ), av) == []
    assert sum(len(L.cz) for L in lay.layers) == 84 and len(lay.layers) == 24


@pytest.mark.parametrize("d", [1, 2, 3, 4, 5, 6])
def test_teleport_cz(d):
    for seed in (1, 2):
        r = Tz.verify(d, seed)
        assert r["worst_one_minus_overlap"] < 1e-9 and r["cz"] == d
    assert Tz.counts(d)["cz_layers"] <= 3


def test_teleport_cz_wrong_correction_is_caught(monkeypatch):
    orig = Tz.circuit

    def drop(d, deferred=True):
        qc, za, zb, xm = orig(d)
        return qc, za[:-1], zb, xm
    monkeypatch.setattr(Tz, "circuit", drop)
    assert Tz.verify(5, 1)["worst_one_minus_overlap"] > 0.1
