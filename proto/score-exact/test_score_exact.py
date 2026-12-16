"""X5 (python -m pytest proto/score-exact -q)."""
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE)
import edge_scan_exact as E                                 # noqa: E402


def test_two_se_line():
    r = E.row("1-2", 0.02004, 0.01001, 0.5, 0.01)
    assert r["word"] == "FALLS WITH CZ"
    assert (r["d"], r["se"]) == (0.02, 0.01)
    assert E.word_of(r["d"], r["se"]) == "NO FALL SEEN"          # score.json alone gives the other word
    doc = json.loads(json.dumps(r))                            # as read back from score_exact.json
    assert E.word_of(doc["d_exact"], doc["se_exact"]) == doc["word"] == "FALLS WITH CZ"


def test_rows_match_edge_scan_formula():
    vals = [(0.9, 0.8, 0.01, 0.012), (0.85, 0.7, 0.011, 0.013)]
    r = E.edge_from_values("3-4", vals, ([0.8, 0.7], [0.012, 0.013]))
    assert abs(r["d_exact"] - (0.1 + 0.15) / 2) < 1e-15
    assert abs(r["se_exact"] - ((0.01 ** 2 + 0.012 ** 2) + (0.011 ** 2 + 0.013 ** 2)) ** 0.5 / 2) < 1e-15


def test_missing_counts_stop(tmp_path):
    src = os.path.join(ROOT, "results", "edge-repeat-F-2026-12-12", "edges")
    dst = tmp_path / "edges"
    shutil.copytree(src, dst)
    raw = dst / "job" / "raw_counts.json"
    doc = json.load(open(raw))
    doc["rows"] = doc["rows"][1:]                             # one circuit's counts gone
    json.dump(doc, open(raw, "w"))
    with pytest.raises(Exception):
        E.rows_of(str(dst))


def test_never_over_score_json(tmp_path):
    src = os.path.join(ROOT, "results", "edge-repeat-F-2026-12-12", "edges")
    dst = tmp_path / "edges"
    shutil.copytree(src, dst)
    before = open(dst / "score.json", "rb").read()
    import argparse
    E.cmd_write(argparse.Namespace(folder=str(dst)))
    assert open(dst / "score.json", "rb").read() == before
    with pytest.raises(SystemExit):
        E.cmd_write(argparse.Namespace(folder=str(dst)))       # score_exact.json is not written twice
