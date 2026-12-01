"""Every tracked .py file is LF (home's decision, 2026-12-01). The files that were CRLF on 2026-12-01 are listed
below and left as they are: several are declared tools or records, which are never changed. The list may only
shrink: a listed file may be turned to LF (then drop it from the list), and no new file may be CRLF.
Author The Architect. `.vscode/settings.json` sets "files.eol": "\n" for the editors.
"""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CRLF_FROZEN_2026_12_01 = {
    "gpu/ledger_replay.py",
    "gpu/likely_park_night.py",
    "gpu/qpe_long_parked_night.py",
    "gpu/qpe_parked_night.py",
    "gpu/rus_fence_night.py",
    "gpu/weekend_shared_night.py",
    "notes/boundary_2026-11-12/boundary.py",
    "notes/boundary_2026-11-13/boundary.py",
    "notes/calib_compare_2026-11-26/cc_report.py",
    "notes/evacuate_2026-11-21/dry.py",
    "notes/heis_cz_2026-11-08/bridge_min.py",
    "notes/heis_cz_2026-11-08/ladder_bfs.py",
    "notes/heis_cz_2026-11-08/ladder_bits.py",
    "notes/hubbard_2026-11-11/hub2d_count.py",
    "notes/hubbard_2026-11-12/hub2d_mappings.py",
    "notes/isingL_analysis_2026-11-10/ckit/expsim.py",
    "notes/isingL_analysis_2026-11-10/scripts/ising_line_bal.py",
    "notes/kaizen_2026-11-08/E/kit/expsim2.py",
    "notes/kaizen_2026-11-08/F/f_pick.py",
    "notes/kingston_fix_2026-11-08/kingston_kaizen_2026-11-08/dkit/expsim3.py",
    "notes/likely_park_2026-11-22/forms.py",
    "notes/ohm_ruler_2026-11-24/vs1/scripts/vs_dry_noise.py",
    "notes/ohm_ruler_2026-11-24/vs1/scripts/vs_ruler_check.py",
    "notes/ohm_ruler_2026-11-24/vs1/scripts/vs_ruler_table.py",
    "notes/os_loop_2026-11-19/vs/vs_scenarios.py",
    "notes/pershot_2026-11-16/mode_margin.py",
    "notes/quirk_ledger_2026-11-13/ledger.py",
    "notes/quirk_rank_2026-11-13/effect.py",
    "notes/seats_2026-11-18/broadcasts.py",
    "notes/seats_2026-11-18/test_seats.py",
    "notes/simproto_2026-11-08/compare.py",
    "notes/simproto_2026-11-08/expsim.py",
    "notes/two_mirrors_2026-11-08/mirror2_2026-11-08/kit/expsim3.py",
    "notes/verify_2026-11-20/paired_indep.py",
    "notes/verify_2026-11-21/parked_indep.py",
}


def tracked_py():
    out = subprocess.run(["git", "-C", ROOT, "ls-files", "*.py"], capture_output=True, text=True, check=True)
    return [p for p in out.stdout.splitlines() if p]


def has_cr(path):
    with open(os.path.join(ROOT, path), "rb") as f:
        return b"\r" in f.read()


def test_new_python_files_are_lf():
    bad = [p for p in tracked_py() if p not in CRLF_FROZEN_2026_12_01 and has_cr(p)]
    assert not bad, "CRLF in: " + ", ".join(bad)


def test_the_frozen_list_names_only_tracked_files():
    tracked = set(tracked_py())
    assert CRLF_FROZEN_2026_12_01 <= tracked, sorted(CRLF_FROZEN_2026_12_01 - tracked)


def test_editor_setting_is_lf():
    import json
    s = json.load(open(os.path.join(ROOT, ".vscode", "settings.json"), encoding="utf-8"))
    assert s.get("files.eol") == "\n"
