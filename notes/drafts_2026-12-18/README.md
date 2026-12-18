# The two repeat nights, drafts (workplace, 2026-12-18)

Home's instruction of 2026-12-18, item 1: the wall night and the avoid-pays night again, on another day, with the
declarations' form unchanged (the owner, 2026-12-17). Drafts `prereg/drafts-2026-12-18/wall_repeat.md` and
`prereg/drafts-2026-12-18/avoid_pays_repeat.md` (not declared). Versions: psf-os 0.4.1 (e617126), psf-verify 0.1.0,
qiskit 2.6.2. No declared tool and no record is changed. The beside lines of the run scripts use a new, undeclared
helper `tools/night_beside.py` (reads only; no word, no placement).

The pass conditions below were written and committed before the drafts were written and before anything was run.

## Pass conditions

- **R1, the drafts' text.** `wall_repeat.md` is `prereg/wall_night_2026-12-17b.md` and `avoid_pays_repeat.md` is
  `prereg/avoid_pays_2026-12-14.md`, changed only in the title's date, the versions and the references to the
  earlier declarations (a first paragraph saying "the same declaration as the night of <date>, on another day"; the
  predictions as they were: none for the wall, AV-1 for avoid-pays). Every changed line is listed here (`git diff
  --no-index` of each against its source).
- **R2, try-build on the 2026-12-17 fez record** (`results/wall-night-2026-12-17/fetch_in`): the readout job, the
  wall (chain 84..95, 6 circuits) and avoid-pays (18 circuits; the list's reason e from the 2026-12-17 wall night's
  own readout job as a stand-in for the night's) each "check ALL PASS".
- **R3, avoid-pays on 0.4.1 and qiskit 2.6.2 against the 2026-12-14 record.** Built from
  `results/avoid-pays-2026-12-14/fetch_in` with that night's own list (`results/avoid-pays-2026-12-14/avoid_edges_e.json`)
  and the declared options: the same six chains as the night's manifest and the same gate hash as the night's
  `pays/job/circuits.qpy` (built then with psf-os 0.3.3 and qiskit 2.5.2). Every difference is listed; none is fixed.
- **R4, rule 6.** `tools/procedure_dry.py` on each draft, with the 2026-12-17 fetch_in: no line FAIL. The wall: 13
  lines, PASS 7, SKIPPED 6 expected. Avoid-pays has one more line that needs the readout job's counts
  (`tools/avoid_edges_e.py score`), so its expected count is PASS 7, SKIPPED 7, with a stand-in list given by `--put`
  (as on 2026-12-14).
- **R5, seconds** with fez's margin (2 s): the wall 4.8 + 9.1 s (6.8, 11.1); avoid-pays 4.8 + 22.0 s (6.8, 24.0).
- **R6, run scripts.** `run_wall_repeat.sh` and `run_avoid_pays_repeat.sh`, in the form of the 2026-12-17 night's
  scripts, with a beside step after the score: the chain qubits below 0.9 in the readout job (the wall: 84..95;
  avoid-pays: the six G and W chains), for the wall the device d over the exact d per t, and a line
  `machine: $NIGHT_MACHINE` (`unknown` when empty) in `versions.txt`. Run dry at the commit that adds the drafts:
  both jobs built and checked, stopped before sending, the notebook put back.
