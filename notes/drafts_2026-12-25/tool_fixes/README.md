# Tool fixes after the demon night (2026-12-25), one at a time

Workplace Claude, 2026-12-25; author The Architect. Home's handover of 2026-12-25, task 1, the owner's decisions of
2026-12-24 (order and way (a)); the changes and checks are those of `notes/drafts_2026-12-24/tool_fixes_after_demon.md`.
Each fix is its own commit. These conditions are committed before any fix. If any check finds one changed output, the
work stops there and the case goes to [OWNER].

Environment: the workspace was rebuilt on 2026-12-25 (full notebook bundle 9519aefa plus the day bundles since, psf-os
0.4.1 at e617126, psf-verify 0.1.1 at d535869); Python 3.12, numpy 2.5.5, qiskit 2.6.2, qiskit-aer 0.18.4 (the demon
night's versions.txt), `OPENBLAS_CORETYPE=Haswell`. Every before/after comparison is made in this one environment.

## Pass conditions

F0. Before any change: `python reproduce.py` run and its lines kept (`reproduce_before.txt`); the counts written.
F1. Fix 1, `gpu/hyp_common.py` couplers undirected, by `notes/drafts_2026-12-23/hyp_common_undirected.patch` applied
    unchanged:
    (a) the builds echo, wall, demon (old placement), q90 and demon (rule placement), before and after, on the
        2026-12-22 record (as drafted) and on the newest fez record (2026-12-24 demon night, `fetch_in`): no file
        under `check.json`, `answers.json`, `placement.json` or `runs/` differs by a byte;
    (b) `hyp_common_reversed_check.py` on a made-up record with one coupler written reversed: PASS before the fix is
        not required; the fixed tool passes and the old one does not (as on 2026-12-23);
    (c) `python reproduce.py`: every line as in F0 (same count of SAME, no new DIFFERENT or FAILED).
F2. Fix 2, `gpu/edge_scan.py` score writes `score_raw.json` beside an unchanged `score.json`:
    (a) every committed edge scan (every committed `score.json` holding "falls") rescored on a copy: `score.json` and
        `score.txt` byte-identical to the committed ones, and `score_raw.json` written, for each;
    (b) `python reproduce.py` as in F0.
F3. Fix 3, `tools/avoid_edges.py` ranks reason b by `d_raw` when `score_raw.json` exists:
    (a) the three committed avoid lists (12-07, 12-09 kingston, 12-12) rebuilt from their committed folders (no
        `score_raw.json`): equal to the committed lists, the "source" key left out;
    (b) beside, no condition: with a `score_raw.json` made on a copy, how many edges change sides at the line;
    (c) `python reproduce.py` as in F0.
F4. Fix 4, the logical circuits kept in `OUT/logical/` (never in `runs/`):
    (a) on the newest fez record, each build that goes through `hyp_common.write_records` and `ffxx91.py`, before and
        after: every file under `runs/`, `job/` (the manifest's "written" time apart), `answers.json` and
        `check.json` byte-identical; only `logical/` is new, with a `SHA256SUMS` that matches its files;
    (b) `python reproduce.py` as in F0.

## Outcome (added after the runs)

- F0: `reproduce.py` before any change (at e09d4ad9 plus this README): 136 of 136 SAME (`reproduce_before.txt`).
- F1 PASS, with one wrong sentence in the condition: (a) builds on the 12-22 and 12-24 records, the parent commit's
  `gpu/` against the fixed one: 193 files each, 0 differ (`f1_builds.txt`; a first comparison was rerun because its
  "before" copy had been taken after the fix); (b) the condition says "the fixed tool passes and the old one does not
  (as on 2026-12-23)", but on 2026-12-23 it was the other way, and so it is today: on the made-up record with the
  failed coupler [32, 33] written [33, 32], the old check lets a CZ on 32-33 through (PASS) and the fixed one refuses it
  (FAIL [(32, 33)]); on the real record both refuse (`f1_reversed.txt`). The condition is not moved; the sentence was
  written the wrong way round, the outcome is the 2026-12-23 one. (c) `reproduce.py` at e6a9242e: 136 of 136 SAME, the
  same lines as F0.
- F2 PASS: the 5 committed scans rescore with `score.json` and `score.txt` byte for byte the same and a `score_raw.json`
  each (`f2_rescore.txt`; its values rounded to 4 decimals equal `score.json`'s d and se); `reproduce.py` at 6b482182:
  136 of 136 SAME.
- F3 PASS: the three lists rebuild the same ("source" apart); beside, with `score_raw.json` on copies, no edge changes
  sides at the line in any of the three (`f3_check.txt`); `reproduce.py` at 6524bf1a: 136 of 136 SAME.
- F4 PASS: seven builds on the 12-24 record before and after: 253 files the same, 103 new files, all under
  `logical/`, every `SHA256SUMS` line matching (`f4_builds.txt`; a first run showed `vt/report.json` differing only by
  the output folder's name that psf-os writes into it, so both builds were then made in one folder and moved);
  `reproduce.py` at 0fcccdd9: 136 of 136 SAME.
- No output changed; the work did not stop.
