# Paper 12: the fifth night's slots, filled; the sixth and seventh nights' slots (workplace, 2026-11-30)

## The fifth night (11-27, ibm_kingston), filled from `results/ohm-ruler5-night-2026-11-27`

Each value is in `numbers.md` (rows `or5-*`, `or51`, `pred5`, `cost5`), checked by `numbers_check.py --calib-ref HEAD`.

| slot | section | value | record |
|---|---|---|---|
| raw window | 3.1, figure 1 | all 18 raw cells READ; W excess +0.130 to +0.224 at t >= 3 | README raw table |
| rulers' words | 3.2, table 1 | (de) 5 of 6 at t >= 3 (DIFFERS at A0 t = 3), (a') 3 of 6 (the three at t = 4), (e) 0 of 6 (beside); no qubit left out at tau 0.3, so (a') was (a) | README judged rulers table |
| readout's half | 3.3, figure 2 | (de)'s \|d\| below (d)'s in 4 of 6 at t >= 3 | README, or5/scores5.json |
| residual at t = 3 | 3.4, figure 3 | (a), (c), (d), (a'), (e) positive in every arm; (de) +0.023 / -0.004 / +0.003; (b) +0.042 / -0.032 / +0.006 | README beside |
| expected words | 3.4 | (de) "as the dry runs expect" in 8 of 9 cells, "against the dry runs" at A0 t = 3; (a') at t = 3 DIFFERS as expected | README table D paragraph |
| direction | 3.5, table 2 | WINDOW SHRINKS MORE at t = 3 in every arm, NOT SEEN at t = 4 (rho_a' = rho_a) | README direction table |
| head and tail readout | 3.3 | tail minus head within 2 SE on all 22 cone qubits; s01/c01 against s00/c00 at most -0.017 | README beside |
| qubit record | 3.6, figure 4 | OR5-2 NOT READ (kingston); no row MIRROR LOW; r / e 0.848 to 0.996 at t >= 3 | README, qubits.csv |
| sentinel | 3.8 | CLEAN, ON USER QUBITS (overlap 8 of 22), the first night it touched the user's qubits | README beside |
| predictions | 5 | 75 declared to 11-27; 54 held, 20 failed, 1 not read | README |
| cost | 2 | 175 circuits, 49 s charged (formula 49.7 s, model 56.5 s) | README job table |

## The sixth (ibm_fez) and seventh (ibm_kingston) nights: slots

Declared from `prereg/ohm_ruler6_night_YYYY-MM-DD.md` and `prereg/ohm_ruler7_night_YYYY-MM-DD.md` (branch
nights67-2026-11-30); the nights stop with the seventh. Every `[NIGHT 6]` / `[NIGHT 7]` in `outline.md`,
`figures_plan.md` and `numbers.md` is filled from their records; if a night does not run, its slots are removed and
the text says so.

| slot | section | fills it | record |
|---|---|---|---|
| raw window | 3.1, figure 1 | raw M and W per cell, READS / DOES NOT READ, W excess (2 SE) | README raw table, or6/or7 scores3.json |
| rulers' words | 3.2, table 1 | AGREES of 6 at t >= 3 for (de), (a'); (a) to (d) and (e) beside | scores5.json |
| readout's half | 3.3, figure 2 | (de) against (d) per cell; tail minus head e_q | scores5.json (de_vs_d, readout_beside) |
| residual at t = 3 | 3.4, figure 3 | the sign of d at t = 3 per ruler and arm; whether the lean belongs to the device (table 4, beside) | score.txt; tools/ruler_nights_side.py |
| expected words | 3.4 | table D's reading per judged cell | scores5.json |
| direction | 3.5, table 2 | LESS / MORE / NOT SEEN with rho_a' and rho_a | score.txt |
| qubit record | 3.6, figure 4 | OR6-2 (fez 101 to 104 on the t = 4 mirror, read from score5's OR5-2 field); kingston's rows beside | qubits.csv, score.txt |
| predictions | 5 | OR6-1, OR6-2, OR7-1 and the series' count | README "Predictions over the nights" |
| the two devices | table 4 | fez (11-26 with the same gates, the sixth night) against kingston (11-27, the seventh night) | tools/ruler_nights_side.py (devices-side-2026-11-30) |
| cost | 2 | circuits (175), seconds charged | README job table |
