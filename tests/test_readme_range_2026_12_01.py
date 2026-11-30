"""Tests for check_readme_numbers.py step 6 (workplace VS, 2026-12-01; author The Architect): range sentences that
name no record are checked against the column their words point to. No device."""
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import check_readme_numbers as CRN  # noqa: E402

R = os.path.join(ROOT, "results")
N4, N5, N7 = (os.path.join(R, n) for n in ("ohm-ruler4-night-2026-11-26", "ohm-ruler5-night-2026-11-27",
                                            "ohm-ruler7-night-2026-11-30"))
have = lambda *ns: all(os.path.exists(os.path.join(n, "README.md")) for n in ns)


@pytest.mark.skipif(not have(N4), reason="the 11-26 record is not here")
def test_the_readme_before_c32e1f56_is_still_caught(tmp_path):
    r = subprocess.run(["git", "show", "697ca450:results/ohm-ruler4-night-2026-11-26/README.md"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        pytest.skip("git show 697ca450 is not available here")
    night = tmp_path / "ohm-ruler4-night-2026-11-26"
    shutil.copytree(os.path.join(N4, "or4"), night / "or4", ignore=shutil.ignore_patterns("runs", "unsent_*"))
    shutil.copy(os.path.join(N4, "qubits.csv"), night / "qubits.csv")
    (night / "README.md").write_text(r.stdout, encoding="utf-8")
    res = CRN.check_night(str(night))
    hits = [m for m in res["mismatches"] if m["what"].startswith("largest")]
    assert len(hits) == 1 and hits[0]["readme"] == "0.020"
    assert len(res["mismatches"]) == 1                    # no other sentence is misread


@pytest.mark.skipif(not have(N5, N7), reason="the 11-27 / 11-30 records are not here")
def test_fewer_unchecked_and_no_mismatch_on_11_27_and_11_30():
    before = {N5: 8, N7: 9}                               # unchecked range sentences with tools6 (2026-11-27)
    for night, n_before in before.items():
        res = CRN.check_night(night)
        assert res["mismatches"] == []
        assert len(res["ranges_unchecked"]) < n_before
        assert len(res["ranges_checked"]) >= n_before - len(res["ranges_unchecked"])


@pytest.mark.skipif(not have(N7), reason="the 11-30 record is not here")
def test_columns_the_words_point_to():
    srcs = [c["source"] for c in CRN.check_night(N7)["ranges_checked"]]
    assert any(s == "scores3 W_excess" for s in srcs)                       # "raw W ... above the exact value"
    assert any(s == "qubits.csv r_over_e" for s in srcs)                    # "r / e at t >= 3"
    assert any(s.startswith("t_se of de") for s in srcs)                    # "t widths ... for (de)"
    assert any(s.startswith("d of c, d, d1 at t [1], arms ['1', '2']") for s in srcs)   # "in A1 and A2, (c), (d), (d1)"


def test_a_made_up_night_mismatch_and_the_guards(tmp_path):
    import json
    night = tmp_path / "made-up-night"
    (night / "or").mkdir(parents=True)
    cells = {f"A{a}_t{t}_L": dict(K=7, W_excess=0.1 + 0.01 * a + 0.02 * t,
                                  rulers={r: dict(d=0.01 * (a + 1) * t, se=0.01, t_se=0.02 + 0.001 * a, words={})
                                          for r in ("a", "b", "b_out", "c", "d")})
             for a in (0, 1, 2) for t in (1, 3, 4)}
    json.dump(dict(cells=cells), open(night / "or" / "scores3.json", "w"))
    # made-up values: d at t = 3 runs 0.030 to 0.090; W_excess at t = 3 and 4 runs 0.160 to 0.200
    readme = "\n".join([
        "- d is positive at t = 3 for every ruler and arm (+0.030 to +0.090).",
        "- The raw W is above the exact value in every cell at t = 3 and 4 (+0.160 to +0.250).",
        "- The string mirror's <Z> at t = 3 was near 0 (0.01 to 0.02).",
        "- (d) taken qubit by qubit differs from (d) by 0.001 to 0.002 at t = 3.",
    ])
    lines = readme.splitlines()
    checked = []
    for ln, unit in CRN.units(lines):
        for kind, claim, a, b in CRN.range_claims_at(unit):
            r = CRN.resolve_range(str(night), unit, a, b)
            checked.append((ln, claim, None if r is None else CRN._range_ok(kind, claim, r[1])[0]))
    assert checked == [(1, ("+0.030", "+0.090"), True), (2, ("+0.160", "+0.250"), False),
                       (3, ("0.01", "0.02"), None), (4, ("0.001", "0.002"), None)]
