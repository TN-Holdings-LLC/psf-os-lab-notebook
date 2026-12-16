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

## Result (run after the conditions above were committed; `out_2026-12-16.txt`, `out_2026-12-16.json`)

- The simulator gives qiskit's Statevector again (largest difference 3.1e-15); without error D is 0 (below 2e-15).
  CZ per circuit: 44, 88, 176 at s = 1, 2, 4, the same in F and B.
- **C1: the reading "both" (rz(eps) on both qubits right after every CZ) meets all nine numbers** (0.05: -0.0206,
  -0.0775, -0.0193; -0.05: the same; 0.1: -0.0558, -0.1128, -0.0010). "first" gives D = 0 at every s; "second"
  gives about a third of the reference (0.05, s = 2: -0.0291). Both fail C1.
- **C2 PASS**: at 0.1, s = 2, F 0.274 and B 0.386 (s = 1: 0.684, 0.740; s = 4: 0.042, 0.043).
- **C3 FAIL** as written: twirled, at 0.05 s = 2, D is -0.0050 with SE 0.0015 over the 200 twirls, so not within
  2 SE of 0; at 0.1 s = 2 the returns are F 0.773 and B 0.784 (met). The twirl takes D from -0.0775 to -0.0050, about
  a fifteenth; the reference's "-0.001 (error about 0.015)" covers -0.0050, but the condition fixed here was 2 SE of
  this computation's own spread. Not changed afterwards. Beside: a twirled Z turn acts as a random Z flip with
  probability sin^2(eps / 2) on each qubit after each CZ; whether such a random error alone can leave a small D is
  not computed here (guess, not measured).
- **C4 PASS**: the record gives the reference's device rows (A -0.030, -0.09875, -0.0845; B -0.06975, -0.199, -0.148;
  -0.0845 is written -0.085 in the reference).

What this does and does not say: the reference's numbers come out of question 3's own circuits with a fixed Z turn on
both qubits of every CZ, and twirling removes most of that D. It does not say the device has such a turn; it is one
candidate, as the reference itself says (s = 4's size does not fit: the model gives -0.019 and -0.001, the device
-0.085 and -0.148).

## The second hand (2026-12-17c, the workplace VS; `notes/workplace_vs_2026-12-17c/`)

Every number above was given again with the VS's own code. On C3's open beside sentence: the VS computed the exact
mean over all twirls (a density matrix with a random Z flip after each CZ, the twirl's average): D = -2.88e-3 at 0.05
and -9.35e-3 at 0.1 (s = 2). So a twirled turn does leave a small D; C3's failure as written came from that, not from
an error in this computation. (The "reference" above was the VS's own computation of 2026-12-16, so this file is the
second hand to it.)

## The exact twirled D in the notebook (2026-12-17 d): condition, written before computing

Home's instruction of 2026-12-17d, item 1 (the owner's decision 1: the twirl night's "with twirl" band becomes the
exact values). `exact_twirl.py` (new): averaged over every Pauli pair, the twirled turn rz(eps) x rz(eps) after a CZ
is the channel rho -> c^4 rho + c^2 s^2 (Z_a rho Z_a + Z_b rho Z_b) + s^4 Z_a Z_b rho Z_a Z_b with c = cos(eps / 2),
s = sin(eps / 2) (rz(eps) = c I - i s Z; a Pauli twirl keeps the squared weights of the Pauli parts). A 12-qubit
density matrix runs question 3's s = 2 circuits (the same compiled circuits as `coherent_cz.py`) with that channel
after every CZ.

- **X1**: D at eps 0.05 and 0.1 equals the second hand's exact values (-2.88e-3 and -9.35e-3, as printed, to their
  last digit), and the mean of `coherent_cz.py`'s 200 twirls lies within 2 of its SEs of it.
- **X2**: with eps = 0 the density matrix gives P(all 0) = 1 for F and B within 1e-9.
If X1 or X2 fails, the band is not changed and that is reported.

### Result (run after the condition above was committed; `exact_twirl_2026-12-17.txt`, `.json`)

**X1 and X2 PASS.** Exact twirled D at s = 2: **-0.002883** at 0.05 (P_F 0.937561, P_B 0.940444) and **-0.009349** at
0.1 (P_F 0.774350, P_B 0.783699), the second hand's -2.88e-3 and -9.35e-3; the 200 twirls of `coherent_cz.py` lie
within 2 SE of both. The plain D (exact state vector, as before): -0.077465 and -0.112768. Each qubit's run of
one-qubit gates between CZs is multiplied into one matrix before the density matrix runs (only a faster order of the
same products; checked against the gate-by-gate state vector, overlap within 3e-14). About 10 minutes here.
