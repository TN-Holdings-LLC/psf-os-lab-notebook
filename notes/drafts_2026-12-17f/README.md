# The echo and demon drafts in form B (workplace, 2026-12-17 f)

Home's instruction of 2026-12-17 f, item 2, on the owner's decision E (2026-12-17 03:25 CET): the echo and demon
nights also run the small readout job first (form B), read beside only. The drafts are
`prereg/drafts-2026-12-07/echo_night.md` and `demon_night.md` (drafts, not declarations). No declared tool and no
record is changed; `gpu/echo_night.py`, `gpu/demon_night.py` and `gpu/readout_pre.py` are used as they are. The order
of the nights: wall B, twirl, G and Q, echo, demon. Device record for the checks: `results/avoid-pays-2026-12-14/fetch_in`.

The pass conditions below were written and committed before the drafts were changed and before anything was run.

## Pass conditions

- **F1, the drafts.** Each draft's device procedure becomes the form B lines of
  `notes/echo_demon_041_2026-12-17/form_B_<night>.md` word for word; a sentence says that the readout job is used for
  no word and no placement, and that the readout shares of the night's qubits are only set beside. Nothing else in the
  drafts' readings, circuits or predictions changes; every changed line is listed in this README.
- **F2, try-build.** On the 2026-12-14 fez record, psf-os 0.4.1 (e617126) and qiskit 2.6.2: the readout job 2 of 2
  PASS, the echo 50 of 50 PASS, the demon 8 of 8 PASS.
- **F3, rule 6.** `tools/procedure_dry.py` on each changed draft: no line FAIL.
- **F4, seconds.** Per job, the charge formula and formula + ibm_fez's margin (2 s), each at or under its builder's
  max_seconds (readout job 30 s, echo and demon 120 s).
- **F5, run scripts.** `run_echo.sh` and `run_demon.sh` in the form of `notes/drafts_2026-12-16/run_wall_B.sh` and
  `notes/drafts_2026-12-17/run_twirl_arrow.sh`, run dry (`DRY_FETCH_IN` = the 2026-12-14 fetch_in, `DECL` = the commit
  that changes the drafts): both jobs built and checked, the script stops before sending, the notebook put back.
- **F6.** `notes/drafts_2026-12-17/before_declaring_at_home.md` gains rows for the echo and demon nights.
