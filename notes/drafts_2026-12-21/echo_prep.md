# Echo night: try-build on the 2026-12-20 fez record and rule 6 (2026-12-21)

Workplace Claude, 2026-12-21; author The Architect. Home's instruction of 2026-12-21, item 4. Nothing was sent; the
draft `prereg/drafts-2026-12-07/echo_night.md` and the run script `notes/drafts_2026-12-17f/run_echo.sh` are not
changed.

## What was run (OPENBLAS_CORETYPE=Haswell, psf-os 0.4.1 at e617126, qiskit 2.6.2)

- Rule 6: `python tools/procedure_dry.py prereg/drafts-2026-12-07/echo_night.md --fetch-in
  results/qubit-first-2026-12-20/fetch_in --answers <empty file>` (the echo procedure reads no sealed answers file):
  13 lines, PASS 7, FAIL 0, SKIPPED 6 (two fetches, two submit/collect lines, two score lines), NOT REACHED 0.
  `procedure_dry_echo_2026-12-21.txt`.
- The run script, copied out of the notebook, with `DRY_FETCH_IN=results/qubit-first-2026-12-20/fetch_in`,
  `CONFIRM=0`, DECL = this branch's tip at the time (0f7de35b): the kernel read as Haswell; the readout job built and
  checked (155 working qubits of 156, failed [72]; 2 x 4 000 shots, formula 4.8 s, psf-os model 5.2 s; check 2 of 2
  PASS); the main job built and checked on the same record (chain 84..95, depths 1 and 3, 50 x 2 000 shots, formula
  29.5 s, psf-os model 31.8 s; check 50 of 50 PASS); stopped before sending; the notebook back on its branch.
  `echo_dry_build_pre.txt`, `echo_dry_check_pre.txt`, `echo_dry_build.txt`, `echo_dry_check.txt`.
- Seconds for the night: 4.8 + 29.5 = 34.3 s by the formula, 38.3 s with fez's 2 s margin per job.

## Form B is in

The draft's "Device procedure" holds the owner's decision E of 2026-12-17 (the small readout job first, built,
checked, sent, collected and scored; then the second fetch and queue check; then the main job on the first fetch's
record; no main job when the readout job was not collected), and the run script does the same. The readout job is
used for no word and no placement.

## Points to settle before declaring [OWNER]

1. **The chain against the latest readings (beside only).** The placement is the owner's of 2026-12-08 (84..95, the
   2026-12-07 avoid list), and it holds on the 2026-12-20 record (no failed qubit or coupler on it; no chain edge on
   the 12-07, 12-12 or 12-14 lists). But on 2026-12-20's own readout job qubit 87 is below 0.90 (P(0 | |0>) 0.876,
   P(1 | |1>) 0.856), and 2026-12-18's rule-e list holds 89-90 and 90-91 (qubit 90). Keep the chain as decided, or
   re-choose it (a choice made after these readings were seen: for placing only, never a word)?
2. **The SE and one placement.** The reading uses binomial SEs on one chain. After 2026-12-20 (the chains' spread
   larger than the shot SE), the words should say they hold for chain 84..95 on that night only, or the SE needs more
   than one placement. Which?
3. **Readout shares beside.** Should `echo_night.py score` print the chain qubits' shares from the readout job beside
   (no word), as qubit_first's form B does? It does not now.
4. **One line on the kernel in the draft.** The run script exports Haswell (the owner's decision 1 of 2026-12-18);
   the draft's text does not say so yet.
5. Shots 2 000 (29.5 s) as written [OWNER in the draft], and no prediction (none has a record behind it).
