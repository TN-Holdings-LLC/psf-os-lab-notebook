# Drafts of 2026-12-21c: the owner's 13 decisions written in (echo night, detection night)

Workplace Claude, 2026-12-21; author The Architect. Home's instruction of 2026-12-21c. Written and committed before
any build or dry run of this round; the conditions are not moved afterwards, and a harness fix is reported as such.

## Echo night (item 1)

- `prereg/drafts-2026-12-21/echo_night.md`: the 2026-12-07 draft (kept) with the owner's decisions 10 to 13 of
  2026-12-21 and no open marks.
- `tools/beside_shares.py` (new, undeclared; `tools/night_beside.py` not changed): the chain qubits' readout shares
  from the small readout job, beside, no word.
- `notes/drafts_2026-12-21c/run_echo.sh`: the 2026-12-17f run script with the beside step after the score; in a dry
  run, after both builds and checks, made-up readout counts (`readout_pre.py fake`, never a result) are scored and the
  beside step is run on them, so that the line is seen to come out.

Pass conditions:

E1. Rule 6 (`tools/procedure_dry.py` on the new draft, the 2026-12-20 fez record, the beside line's input put in place
    with `--put pre/readout.json=...` from made-up counts): no line FAIL.
E2. The run script's dry run on the same record: the kernel read as Haswell, both checks ALL PASS, the beside line
    printed with all 12 chain qubits' shares, stopped before sending, the notebook back on its branch.
E3. The main job's circuits are the same as those of the 2026-12-21 (morning) dry run: the same chain 84..95, 50
    circuits, the same `answers.sha256`.

## Detection night (item 2)

- The draft and `gpu/detect_night.py` get decisions 1 to 6 (the night after echo, before demon; plants and seed as
  drafted; 4 000 shots; location line 0.5; predictions as drafted, marked as guesses; reason a alone beside, no word).
- A run script draft in form B (the small readout job first) with the Haswell block, the machine line and a beside
  step (the planted sites' readout shares).

Pass conditions:

D1. `detect_night.py build` on the 2026-12-20 fez record: check ALL PASS; the plan (sites) the same as on 2026-12-21
    (morning), `notes/drafts_2026-12-21/sim/build_default_plan.json`.
D2. `detect_night.py score` on one of the morning's made-up count sets (scenario default, noise seed 1, re-made by
    `sim_detect.py`) gives the same three kinds' numbers and words as `notes/drafts_2026-12-21/sim/default_1_score.txt`,
    plus the new beside line for reason a alone.
D3. Rule 6 on the detection draft: no line FAIL.
D4. The run script's dry run: kernel Haswell, both checks ALL PASS, the beside line printed, stopped before sending.

## Outcome, echo night (added after the runs)

- E1 PASS after one harness fix: the first rule-6 run, with `--put pre/readout.json=...`, stopped at `readout_pre.py
  build` (`OUT/pre exists`): procedure_dry puts its stand-ins in place before the lines run. The beside line was then
  moved out of the procedure's block into the text after it (as the 2026-12-18 drafts name `tools/night_beside.py`),
  and rule 6 was run without `--put`: 13 lines, PASS 7, FAIL 0, SKIPPED 6, NOT REACHED 0 (`procedure_dry_echo.txt`).
- E2 PASS: kernel Haswell; readout job 155 qubits, check 2 of 2 PASS; main job chain 84..95, 50 x 2 000 shots,
  29.5 s, check 50 of 50 PASS; the beside line printed with all 12 chain qubits (from made-up counts, never a result:
  `echo_dry_beside.txt`); stopped before sending; the notebook back on its branch.
- E3 PASS: `answers.sha256` 07d71e5c... is the same as in the morning's dry run.
- Seconds: 4.8 + 29.5 = 34.3 s by the formula, 38.3 s with fez's 2 s margin per job.
