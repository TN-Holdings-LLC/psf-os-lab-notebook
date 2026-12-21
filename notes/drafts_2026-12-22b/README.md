# Drafts of 2026-12-22b: the detection night made ready to declare (pass conditions, before the runs)

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22b (the owner's decision 1 of the
same morning: the sites are drawn on the night by seed 20261221 from the night's record, as drafted; the declaration
adds the sites and the 34 circuits' sha256 drawn from the 2026-12-21 record "as they come out if the record is the
same", and one sentence: if the night's sites differ, the night's draw holds and the difference is written into the
record). Committed before the runs below; not moved afterwards.

Pass conditions:

C1. `prereg/drafts-2026-12-22/detect_night.md` differs from `prereg/drafts-2026-12-21/detect_night.md` only by the
    added section of decision 1, its header line, and the procedure heading's rule-6 note (checked by a diff, written
    into the outcome).
C2. Rule 6 on the new draft with `results/echo-night-2026-12-21/fetch_in`: no line FAIL.
C3. The try-build on the same record: check ALL PASS; the sites and all 34 circuits' sha256 equal the lists written
    into the draft (`prereg/drafts-2026-12-22/detect_night_expected.json`).
C4. The run script `notes/drafts_2026-12-22/run_detect.sh`, dry run on the same record: kernel Haswell, both checks
    ALL PASS, the comparison with the expected lists printed (same), stopped before sending.

## Outcome (added after the runs)

- C1 PASS: `diff` of the two drafts shows only the header line (2026-12-21 to 2026-12-22), the two added lines of the
  revision note, section 3b, and the procedure heading's rule-6 note.
- C2 PASS: rule 6, 13 lines, PASS 7, FAIL 0, SKIPPED 6, NOT REACHED 0 (`procedure_dry_detect22.txt`).
- C3 PASS: check ALL PASS; `tools/compare_detect_plan.py`: seed, edges, rotation, delay, r, theta, delay_dt, k and
  shots the same; 34 of 34 sha256 the same; SAME AS THE DECLARATION'S LISTS (`compare_try_build.txt`).
- C4 PASS: kernel Haswell; readout job and main job checks ALL PASS; the comparison printed SAME AS THE
  DECLARATION'S LISTS; stopped before sending; the notebook back on its branch (`dry_run_summary.txt`).
