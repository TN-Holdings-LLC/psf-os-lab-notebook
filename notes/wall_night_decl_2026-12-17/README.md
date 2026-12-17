# The wall night (form B): home's checks before declaring, 2026-12-17

- The declaration: `prereg/wall_night_2026-12-17.md`, from `prereg/drafts-2026-12-16/wall_night_B.md` (kept). Changes
  from the draft: the date; "Declared in the commit that adds this file" for [COMMIT]; the [OWNER] mark of the
  prediction closed as "None"; the [OWNER] points section kept as a beside note on the chain (the declared list stays
  the 2026-12-07 one); the A-or-B point removed (the owner chose B); the home PC's answers sha256 (4b3bdf1d...)
  written beside the workplace's (754ec343...). Circuits, shots, reading and device procedure are unchanged.
- `try_build_cloud.txt`: the readout job 2 of 2 and the wall 6 of 6 PASS on the 2026-12-14 ibm_fez record, psf-os
  0.4.1 (e617126), psf-verify 0.1.0, qiskit 2.6.2 (cloud workspace; the answers' sha256 begins 754ec343, as at the
  workplace).
- `procedure_dry.txt`: rule 6 on the declaration: 13 lines, PASS 7, FAIL 0, SKIPPED 6.
- The home PC's own dry run of the run script at the declaring commit comes next (`run_wall_B.sh`, DRY_FETCH_IN).
- 2026-12-17, about 12:01 CET: the run of e922e274 stopped at the fetch (ibm_marrakesh not visible to the account; nothing sent). Declaration b (`prereg/wall_night_2026-12-17b.md`) with `gpu/daily_fetch.py` fixed: `daily_fetch_fix.txt`; rule 6 on it: `procedure_dry_b.txt`.
