"""Tests for tools/ruler_nights_side.py (workplace VS, 2026-11-30; author The Architect): the table is built from the
2026-11-26 (fez) and 2026-11-27 (kingston) records, every value written equals the record's value at 3 decimals, and
the night-to-night difference is computed for two nights of one design. No device."""
import csv
import json
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import ruler_nights_side as RNS  # noqa: E402

N4 = os.path.join(ROOT, "results", "ohm-ruler4-night-2026-11-26")
N5 = os.path.join(ROOT, "results", "ohm-ruler5-night-2026-11-27")
need = pytest.mark.skipif(not (os.path.exists(os.path.join(N4, "or4", "scores3.json")) and
                               os.path.exists(os.path.join(N5, "or5", "scores5.json"))),
                          reason="the 11-26 / 11-27 records are not here")
r3 = lambda x: f"{x:.3f}"


@need
def test_table_from_the_two_nights_equals_the_records(tmp_path):
    out = tmp_path / "side"
    res = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "ruler_nights_side.py"), N4, N5,
                          "--out", str(out)], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    cells = list(csv.DictReader(open(out / "cells.csv", encoding="utf-8")))
    rulers = list(csv.DictReader(open(out / "rulers.csv", encoding="utf-8")))
    readout = list(csv.DictReader(open(out / "readout.csv", encoding="utf-8")))
    assert {(c["night"], c["device"], c["design"]) for c in cells} == {
        ("ohm-ruler4-night-2026-11-26", "ibm_fez", "173"), ("ohm-ruler5-night-2026-11-27", "ibm_kingston", "175")}
    for night, sub, later in ((N4, "or4", "scores4"), (N5, "or5", "scores5")):
        name = os.path.basename(night)
        s3 = json.load(open(os.path.join(night, sub, "scores3.json")))
        sl = json.load(open(os.path.join(night, sub, later + ".json")))
        mine = {c["cell"]: c for c in cells if c["night"] == name}
        assert set(mine) == set(s3["cells"])
        for key, c in s3["cells"].items():
            row = mine[key]
            assert (row["M_ratio"], row["W_ratio"], row["M"], row["W"]) == (r3(c["M_ratio"]), r3(c["W_ratio"]), c["M"], c["W"])
            assert row["uniform"] == (s3["uniform"].get(key) or {}).get("word", "")
            assert row["direction_rho_a"] == (s3["direction"].get(key) or {}).get("word", "")
            assert row["de_vs_d"] == sl["cells"][key].get("de_vs_d", "")
            for rn, v in c["rulers"].items():
                got = [r for r in rulers if (r["night"], r["cell"], r["ruler"], r["source"]) == (name, key, rn, "scores3")]
                assert len(got) == 1 and got[0]["d"] == r3(v["d"]) and got[0]["word_t"] == v["words"]["t"]
            for rn in ("e", "de", "a_prime"):
                if rn in sl["cells"][key]:
                    v = sl["cells"][key][rn]
                    got = [r for r in rulers if (r["night"], r["cell"], r["ruler"], r["source"]) == (name, key, rn, later)]
                    assert len(got) == 1 and got[0]["d"] == r3(v["d"]) and got[0]["word_2se"] == v["words"]["2se"]
    # the readout: the fifth night's head and tail, the fourth night's pair difference
    s5 = json.load(open(os.path.join(N5, "or5", "scores5.json")))
    for q, v in s5["readout_beside"].items():
        row = [r for r in readout if r["night"] == os.path.basename(N5) and r["physical"] == q]
        assert len(row) == 1 and row[0]["tail_minus_head"] == r3(v["tail_minus_head"])
    assert all(r["pair_difference"] for r in readout if r["night"] == os.path.basename(N4))
    # tau: the qubits written as left out equal qubits.csv
    for night in (N4, N5):
        left = sorted(int(r["physical"]) for r in csv.DictReader(open(os.path.join(night, "qubits.csv"), encoding="utf-8"))
                      if r["left_out_at_tau"] == "True")
        mine = sorted(int(q) for c in cells if c["night"] == os.path.basename(night) for q in c["left_out_at_tau"].split())
        assert mine == left


@need
def test_two_nights_of_one_design_give_a_difference(tmp_path):
    a, b = tmp_path / "night-a", tmp_path / "night-b"
    for d in (a, b):
        shutil.copytree(os.path.join(N5, "or5"), d / "or5", ignore=shutil.ignore_patterns("runs", "unsent_*"))
        shutil.copy(os.path.join(N5, "qubits.csv"), d / "qubits.csv")
    p = b / "or5" / "scores3.json"
    s3 = json.load(open(p))
    r = s3["cells"]["A0_t3_L"]["rulers"]["d"]
    r["d"] += 3 * r["se"] * 2 ** 0.5                    # three shot errors apart (a made-up shift)
    json.dump(s3, open(p, "w"))
    groups = RNS.summary([RNS.read_night(str(a)), RNS.read_night(str(b))])
    assert len(groups) == 1 and len(groups[0]["nights"]) == 2
    row = [x for x in groups[0]["rows"] if (x["cell"], x["ruler"], x["source"]) == ("A0_t3_L", "d", "scores3")][0]
    assert abs(row["z"] - 3.0) < 1e-9
    same = [x for x in groups[0]["rows"] if (x["cell"], x["ruler"]) == ("A0_t1_L", "b")][0]
    assert same["z"] == 0


