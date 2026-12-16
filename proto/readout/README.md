# Prototype: the night's readout check as one psf-os-shaped step, low qubits taken out of placement (no device)

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d, item 6 (and item 14 for the
paths it writes). **Prototype, not adopted.** psf-os, `gpu/readout_pre.py`, `tools/avoid_edges_e.py`,
`tools/avoid_edges_v2.py` and the records are not changed; rule (e) keeps its definition
(`avoid_edges_v2.readout_shares`, threshold 0.90, the owner's decision of 2026-12-13). Rules (c) and (e) were written
after data were seen: for placing circuits only, never a word.

`readout.py` gives, in the form a psf-os subcommand would take (`psf-os readout build | score | list | exclude`):
`build` (the two readout circuits, by `readout_pre`), `score` (per-qubit shares and the low qubits), `list` (a scan's
avoid list with reason e added, as `avoid_edges_e.make`, writing only notebook-relative paths or `OUT/<name>`), and
`exclude` (a device record with the low qubits marked failed, so that every placement rule that skips failed qubits
skips them without being told).

## Pass conditions (fixed before the comparison), on the avoid-pays night of 2026-12-14

- **R1** from the readout job `results/avoid-pays-2026-12-14/pre`, the low qubits are 25, 81, 83, 102, 113, 148, and
  every qubit's two shares equal the recorded `pre/readout.json` within 1e-12.
- **R2** from `results/edge-repeat-F-2026-12-12/edges/avoid_edges.json`, its scan and that readout job, the list has
  the recorded 61 edges of `avoid_edges_e.json` with the same reasons and the same `low_qubits_e` per edge, and the
  same `readout_low`; the only fields allowed to differ are the ones naming paths (listed).
- **R3** `gpu/avoid_pays.g_chains` on the night's device record with the prototype's list (reasons a, b, c, e) gives
  the recorded G0, G1, G2.
- **R4** with `exclude` (the low qubits marked failed) and the list's reasons a, b, c only, `g_chains` gives three
  chains holding none of the six low qubits. Listed, no condition: whether they are the recorded G chains.
- **R5** nothing the prototype writes holds an absolute path; tests: a readout folder without its readout1 circuit
  stops with an error; the threshold is a parameter (0.95 gives more low qubits than 0.90 on the same job).
If R1, R2, R3 or R5 fails, the item stops and that is reported.

## Result (run after the conditions above were committed; `compare_avoid_pays_2026-12-16.txt`)

- **R1 PASS**: the six low qubits; 155 qubits judged; every share equals `pre/readout.json` (largest difference 1.1e-16).
- **R2 PASS**: the 61 edges, their reasons and `low_qubits_e`, every edge entry and `readout_low` equal the recorded
  list. Two path fields differ: `readout` (recorded `OUT/pre`, here the notebook path of the recorded job) and
  `source` (recorded: a path outside the notebook, copied from the input list by `tools/avoid_edges_e.py`; here
  `OUT/edges`). This is item 14's point: the prototype writes no machine's path.
- **R3 PASS**: `g_chains` with the prototype's list gives the recorded G0, G1, G2.
- **R4 PASS**: with the low qubits marked failed and reasons a, b, c only, the three chains hold none of the six; on
  this night they are the recorded G chains (beside: none of the six low qubits lay on a G chain's path anyway).
- **R5 PASS**: no absolute path in what the prototype writes; 4 tests pass (`tests_2026-12-16.txt`: a readout folder
  without readout1 stops; 0.95 gives more low qubits than 0.90; paths; the device record is not changed).
- (b) the records: no tool changed, so `reproduce.py` (114 of 114 SAME today, `proto/score-exact/reproduce_2026-12-16.txt`)
  stands for this item too.

Decision for the owner: whether psf-os takes a `readout` step, and whether placement takes the low qubits out by
marking them failed (R4's form) or by the list's reason e (today's form).
