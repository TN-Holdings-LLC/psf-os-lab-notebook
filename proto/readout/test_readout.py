"""R5's tests (python -m pytest proto/readout -q)."""
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import readout as R                                         # noqa: E402

PRE = os.path.join(ROOT, "results", "avoid-pays-2026-12-14", "pre")


def test_missing_readout1_stops(tmp_path):
    dst = tmp_path / "pre"
    shutil.copytree(PRE, dst)
    import json
    for f in os.listdir(dst / "runs"):
        if f.endswith(".json") and json.load(open(dst / "runs" / f)).get("role") == "readout1":
            os.remove(dst / "runs" / f)
    with pytest.raises(ValueError):
        R.shares([str(dst)])


def test_threshold_is_a_parameter():
    ro = R.shares([PRE])
    assert len(R.low_qubits(ro, 0.95)) > len(R.low_qubits(ro, 0.90))


def test_where_never_absolute():
    assert R.where("/somewhere/else/edges") == "OUT/edges"
    assert R.where(os.path.join(ROOT, "results", "x")) == os.path.join("results", "x")


def test_exclude_does_not_change_the_record():
    import split1014 as S
    dev = S.load_dev(os.path.join(ROOT, "results", "avoid-pays-2026-12-14", "fetch_in_main", "ibm_fez", "dev"))
    before = list(dev.failed_qubits)
    d = R.exclude(dev, [25, 81])
    assert dev.failed_qubits == before and {25, 81} <= set(d.failed_qubits)