@need
def test_173_and_175_pair_and_the_readout_columns_are_marked(tmp_path):
    """Home's rule of 2026-11-30b: the fourth night's 173 and the fifth night's 175 circuits share the 169 common
    circuits and pair; the rulers made from the readout circuits are marked readout_differs; the third night (169, no
    readout circuits) stays apart. The copy of 11-27 is relabelled ibm_fez so that the two share a device."""
    n4, n5 = tmp_path / "night-173", tmp_path / "night-175"
    shutil.copytree(os.path.join(N4, "or4"), n4 / "or4", ignore=shutil.ignore_patterns("runs", "unsent_*"))
    shutil.copy(os.path.join(N4, "qubits.csv"), n4 / "qubits.csv")
    shutil.copytree(os.path.join(N5, "or5"), n5 / "or5", ignore=shutil.ignore_patterns("runs", "unsent_*"))
    shutil.copy(os.path.join(N5, "qubits.csv"), n5 / "qubits.csv")
    for f in ("scores3.json", "scores5.json"):
        p = n5 / "or5" / f
        d = json.load(open(p))
        d["device"] = "ibm_fez"
        json.dump(d, open(p, "w"))
    nights = [RNS.read_night(str(n4)), RNS.read_night(str(n5))]
    n3 = os.path.join(ROOT, "results", "ohm-ruler3-night-2026-11-25")
    if os.path.exists(os.path.join(n3, "or3", "scores3.json")):
        nights.append(RNS.read_night(n3))
    groups = RNS.summary(nights)
    paired = [g for g in groups if len(g["nights"]) == 2]
    assert len(paired) == 1 and sorted(paired[0]["designs"]) == [173, 175] and paired[0]["readout_differs"]
    rows = paired[0]["rows"]
    assert all(r["readout_differs"] for r in rows if r["ruler"] in ("e", "de"))
    assert not any(r["readout_differs"] for r in rows if r["ruler"] not in ("e", "de"))
    assert any(r["ruler"] == "a_prime" and r["nights"] == 2 for r in rows)          # (a') pairs as it is
    if len(nights) == 3:
        alone = [g for g in groups if "ohm-ruler3-night-2026-11-25" in g["nights"]]
        assert len(alone) == 1 and alone[0]["nights"] == ["ohm-ruler3-night-2026-11-25"]
    md = RNS.summary_md(groups, [])
    assert "readout_differs" in md and "(readout_differs)" in md


def test_a_night_without_scores3_is_not_read(tmp_path):
    (tmp_path / "old" / "or").mkdir(parents=True)
    (tmp_path / "old" / "or" / "scores.json").write_text("{}")
    assert "not_read" in RNS.read_night(str(tmp_path / "old"))


# ---- 2026-12-01: analysis D's counting and the pooled d (home instruction 4; workplace Claude's column names) ------
N7 = os.path.join(ROOT, "results", "ohm-ruler7-night-2026-11-30")
N3 = os.path.join(ROOT, "results", "ohm-ruler3-night-2026-11-25")


def test_chi2_of_two_nights_is_the_square_of_the_difference_over_its_error():
    import math as m
    rows = [dict(d=0.03, se=0.01), dict(d=0.0, se=0.02)]          # made-up values
    s = RNS.spread(rows)
    z = 0.03 / m.sqrt(0.01 ** 2 + 0.02 ** 2)
    assert abs(s["chi2"] - z * z) < 1e-12 and s["df"] == 1 and abs(s["ratio"] - z) < 1e-12
    assert abs(s["p"] - m.erfc(z / m.sqrt(2))) < 1e-9
    assert abs(s["d_pooled"] - 0.015) < 1e-12 and abs(s["d_pooled_se"] - m.sqrt(0.01 ** 2 + 0.02 ** 2) / 2) < 1e-12


@pytest.mark.skipif(not (os.path.exists(os.path.join(N5, "or5", "scores5.json")) and
                         os.path.exists(os.path.join(N7, "or7", "scores5.json"))),
                    reason="the 11-27 / 11-30 records are not here")
