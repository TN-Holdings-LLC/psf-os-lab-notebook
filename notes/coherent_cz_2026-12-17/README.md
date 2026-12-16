# Question 3's D explained by a coherent Z turn on every CZ: the reference computation reproduced (no device)

Workplace Claude, 2026-12-16 (folder dated 2026-12-17 as home's instruction names it); author The Architect. Home's
instruction of 2026-12-16c, item 4-1. The reference is a short computation the owner pasted at home on 2026-12-16
(who made it and its code are not at hand): on question 3's circuits (the arrow night of 2026-12-09, F = U then
U-dagger, B = U-dagger then U, 12-qubit transverse-field Ising chain, J = h = 0.25, s = 1, 2, 4), a fixed Z turn on
every CZ, without relaxation, gives D = P_F(all 0) - P_B(all 0) below 0, largest at s = 2.

The reference does not say where the turn sits. Three readings are tried, all fixed here before any number is
computed; nothing else is varied:
- **both**: rz(eps) on both qubits of every CZ, right after it;
- **first**: rz(eps) on the first qubit of every CZ (as the CZ is written in the compiled circuit);
- **second**: rz(eps) on the second qubit.

Circuits: `gpu/arrow_night.pair` on a 12-qubit chain 0..11 (the declared tool, unchanged), measures and barriers left
out, then `gpu/hyp_common.to_device` (the tool's own basis translation: each rzz becomes 2 CZ). Exact state vectors.

## The reference's numbers (to be met)

| error (no relaxation) | D s = 1 | D s = 2 | D s = 4 |
|---|---|---|---|
| Z turn 0.05 on every CZ | -0.021 | -0.077 | -0.019 |
| same, sign reversed (-0.05) | -0.021 | -0.077 | -0.019 |
| Z turn 0.1 on every CZ | -0.056 | -0.113 | -0.001 |

Also: at 0.1 the return is F 0.27 and B 0.39; twirled (a random Pauli pair before every CZ and its image after),
D goes from -0.077 to -0.001 (error about 0.015) and both returns go to about 0.77; and the device rows A (-0.030,
-0.099, -0.085) and B (-0.070, -0.199, -0.148).

## Pass conditions (fixed before computing)

- **C1** a reading reproduces the reference when all nine D values of the table are met within 0.002.
- **C2** for that reading at 0.1 (s = 2, the reference does not say which s; s = 2 is assumed and the other s are shown):
  F and B within 0.01 of 0.27 and 0.39.
- **C3** twirled (200 random twirls per circuit, the same twirls for F and B; seed 1217): the twirled D at 0.05, s = 2
  within 2 SE of 0 (SE over the 200 twirls), and at 0.1 both returns within 0.03 of 0.77.
- **C4** the device rows: the record `results/arrow-night-2026-12-09/arrow/score.json` gives the reference's six D
  values within 0.0006 (they are rounded to three places).
If no reading meets C1, that is the result and it is reported as it is; no fourth reading is added afterwards.
