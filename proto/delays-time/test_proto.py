"""Tests of the prototype against psf-os 0.4.1 (python -m pytest proto/delays-time -q)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import delays_cf as P                                       # noqa: E402
import time_model as T                                      # noqa: E402

DT = 4e-9
TIMING = {"constraints": {"granularity": 1, "min_length": 2, "pulse_alignment": 1, "acquire_alignment": 1}}


def base():
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(3, 1, name="t")
    qc.h(0)
    qc.measure(0, 0)
    return qc


def flat_circuits():
    out = []
    for spec in ([(1, 20, "us")], [(1, 20, "us"), (1, 5000, "dt")], [(0, 1, "dt"), (2, 3, "ms")], []):
        qc = base()
        for q, d, u in spec:
            qc.delay(d, q, unit=u)
        out.append(qc)
    return out


def test_same_as_psfos_without_control_flow():
    from psf_os import job as J
    cs = flat_circuits()
    a, b = J.delays_to_dt(cs, DT), P.to_dt(cs, DT)
    assert [list(x.data) for x in a] == [list(x.data) for x in b]
    assert J.delay_record(a, DT) == P.delay_record(b, DT, "max") == P.delay_record(b, DT, "all")
    assert J.delay_grid_problems(a, TIMING) == P.grid_problems(b, TIMING)


def test_same_as_psfos_cost_delay_dt():
    from psf_os import cost as C
    for c in P.to_dt(flat_circuits(), DT):
        assert C._delay_dt(c) == P.delay_dt(c)


def test_if_else_delay_is_seen_and_limited():
    from psf_os import job as J
    qc = base()
    with qc.if_test((qc.clbits[0], 1)):
        qc.delay(30000, 1, unit="dt")
    assert J.delay_record([qc], DT) is None                # psf-os 0.4.1 does not see it
    assert P.delay_record([qc], DT) == [dict(pub=0, dt=30000, us=120.0)]
    assert len(P.limit_problems([qc], DT)) == 1


def test_unit_inside_block_rewritten():
    qc = base()
    with qc.if_test((qc.clbits[0], 1)):
        qc.delay(3, 1, unit="us")
    (c,) = P.to_dt([qc], DT)
    inner = c.data[-1].operation.blocks[0].data[0].operation
    assert (inner.duration, inner.unit) == (750, "dt")
    assert qc.data[-1].operation.blocks[0].data[0].operation.unit == "us"   # the input is not changed


def test_not_whole_dt_refused_inside_block():
    qc = base()
    with qc.if_test((qc.clbits[0], 1)):
        qc.delay(1, 1, unit="ns")                           # 0.25 dt
    with pytest.raises(ValueError):
        P.to_dt([qc], DT)


def test_branch_rules():
    qc = base()
    with qc.if_test((qc.clbits[0], 1)) as other:
        qc.delay(600, 1, unit="dt")
    with other:
        qc.delay(700, 1, unit="dt")
    assert P.delay_dt(qc, "max") == 700
    assert P.delay_dt(qc, "all") == 1300
    with pytest.raises(ValueError):
        P.delay_dt(qc, "min")


def test_branch_qubits_map_to_outer_qubits():
    qc = base()
    qc.delay(100, 2, unit="dt")
    with qc.if_test((qc.clbits[0], 1)):
        qc.delay(50, 2, unit="dt")
        qc.delay(500, 1, unit="dt")
    assert P.per_qubit_dt(qc) == {2: 150, 1: 500}


def test_for_loop_and_nesting():
    qc = base()
    with qc.for_loop(range(3)):
        qc.delay(40, 1, unit="dt")
        with qc.if_test((qc.clbits[0], 1)):
            qc.delay(10, 1, unit="dt")
    assert P.delay_dt(qc) == 3 * (40 + 10)


def test_grid_inside_for_loop():
    from psf_os import job as J
    qc = base()
    with qc.for_loop(range(2)):
        qc.delay(1, 1, unit="dt")
    assert J.delay_grid_problems([qc], TIMING) == []        # psf-os opens if_else only
    assert P.grid_problems([qc], TIMING) == [dict(pub=0, dt=1)]


def test_while_loop_refused():
    qc = base()
    with qc.while_loop((qc.clbits[0], 1)):
        qc.delay(10, 1, unit="dt")
        qc.measure(1, 0)
    assert P.refusals(qc)
    with pytest.raises(ValueError):
        P.delay_dt(qc)


def test_while_loop_without_delay_is_fine():
    qc = base()
    with qc.while_loop((qc.clbits[0], 1)):
        qc.measure(1, 0)
    assert P.refusals(qc) == [] and P.delay_dt(qc) == 0


@pytest.mark.parametrize("n,shots,d", [(1, 4000, 0.0), (6, 4000, 0.0), (18, 4000, 0.0), (994, 250, 0.0),
                                       (15, 4000, 1.6e-4), (350, 1000, 2.58e-4)])
def test_time_rows_equal_psfos(n, shots, d):
    from psf_os import cost as C
    from psf_os import job as J
    assert abs(T.seconds(n, shots, d, "model") - J.qpu_seconds(n, shots, d)) < 1e-9
    assert abs(T.seconds(n, shots, d, "formula") - C.seconds_formula(n, shots, d)) < 1e-9


def test_default_not_chosen():
    assert T.DEFAULT is None
    with pytest.raises(ValueError):
        T.seconds(1, 1)