def test_kingston_two_nights_counts_and_pooled(tmp_path):
    import math as m
    out = tmp_path / "side"
    res = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "ruler_nights_side.py"), N5, N7, "--out", str(out)],
                         capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    groups = RNS.summary([RNS.read_night(N5), RNS.read_night(N7)])
    assert len(groups) == 1 and len(groups[0]["nights"]) == 2 and not groups[0]["readout_differs"]
    c = RNS.counts_line(groups[0]["rows"])
    assert c and c["rows"] > 0 and 0 <= c["beyond"] <= c["rows"] and c["median_ratio"] > 0
    md = (out / "summary.md").read_text(encoding="utf-8")
    assert "every row:" in md and "rows without readout_differs:" in md
    assert RNS.NOISE_ONLY_NOTE in md                                     # home, 2026-12-01: the beside note
    pooled = list(csv.DictReader(open(out / "pooled.csv", encoding="utf-8")))
    assert list(pooled[0]) == ["group", "cell", "ruler", "source", "nights", "d_pooled", "d_pooled_se",
                               "d_pooled_over_se", "night_diff_over_se", "chi2_p", "counted", "readout_differs"]
    # (de) at A0 t = 3 by hand from the two records
    a = json.load(open(os.path.join(N5, "or5", "scores5.json")))["cells"]["A0_t3_L"]["de"]
    b = json.load(open(os.path.join(N7, "or7", "scores5.json")))["cells"]["A0_t3_L"]["de"]
    dp, sp = (a["d"] + b["d"]) / 2, m.sqrt(a["se"] ** 2 + b["se"] ** 2) / 2
    row = [p for p in pooled if (p["cell"], p["ruler"]) == ("A0_t3_L", "de")]
    assert len(row) == 1 and row[0]["nights"] == "2"
    assert row[0]["d_pooled"] == f"{dp:.3f}" and row[0]["d_pooled_se"] == f"{sp:.3f}"
    assert row[0]["d_pooled_over_se"] == f"{dp / sp:.3f}"


@pytest.mark.skipif(not (os.path.exists(os.path.join(N4, "or4", "scores3.json")) and
                         os.path.exists(os.path.join(N3, "or3", "scores3.json"))),
                    reason="the 11-25 / 11-26 records are not here")
def test_11_26_and_11_25_stay_apart():
    groups = RNS.summary([RNS.read_night(N4), RNS.read_night(N3)])
    assert sorted(len(g["nights"]) for g in groups) == [1, 1]
    assert all(RNS.counts_line(g["rows"]) is None for g in groups)        # one night: no counting


def test_three_nights_ratio_is_sd_over_median_se():
    """Home's decision of 2026-12-01: with three nights or more, analysis D's SD (ddof 1) over the median se."""
    import statistics as st
    rows = [dict(d=0.01, se=0.01), dict(d=0.03, se=0.02), dict(d=-0.02, se=0.015)]      # made-up values
    s = RNS.spread(rows)
    assert s["df"] == 2
    assert abs(s["ratio"] - st.stdev([0.01, 0.03, -0.02]) / st.median([0.01, 0.02, 0.015])) < 1e-12


def test_only_the_original_rulers_are_counted():
    """Home's decision of 2026-12-01: the tau and outside versions are shown but not counted."""
    base = dict(d_pooled=0.0, d_pooled_se=0.01, d_pooled_over_se=0.0, chi2=9.0, df=1, p=0.0027, ratio=3.0,
                readout_differs=False)
    rows = [dict(base, ruler=r) for r in ("b", "b_out", "b_tau", "c_tau", "d_tau", "d1_tau")]
    c = RNS.counts_line(rows)
    assert c["rows"] == 1 and c["beyond"] == 1
    assert RNS.counts_line([dict(base, ruler="d_tau")]) is None


@pytest.mark.skipif(not (os.path.exists(os.path.join(N5, "or5", "scores5.json")) and
                         os.path.exists(os.path.join(N7, "or7", "scores5.json"))),
                    reason="the 11-27 / 11-30 records are not here")
def test_pooled_carries_the_unrounded_ratio_and_p(tmp_path):
    """2026-12-01: the ratio and p in pooled.csv are the unrounded ones (A1 t = 1 (e): 1.90 unrounded, 2.00 from the
    3-decimal d and se of rulers.csv)."""
    import math as m
    out = tmp_path / "side"
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "ruler_nights_side.py"), N5, N7, "--out", str(out)],
                   check=True, capture_output=True)
    pooled = {(p["cell"], p["ruler"]): p for p in csv.DictReader(open(out / "pooled.csv", encoding="utf-8"))}
    a = json.load(open(os.path.join(N5, "or5", "scores5.json")))["cells"]["A1_t1_L"]["e"]
    b = json.load(open(os.path.join(N7, "or7", "scores5.json")))["cells"]["A1_t1_L"]["e"]
    z = abs(a["d"] - b["d"]) / m.sqrt(a["se"] ** 2 + b["se"] ** 2)
    row = pooled[("A1_t1_L", "e")]
    assert abs(float(row["night_diff_over_se"]) - z) < 1e-5 and z < 1.96
    assert abs(float(row["chi2_p"]) - m.erfc(z / m.sqrt(2))) < 1e-5
    assert row["counted"] == "yes" and pooled[("A1_t1_L", "d_tau")]["counted"] == "no"
