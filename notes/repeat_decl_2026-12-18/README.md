# The two repeat nights: home's checks before declaring, 2026-12-18

- `prereg/avoid_pays_2026-12-18.md` from `prereg/drafts-2026-12-18/avoid_pays_repeat.md`, and
  `prereg/wall_night_2026-12-18.md` from `prereg/drafts-2026-12-18/wall_repeat.md` (both kept). Changes from the drafts:
  the "DRAFT (not declared): " prefix taken out of the title, "[DATE]" -> 2026-12-18, "on [DATE] at notebook commit
  [COMMIT]" -> "on 2026-12-18 in the notebook commit that adds this file". Nothing else.
- The owner's decision of 2026-12-18 01:31 CET: avoid-pays is run as declared and first; if its main build stops
  ("only 2 G chains of 12") after the readout job, that is recorded. Run scripts:
  `notes/drafts_2026-12-18/run_avoid_pays_repeat.sh`, `notes/drafts_2026-12-18/run_wall_repeat.sh` (both export
  OPENBLAS_CORETYPE=Haswell and check the kernel; home passes NIGHT_MACHINE=home).
- Rule 6 with the 2026-12-17 fez record (cloud workspace, psf-os 0.4.1, qiskit 2.6.2, OPENBLAS_CORETYPE=Haswell):
  the wall 13 lines, PASS 7, FAIL 0, SKIPPED 6 (`procedure_dry_wall.txt`); avoid-pays 14 lines, PASS 7, FAIL 0,
  SKIPPED 7 with the 2026-12-14 list put in as the stand-in (`procedure_dry_avoid_pays.txt`).
