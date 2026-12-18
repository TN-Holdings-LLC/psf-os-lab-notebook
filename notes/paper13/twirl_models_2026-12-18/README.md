# Explanation (i) under the twirl, beside explanation (ii) (workplace, 2026-12-18; a computation, not a measurement)

Home's instruction of 2026-12-18 d, item 1, on the owner's decision of 2026-12-18 01:47 CET (paper 13 takes the twirl
night of 2026-12-17). Explanation (i) is the step-wise model of `notes/arrow_night_2026-12-09/model_check_density.py`
(6 qubits, density matrix: the declared symmetric TFIM step, J = h = 0.25; after every Trotter step a fixed Z turn
eps on every qubit and amplitude damping g; the values of figure 5: g = 0.02, eps = +0.1 and -0.1). Explanation (ii)
is the CZ-wise turn of `notes/coherent_cz_2026-12-17/` (12 qubits; exact twirled D at s = 2: -0.002883 at 0.05,
-0.009349 at 0.1).

The model of (i) writes each bond's ZZ phase as one operator, with no CZ in it. To twirl it as the night did, the step
is written with explicit CZ gates (per bond exp(-i a ZZ) = CNOT RZ(2a) CNOT, CNOT = H CZ H, two CZ per bond), the
errors left where (i) puts them (after each step), and a Pauli pair put before every CZ with its image after
(`gpu/twirl_arrow.after_pauli`, the night's rule).

The conditions below were written and committed before the computation was run.

## Conditions

- **M1.** With no Pauli, the explicit-CZ circuits give the model's D again: relaxation alone and the Z turn alone 0;
  relaxation with the turn +0.0023 at s = 2 and +0.0305 at s = 4, the opposite with the turn reversed (to 1e-4, as
  `model_check_out.txt` prints them).
- **M2.** The twirled D of (i) at s = 1, 2, 4 for both signs of the turn: over 200 random twirls (seed 20261218) the
  mean, its SE, and the largest distance of one twirl's D from the plain D. The exact mean over all twirls is written
  too if it can be had (or why the random mean stands for it). Nothing in this folder is a pass or fail of the model;
  the numbers are set beside the device's and (ii)'s.

## Results (after the conditions above were committed)

- **M1 PASS.** With no Pauli, the explicit-CZ circuits give the model's D: relaxation alone and the turn alone 0;
  with both +0.0023 (s = 2) and +0.0305 (s = 4), the opposite with the turn reversed (`model_i_twirl_2026-12-18.txt`).
- **M2.** Over 200 random twirls every twirled D equals the plain D (largest distance 0 to the printed digits; the
  SE 0): (i)'s twirled D is +0.0023 at s = 2 and +0.0305 at s = 4 (and the opposite with the turn reversed), the
  same as its plain D. Why exactly: each Pauli pair sits next to its CZ with no error between them, so
  p' CZ p = +-CZ and the twirled circuit is the plain one up to a global phase; (i)'s errors sit after the step, where
  the twirl does not reach. So the exact mean over all twirls is the plain D. A check that the Paulis act: dropping
  the image after the CZ moves D (from +0.0023 to +0.00006 for one draw at s = 2).
- Beside, (ii) at s = 2 (12 qubits): plain -0.077465, twirled -0.002883 (turn 0.05); plain -0.112768, twirled
  -0.009349 (turn 0.1).
- Read as numbers only (computations, not measurements): under (i) the twirl leaves D where it was, and (i)'s D at
  s = 2 is +0.0023 or -0.0023 for these sizes; under (ii) the twirl takes away about 0.96 (0.05) and 0.92 (0.1) of D.
