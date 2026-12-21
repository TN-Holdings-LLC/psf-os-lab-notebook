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

## What came out (added after the computation; `readout_only.py`, output `readout_only.txt`)

Run with psf-os 0.4.1's environment (qiskit 2.6.2, numpy 2.5.5, OPENBLAS_CORETYPE=Haswell). The script asserts that
its exact R equals the record's R_exact for every circuit (it does). One harness fix: the record keeps the circuits
as `.qpy.gz`, so the script opens the gzipped file when the plain one is absent.

- **eps = pi (the four the home VS named):** readout alone lifts R above R_exact by 1.13, 1.85, 0.85 and 0.52 SE
  (t1 rx, t1 rz, t3 rx, t3 rz), against the device's 2.37, 2.70, 2.56 and 3.93 SE. Readout alone gives 0.48, 0.68,
  0.33 and 0.13 of the device's excess. So readout carries part of it, about half or less, and less at depth 3.
- **The other three ABOVE (t1, rz, middle, eps = pi/16, pi/4, pi/2):** readout alone moves R by 0.00 to 0.17 SE; the
  device sits 2.4 to 2.5 SE above. Readout does not carry these.
- **By place:** the 24 end insertions FOLLOW with a mean of +0.40 SE (readout alone +0.09); the 17 middle FOLLOWS have
  a mean of 0.00 SE (readout alone +0.04).
- **A pattern, beside:** at depth 1, the rz insertions on qubit 90 sit at or above the exact R at every eps (pi/32
  +0.15, pi/16 +2.50, pi/8 +1.11, pi/4 +2.36, pi/2 +2.46, pi +2.70 SE); at depth 3 they do not (-1.05 to +0.38 SE,
  except pi +3.93). 推測（測っていない）: a small coherent Z-type error on or next to qubit 90 that an rz of the inserted sign
  partly undoes at depth 1 would give such a pattern; nothing here tests it.
- The readout job put all 12 chain qubits at or above 0.90 (lowest 87: P(1|1) 0.905); qubit 90 reads 0.999 / 0.995.

No word is changed; the declaration's reading stands as recorded.
