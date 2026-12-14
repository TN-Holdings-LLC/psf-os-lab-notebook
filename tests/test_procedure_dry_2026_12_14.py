"""Rule 6 copies the recorded device folder under the folder each fetch line names (home, 2026-12-14)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import procedure_dry as pd  # noqa: E402


def test_fetch_dir():
    assert pd.fetch_dir("python gpu/daily_fetch.py OUT/fetch_in") == "fetch_in"
    assert pd.fetch_dir("python gpu/daily_fetch.py OUT/fetch_in_main") == "fetch_in_main"
    assert pd.fetch_dir("python gpu/daily_fetch.py OUT/fetch_in ; DEV=x") == "fetch_in"
    assert pd.fetch_dir("python gpu/daily_fetch.py") == "fetch_in"


def test_two_fetches_and_put(tmp_path):
    rec = tmp_path / "rec"
    rec.mkdir()
    (rec / "queue.json").write_text("{}")
    stand = tmp_path / "stand.json"
    stand.write_text("[]")
    pre = tmp_path / "p.md"
    pre.write_text("## Device procedure\n\n```\npython gpu/daily_fetch.py OUT/fetch_in\n"
                   "test -f OUT/fetch_in/queue.json\npython gpu/daily_fetch.py OUT/fetch_in_main\n"
                   "test -f OUT/fetch_in_main/queue.json\ntest -f OUT/list.json\n```\n")
    res = pd.run(str(pre), str(rec), "/dev/null", out_dir=str(tmp_path / "out"), puts=[("list.json", str(stand))])
    assert [r["status"] for r in res] == ["SKIPPED", "PASS", "SKIPPED", "PASS", "PASS"]
    res = pd.run(str(pre), str(rec), "/dev/null", out_dir=str(tmp_path / "out2"))
    assert [r["status"] for r in res][-1] == "FAIL"
