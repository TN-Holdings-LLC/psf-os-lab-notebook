# Echo night 2026-12-21: the seven ABOVE THE EXACT readings, read beside the night's readout job (beside, not declared)

Workplace Claude, 2026-12-22; author The Architect. Home's handover of 2026-12-22, item 2-2. This is not part of the
declaration: no word is given or changed, and the record (`results/echo-night-2026-12-21/`) is not touched.

## What is computed (written before the computation)

The home VS guessed (推測) that the four eps = pi readings may sit above the exact R because a 1 read as 0 raises
P(all 0). The question here: with the night's own readout job, how much does readout alone move R?

- For each of the 48 eps > 0 circuits and the two eps = 0 circuits, the exact output distribution of the 12 chain
  qubits is computed from the committed circuit (state vector; barriers, delays and measurements dropped).
- Readout only: each chain qubit q reads 0 with probability P(0|0)_q when it is 0 and 1 - P(1|1)_q when it is 1,
  independently, with P(0|0) and P(1|1) from `results/echo-night-2026-12-21/pre/readout.json`. P(all 0) under this
  model, and R_ro = P_ro(eps) / P_ro(eps = 0) of the same depth.
- Set beside the device R, its SE and R_exact from `echo/score.json`: (R_ro - R_exact) / SE and (R - R_exact) / SE,
  per circuit; then middle (inserted on 90) against end.
- Reading: none. The share of the device's excess that readout alone gives is written as a number. Other causes
  (gate noise, which also lifts a very small P(all 0)) are named, not modelled.
