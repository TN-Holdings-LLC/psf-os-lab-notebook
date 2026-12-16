# Prototype: a cost model with two parts, a decay and a coherent turn (no device)

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d, item 5. **Prototype, not
adopted.** No record, declaration or declared tool changes. The model's numbers are beside any word, never a word.

The model used today (`newq_common.model_p`): P = L x P_exact + (1 - L) / 2^n, L = r^(2 x CZ). It sees only the CZ
count, so it gives F and B of question 3 the same number. The two-part model keeps the decay and replaces P_exact by
P_coh(eps), the exact return when a Z turn eps sits on both qubits right after every CZ (the reading that reproduced
the reference in `notes/coherent_cz_2026-12-17/`):

- **C** (one part): P = L x P_exact + (1 - L) / 2^n; parameter r.
- **T** (two parts): P = L x P_coh(eps) + (1 - L) / 2^n; parameters r and eps.

## Which nights fit and which are predicted (fixed before any fit)

- **Fit**: the arrow night of 2026-12-09 (question 3), its 12 circuits (places A and B, s = 1, 2, 4, F and B),
  P(all 0) and its SE from `results/arrow-night-2026-12-09/arrow/score.json`.
- **Predicted**: the return night of 2026-12-10 (question 1), its 15 circuits that evolve (starts 0101..., 1010...,
  00...0; s = 1, 2, 4, 6, 8; the readout circuits left out), P and SE from `results/return-night-2026-12-10/ret/score.json`.
  Same device, the next day; its chain is the arrow night's place A.
- The circuits are rebuilt by the declared tools (`arrow_night.pair`, `return_night.logical`) on a 12-qubit chain
  0..11 and compiled by `hyp_common.to_device`, as in `notes/coherent_cz_2026-12-17/`.
- Fit: weighted least squares (weights 1 / SE^2) on a fixed grid: r from 0.9900 to 1.0000 in steps of 0.0001, eps from
  0 to 0.200 in steps of 0.005 (T); the same r grid with eps = 0 (C). Neither model holds readout; both share that.

## Pass conditions

- **K1** with eps = 0 the rebuilt circuits give the recorded P_exact (return night) and 1 (arrow night, noise free)
  within 1e-9.
- **K2** both fits land inside their grids (not on an edge); the fitted values are printed.
- Listed, no condition: on the predicted night, chi-square (sum of ((P - model) / SE)^2), the mean of P - model and its
  root mean square, for C and for T; the same on the fit night; per circuit, P, C and T.
If K1 fails, the item stops and that is reported. If a fit lands on a grid edge, that is reported and the grid is not
moved afterwards.
