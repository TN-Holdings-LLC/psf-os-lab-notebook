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
