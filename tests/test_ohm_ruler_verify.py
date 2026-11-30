"""tools/ohm_ruler_verify.py against the home VS's per-night checks (notes/verify_2026-11-26, -27, -30): the same numbers
and words on the three nights, and only the predictions passed in the prediction fields.

Needs qiskit, qiskit-aer and the sealed 9-pair answers outside the repository (OHM_SEALED_ANSWERS=path); skipped
without them. Each night re-counts its job (about a minute).
Author: The Architect <love.os.architect@proton.me>
"""
import json
import os
import subprocess
import sys

import pytest

pytest.importorskip("qiskit")
pytest.importorskip("qiskit_aer")
ANS = os.environ.get("OHM_SEALED_ANSWERS")
if not ANS or not os.path.exists(ANS):
    pytest.skip("needs OHM_SEALED_ANSWERS (the sealed 9-pair answers)", allow_module_level=True)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NIGHTS = {
    "ohm-ruler4-night-2026-11-26": ("notes/verify_2026-11-26/or4_independent_check.json",
                                    ["OR4-1:raw_W_reads_t3", "OR4-2:fez_drow4_102,104_below_tau"],
                                    {"OR4-2": ("or4_2", "word")}),
    "ohm-ruler5-night-2026-11-27": ("notes/verify_2026-11-27/or5_independent_check.json",
                                    ["OR5-1:raw_W_reads_t3", "OR5-2:fez_drow4_101-104_below_tau"],
                                    {"OR5-1": ("or5_1", None), "OR5-2": ("or5_2", "word")}),
    "ohm-ruler7-night-2026-11-30": ("notes/verify_2026-11-30/or7_independent_check.json",
                                    ["OR7-1:raw_W_reads_t3"],
                                    {"OR7-1": ("or7_1", None)}),
}
_cache = {}


def run(night, tmp_path_factory):
    if night not in _cache:
        out = tmp_path_factory.mktemp("v") / "out.json"
        cmd = [sys.executable, "tools/ohm_ruler_verify.py", f"results/{night}", "--answers", ANS, "--out", str(out)]
        for p in NIGHTS[night][1]:
            cmd += ["--predict", p]
        subprocess.run(cmd, check=True, capture_output=True, cwd=ROOT)
        _cache[night] = json.load(open(out))
    return _cache[night]


def same(a, b, path=""):
    """Numbers equal to 1e-12, everything else equal."""
    if isinstance(a, dict) and isinstance(b, dict):
        assert set(a) == set(b), (path, set(a) ^ set(b))
        for k in a:
            same(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        assert len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)):
            same(x, y, f"{path}[{i}]")
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        assert abs(a - b) <= 1e-12, (path, a, b)
    else:
        assert a == b, (path, a, b)


KEYS = ["cells", "uniform", "direction", "tableB", "order", "growth", "mirror_per_qubit", "readout_circuits",
        "sentinel_overlap", "structure", "cz", "mirror_cz", "noise_free_vs_answers_worst", "answers_vs_by_label_worst",
        "mirrors_noise_free_worst", "answers_sha256", "qpy_sha256_matches_manifest", "n_circuits", "usage", "queue"]


@pytest.mark.parametrize("night", list(NIGHTS))
def test_same_numbers_and_words(night, tmp_path_factory):
    u = run(night, tmp_path_factory)
    old = json.load(open(os.path.join(ROOT, NIGHTS[night][0])))
    for k in KEYS:
        if k in old:
            if k == "readout_circuits" and "p2d_readout_s00" not in u[k]:
                continue
            if k == "readout_circuits":
                # the 11-26 tool keyed the readout circuits by string, the new one by record name; the fields both
                # write are compared (11-26's clbit_order_is_position_order became map_as_user_t4 from 11-27)
                new = {n.split("_")[-1]: v for n, v in u[k].items()}
                assert set(new) == set(old[k])
                for s_ in old[k]:
                    both = set(new[s_]) & set(old[k][s_])
                    same({x: new[s_][x] for x in both}, {x: old[k][s_][x] for x in both}, f"{k}.{s_}")
                continue
            same(u[k], old[k], k)
    # the fourth night's rulers, the tau rows, the readout values
    for cell, n4 in old["night4"].items():
        same({k: v for k, v in u["night4"][cell].items() if k in n4}, n4, f"night4.{cell}")
    rk = "readout_pairs" if "readout_pairs" in old else "readout_beside"
    same(u[rk], old[rk], rk)
    # against the declared scorer: no difference, as the per-night tools found
    assert u["vs_declared"]["differences"] == [] and u["vs_declared"]["words_equal"]
    assert u["vs_declared_night_scores"]["differences"] == []
    # qubits.csv: the per-night tools' differences, less the R columns at t = 1 (tested at t >= 3 only, as declared
    # from 11-27; the 11-26 tool also tested them at t = 1)
    left = [d for d in old["qubits_csv"]["differences"] if not ("', '1', '" in d and ("R_LOW" in d or "R_HIGH" in d))]
    assert u["qubits_csv"]["differences"] == left
    assert u["qubits_csv"]["matched"] == old["qubits_csv"]["matched"] == 126


@pytest.mark.parametrize("night", list(NIGHTS))
def test_only_the_predictions_passed(night, tmp_path_factory):
    u = run(night, tmp_path_factory)
    old = json.load(open(os.path.join(ROOT, NIGHTS[night][0])))
    passed = [p.split(":")[0] for p in NIGHTS[night][1]]
    assert list(u["predictions"]) == passed
    for pid, (key, sub) in NIGHTS[night][2].items():
        want = old[key] if sub is None else old[key][sub]
        assert u["predictions"][pid]["word"] == want, (pid, u["predictions"][pid], want)
    for k in u:
        assert not (k.startswith("or") and k[2:3].isdigit()), f"leftover prediction field {k}"
    if night == "ohm-ruler7-night-2026-11-30":
        # score5 prints OR5-2 on every night of its design; it is set apart, not a prediction of the night
        assert list(u["score_fields_not_this_nights_predictions"]) == ["or5_2"]
