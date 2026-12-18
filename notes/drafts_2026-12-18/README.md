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

## Results (run after the conditions above were committed)

| condition | result | file |
|---|---|---|
| R1 drafts | `wall_repeat.md`: the title (a "DRAFT (not declared)" prefix and "declared [DATE] (the night of 2026-12-17 again, on another day)"), the declaring line (with [DATE] and [COMMIT] to fill in), and the paragraph "Why a second declaration (b)" replaced by "Why a repeat". `avoid_pays_repeat.md`: the title the same way, the declaring lines, the versions (psf-os 0.4.1, psf-verify 0.1.0, qiskit 2.6.x in place of 0.3.3 and 2.5.2), a "Why a repeat" paragraph, and "(the nights' version)" -> "(the 2026-12-14 night's version)" in one check line. Nothing else (`git diff --no-index` against each source). **PASS** | the drafts |
| R2 try-build, 2026-12-17 record | readout job 2 / 2; wall 6 / 6, chain 84..95 (answers 754ec343..., the desk's bytes). Avoid-pays: **with reason e from the 2026-12-17 wall night's readout job the build stops: "only 2 G chains of 12 avoid the listed edges"** (11 qubits below 0.9 that day, 26 edges by (e); 55 and 90, on the 2026-12-14 G0 and G1, are among them; the same stop on the 2026-12-14 record, so the readout rule's qubits cause it, not the record). With the 2026-12-14 night's own list: 18 / 18 PASS, the 2026-12-14 chains. **PASS for the wall; NOT PASS for avoid-pays with that day's readout -> for the owner** | `try_build_2026-12-18.txt` |
| R3 avoid-pays on 0.4.1 | the 2026-12-14 record and list: the same six chains, the same gate hash c6c19343186fcd28... as the night's job (psf-os 0.3.3, qiskit 2.5.2), model D +0.081 both. **PASS** | `r3_avoid_pays_041_2026-12-18.txt` |
| R4 rule 6 | wall: 13 lines, PASS 7, FAIL 0, SKIPPED 6. Avoid-pays: 14 lines, PASS 7, FAIL 0, SKIPPED 7 (`--put` the 2026-12-14 list). **PASS** | `procedure_dry_2026-12-18.txt` |
| R5 seconds | wall 4.8 + 9.1 s (6.8, 11.1; max 30 and 120); avoid-pays 4.8 + 22.0 s (6.8, 24.0; max 30 and 120). **PASS** | the build lines |
| R6 run scripts | both stopped before sending at DECL = 0ef71694 and put the notebook back. A third dry run of the avoid-pays script with the 2026-12-17 readout as the stand-in shows what a night like that does: the main build stops ("only 2 G chains of 12"), nothing more is sent. The beside step (`tools/night_beside.py`) was tried on the recorded nights: the 2026-12-17 wall "chain: 90 (0.894)" and d / exact 0.86 and 0.84 at t = 2 and 3; the 2026-12-14 avoid-pays "W1: 148 (0.600)". **PASS** | `dry_run_scripts_2026-12-18.txt` |

**For the owner (avoid-pays repeat).** The declaration's rules ask for three G chains that avoid every listed edge,
with reason e from the night's own readout job. On 2026-12-14 the readout job marked 6 qubits and three G chains were
found; the 2026-12-17 readout job marked 11 and only two are. If the night's readout looks like 2026-12-17's, the main
build stops after the readout job was sent (4.8 s spent; the main job not sent). The draft keeps the declaration's
form as instructed; whether to run it as is, or to change something before declaring, is the owner's.
