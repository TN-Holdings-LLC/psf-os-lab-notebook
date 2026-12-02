# Paper 12: the numbers the text uses, and where each comes from (workplace, 2026-11-27)

One row per number. `source` is a file in the notebook at the stated ref (`HEAD` = this branch, based on home's main
39cdcde6, which holds the calibration comparison too: run `numbers_check.py --calib-ref HEAD`). `literal` is a string that stands word for word in the source and carries the number;
`numbers_check.py` checks every literal (exit 1 on any miss). The seventh night's rows (or7-*, dir7, cost7, ver-7, pred7) and the sixth night's (or6-*, or61, or62, dir6, cost6, ver-6, pool-*, pred6) were added 2026-12-01.
The twirl dry runs are in `notes/twirl_dry_2026-11-27/` (committed by home).

| id | value | used in | ref | source | literal |
|---|---|---|---|---|---|
| ow-reads | 24 of 24 cells READS (11-23) | 3.1 | HEAD | results/ohm-window-night-2026-11-23/README.md | Window M and window W: **READS in all 24 cells.** |
| ow-ow1 | OW-1 held, 0.011 / 0.028 / 0.048 | 3.1 | HEAD | results/ohm-window-night-2026-11-23/README.md | **OW-1 (at t = 3, the window's M READS on F in all three arms): held** (0.011 / 0.028 / 0.048) |
| or1-w | W excess +0.142 .. +0.467 at t >= 3 (11-24) | 3.1 | HEAD | results/ohm-ruler-night-2026-11-24/README.md | \| A1 t = 4 \| 0.289 READS \| 0.286 READS \| 1.190 / 0.723 \| +0.467 (0.082) \| |
| or3-w | W excess +0.153 .. +0.337 at t >= 3 (11-25) | 3.1 | HEAD | results/ohm-ruler3-night-2026-11-25/README.md | \| A2 t = 4 \| 9 \| 0.401 READS \| 0.403 READS \| 0.649 / 0.312 \| +0.337 (0.161) \| |
| or4-a2t4 | A2 t = 4 raw M 0.529, W 0.526, DOES NOT READ (11-26) | 3.1 | HEAD | results/ohm-ruler4-night-2026-11-26/README.md | \| A2 t = 4 \| 0.529 DOES NOT READ \| 0.526 DOES NOT READ \| 0.684 / 0.312 \| +0.372 (0.197) \| |
| or4-reads | 17 of 18 raw cells READS (11-26) | 3.1 | HEAD | results/ohm-ruler4-night-2026-11-26/README.md | 17 of 18 raw cells READS |
| or1-a | (a) DIFFERS in every cell read (11-24) | 3.2 | HEAD | results/ohm-ruler-night-2026-11-24/README.md | Ruler (a) is below the exact value in every cell where it was read |
| or3-counts | (d) 5, (c) 5, (b) 3, (a) 2 of 6 at t >= 3 (11-25) | 3.2 | HEAD | results/ohm-ruler3-night-2026-11-25/README.md | At t >= 3: (d) AGREES in five of six cells, (c) in five, (b) in three |
| or4-counts | (de) 4 of 6, (a') 2 of 6 (11-26) | 3.2 | HEAD | results/ohm-ruler4-night-2026-11-26/README.md | At t >= 3: (de) AGREES in four of six cells |
| or4-de-d | (de)'s \|d\| below (d)'s in all six cells (11-26) | 3.3 | HEAD | results/ohm-ruler4-night-2026-11-26/README.md | (de)'s \|d\| is smaller than (d)'s in all six |
| or4-tpos | t = 3 d positive for every ruler and arm, +0.021 to +0.110 (11-26) | 3.4 | HEAD | results/ohm-ruler4-night-2026-11-26/README.md | d is positive at t = 3 for every ruler and arm (+0.021 to +0.110) |
| or3-dpos | (d) d positive at t >= 3, +0.02 to +0.05 (11-25, per-qubit (d)) | 3.4 | HEAD | results/ohm-ruler3-night-2026-11-25/README.md | its d stays positive at t >= 3 (+0.02 to +0.05) |
| dry4-ro1 | one-sided readout 0.02: (d) 43, (de) 93 of 96 (dry runs) | 3.3 | HEAD | prereg/ohm_ruler4_night_2026-11-26.md | \| every position: 1 read as 0 with 0.02 (one-sided) \| 91 (88) \| 91 (88) \| 5 (2) \| 5 (2) \| 5 (2) \| 43 (32) \| 94 (91) \| 93 (87) \| 88 \| |
| or42 | OR4-2 held (104, 102; third night) | 3.6 | HEAD | results/ohm-ruler4-night-2026-11-26/README.md | OR4-1 and OR4-2 held |
| q104 | 104 A0 t = 4: mirror 0.05, r 0.846, e 0.989 | 3.6 | HEAD | results/ohm-ruler4-night-2026-11-26/qubits.csv | ,28,104,False,0.05,0.027,0.846,0.989, |
| cc-memo | memo a11c510b, addendum cd698ebe, 191 snapshots | 3.7 | calib | notes/calib_compare_2026-11-26/result_2026-11-27.md | 191 snapshots, all `ok` in its index |
| cc-cz | CZ 2.29 x chance (mirror_low), 1.73 x (scan_listed) | 3.7 | calib | notes/calib_compare_2026-11-26/result_2026-11-27.md | held for mirror_low (cz 2.29 x chance |
| cc-ro | fez readout_error 2.48 x (mirror_low); T1 1.62 x | 3.7 | calib | notes/calib_compare_2026-11-26/result_2026-11-27.md | nor for readout_error on fez (mirror_low 2.48 x |
| cc-104 | fez 104 found 68 times, no IBM mark | 3.7 | calib | notes/calib_compare_2026-11-26/result_2026-11-27.md | fez mirror_low: **104 (68 times)** |
| cc-age | marrakesh 17 of 67 jobs on a map over 24 h old | 3.7 | calib | notes/calib_compare_2026-11-26/result_2026-11-27.md | on marrakesh 17 of 67 jobs ran on a map more than 24 h old |
| cc-day | readout error day-to-day 3.30 / 3.54 / 7.81 | 3.7 | calib | notes/calib_compare_2026-11-26/result_2026-11-27.md | 3.30 / 3.54 / 7.81 for readout_error |
| ver-1 | largest difference 3.3e-16 (11-24) | 2, 3.8 | HEAD | results/ohm-ruler-night-2026-11-24/README.md | difference 3.3e-16 |
| ver-3 | largest difference 5.7e-14 (11-25) | 2, 3.8 | HEAD | results/ohm-ruler3-night-2026-11-25/README.md | largest difference 5.7e-14 |
| ver-4 | largest difference 1.1e-16 (11-26) | 2, 3.8 | HEAD | results/ohm-ruler4-night-2026-11-26/README.md | 1.1e-16; no word differs |
| pred | 73 declared, 53 held, 20 failed (to 11-26; superseded by pred5) | 5 | HEAD | results/ohm-ruler4-night-2026-11-26/README.md | 73 declared; 53 held, 20 failed |
| cost4 | 173 circuits, 48 s charged (11-26) | 2 | HEAD | results/ohm-ruler4-night-2026-11-26/README.md | \| job \| `or4/job/` \| dc40l0ls2omc738edlcg \| 173 \| 1000 \| 55.9 \| **48** \| |
| tau | tau = 0.3 for (a') and (b') (declared 11-26) | 2 | HEAD | prereg/ohm_ruler4_night_2026-11-26.md | **tau = 0.3** |
| twirl | fixed ZZ: (de) -0.008 / -0.034 at theta 0.05 / 0.10 (no twirl) | 3.4 | HEAD | notes/twirl_dry_2026-11-27/VSから職場へ_twirl空回し_2026-11-27.md | coh0.05 で −0.008、coh0.10 で −0.034 |
| or5-reads | all 18 raw cells READ (11-27, kingston) | 3.1 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | All 18 raw cells READ (11-26 on ibm_fez: A2 t = 4 did not, 0.529 / 0.526). |
| or51 | OR5-1 held, 0.033 / 0.067 / 0.118 | 3.1 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | **OR5-1 (the raw W READS at t = 3 in every arm): held** (0.033 / 0.067 / 0.118) |
| or5-w | W excess +0.130 .. +0.224 at t >= 3 (11-27) | 3.1 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | \| A2 t = 4 \| 0.193 READS \| 0.191 READS \| 0.537 / 0.312 \| +0.224 (0.119) \| |
| or5-counts | (de) 5 of 6, (a') 3 of 6 at t >= 3 (11-27) | 3.2 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | At t >= 3: (de) AGREES in five of six cells (DIFFERS at A0 t = 3 |
| or5-noleft | no qubit left out at tau 0.3 (11-27) | 3.2 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | (a') leaves out no qubit in any cell at tau 0.3 |
| or5-de-d | (de)'s \|d\| below (d)'s in 4 of 6 (11-27) | 3.3 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | (de)'s \|d\| is smaller than (d)'s in four of six |
| or5-th | tail minus head within 2 SE on all 22 qubits (11-27) | 3.3 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | within 2 SE on all 22 |
| or5-signs | t = 3 signs per night on fez (11-24 (a), 11-25 (a) and (b) negative in some arms) | 3.4 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | on 11-24 ruler (a) and on 11-25 rulers (a) and (b) were negative in some arms there |
| or5-t3 | 11-27 t = 3: (de) +0.023 / -0.004 / +0.003, (b) +0.042 / -0.032 / +0.006 | 3.4 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | (de) is +0.023 / −0.004 / |
| or5-qub | no row MIRROR LOW; r / e 0.848 to 0.996 at t >= 3 (11-27) | 3.6 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | r / e at t >= 3: 0.848 to 0.996 |
| or5-sent | sentinel ON USER QUBITS, overlap 8 (11-27) | 3.8 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | **ON USER QUBITS** (overlap 8 of the user circuits' 22 qubits |
| pred5 | 75 declared, 54 held, 20 failed, 1 not read (to 11-27) | 5 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | 75 declared; 54 held, 20 failed, 1 not read |
| cost5 | 175 circuits, 49 s charged (11-27) | 2 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | \| job \| `or5/job/` \| dc4m0jds2omc738fkhf0 \| 175 \| 1000 \| 56.5 \| **49** \| |
| dir3 | 11-25, with rho_a: WINDOW SHRINKS LESS at t = 4 in every arm | 3.5 | HEAD | results/ohm-ruler3-night-2026-11-25/README.md | \| A0 t = 4 \| +0.059 (0.043) \| WINDOW SHRINKS LESS \| DIFFERS \| |
| dir4 | 11-26, judged with rho_a': MORE at t = 3 in every arm; NOT SEEN at A1, A2 t = 4 while rho_a read LESS | 3.5 | HEAD | results/ohm-ruler4-night-2026-11-26/README.md | \| A1 t = 4 \| −0.042 (0.051) \| NOT SEEN \| WINDOW SHRINKS LESS (+0.039) \| |
| dir5 | 11-27: MORE at t = 3 in every arm, NOT SEEN at t = 4 | 3.5 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | \| A0 t = 3 \| −0.013 (0.007) \| WINDOW SHRINKS MORE \| WINDOW SHRINKS MORE \| |
| cost6 | 175 circuits, 48 s charged (12-01) | 2 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | \| job \| `or6/job/` \| dc7a41inj2vs73do4tl0 \| 175 \| 1000 \| 56.5 \| **48** \| |
| or6-place | 12-01 chain on fez copy drow 4, as 11-24 to 11-26 | 2 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | the chain on copy drow 4, as 11-24 to 11-26 |
| ver-6 | largest difference 5.6e-17, no word differs (12-01, home VS) | 2, 3.8 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | (largest difference 5.6e-17) |
| or61 | OR6-1 held, 0.060 / 0.128 / 0.255 | 3.1 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | **OR6-1 (the raw W READS at t = 3 in every arm): held** (0.060 / 0.128 / 0.255) |
| or6-reads | all 18 raw cells READ (12-01) | 3.1 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | All 18 raw cells READ. |
| or6-w | W excess +0.155 .. +0.336 at t >= 3, each beyond 2 SE (12-01) | 3.1 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | each beyond 2 SE (+0.155 to +0.336) |
| or6-a2t4 | A2 t = 4 raw M 0.428, W 0.432, READS (12-01) | 3.1 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | \| A2 t = 4 \| 0.428 READS \| 0.432 READS \| |
| or6-counts | (de) 6 of 6, (a') 5 of 6 at t >= 3 (12-01) | 3.2 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | - At t >= 3: (de) AGREES in all six cells (at A1 t = 3 by the t width; DIFFERS by 2 SE), (a') in five (DIFFERS at |
| or6-counts2 | (a') DIFFERS at A2 t = 3, +0.057 against 0.018; (e) in none (12-01) | 3.2 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md |   A2 t = 3, d +0.057 against the width 0.018), (e) in none. |
| or6-left | (a') leaves out 101 to 104 in every t = 4 cell; (a) DIFFERS there (12-01) | 3.2 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | (a') leaves out four qubits in every t = 4 cell at tau 0.3 |
| or6-width | (de) t widths 0.041 .. 0.057 at t = 3, 0.045 .. 0.089 at t = 4 (12-01) | 3.2 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | 0.041 to 0.057 at t = 3. At t = 4, 0.045 to |
| or7-width | (de) t widths on 11-30: 0.016 .. 0.025 and 0.031 .. 0.039 | 3.2 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | On kingston, 11-30: 0.016 to 0.025 and 0.031 to 0.039 |
| or6-de-d | (de)'s \|d\| below (d)'s in all nine cells (12-01) | 3.3 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | (de)'s \|d\| is smaller than (d)'s in all nine cells. |
| or6-th | tail minus head within 2 SE on 20 of 22; outside +0.046 (SE 0.021) and -0.025 (SE 0.011) (12-01) | 3.3 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | within 2 SE on 20 of 22; outside on two: position 19 (+0.046, SE 0.021) and position 13 (−0.025, SE 0.011); mean |
| or6-t3 | 12-01 t = 3: d positive for every ruler and arm; (de) +0.011 / +0.038 / +0.033 | 3.4 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | (de) +0.011 / +0.038 / +0.033 |
| pool-fez | pooled (de) at t = 3, fez 11-26 + 12-01: +0.017 / +0.038 / +0.041 (0.014, 0.011, 0.014) | 3.4 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md |   - fez: +0.017 (0.014) / +0.038 (0.011) / +0.041 (0.014); ratio 1.1 / 3.3 / 3.0. |
| pool-kin | pooled (de) at t = 3, kingston 11-27 + 11-30 (after the data): +0.015 / -0.004 / +0.013 (0.005, 0.008, 0.006) | 3.4 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md |   - kingston: +0.015 (0.005) / −0.004 (0.008) / +0.013 (0.006); ratio 3.2 / −0.5 / 2.0. |
| dir6 | 12-01: MORE at t = 3 in A1, A2; NOT SEEN in A0 and at t = 4 (rho_a'); rho_a LESS at t = 4 | 3.5 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | \| A1 t = 3 \| −0.032 (0.027) \| WINDOW SHRINKS MORE \| WINDOW SHRINKS MORE \| |
| or62 | OR6-2 held, all twelve below tau, the largest 0.218 | 3.6 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | below 0.3; the largest 0.218). score5's OR5-2 field reads HELD |
| or6-sent | sentinel DEAD, NOT ON USER QUBITS (12-01) | 3.8 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | sentinel: DEAD; NOT ON USER QUBITS (overlap 0), as 11-24 to 11-26. |
| or6-t1 | t = 1: every ruler AGREES in all three arms (12-01) | 5 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | - t = 1, every ruler: all AGREE in all three arms |
| or6-pick | 12-01: the pick rule's choice recorded only | 5 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | the declared pick rule's choice is recorded only |
| pred6 | 78 declared, 57 held, 20 failed, 1 not read (to 12-01) | 5 | HEAD | results/ohm-ruler6-night-2026-12-01/README.md | 78 declared; 57 held, 20 failed, 1 not read |
| or7-order | the seventh night ran before the sixth (fez 64 pending) | 1 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | **The seventh night ran before the sixth** |
| or7-place | 11-30 chain on copy drow 0, the same physical qubits as 11-27 | 2 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | the chain on copy drow 0, the same |
| cost7 | 175 circuits, 49 s charged (11-30) | 2 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | \| job \| `or7/job/` \| dc6l24ls2omc738i77bg \| 175 \| 1000 \| 56.5 \| **49** \| |
| ver-7 | largest difference 3.6e-15, no word differs (11-30, home VS) | 2, 3.8 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | difference 3.6e-15; no word differs |
| or71 | OR7-1 held, 0.033 / 0.072 / 0.146 | 3.1 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | **OR7-1 (the raw W READS at t = 3 in every arm): held** (0.033 / 0.072 / 0.146) |
| or7-reads | all 18 raw cells READ (11-30) | 3.1 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | All 18 raw cells READ. |
| or7-w | W excess +0.129 .. +0.236 at t >= 3, each beyond 2 SE (11-30) | 3.1 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | each beyond 2 SE (+0.129 to +0.236) |
| or7-counts | (de) 5 of 6 (DIFFERS A2 t = 3, +0.022 against 0.019), (a') 3 of 6 at t >= 3 (11-30) | 3.2 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | At t >= 3: (de) AGREES in five of six cells (DIFFERS at A2 t = 3, d +0.022 against the width 0.019), (a') in three |
| or7-e | (a') the three at t = 4; (e) in none (11-30) | 3.2 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | (the three at t = 4), (e) in none. |
| or7-noleft | no qubit left out at tau 0.3 (11-30) | 3.2 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | (a') leaves out no qubit in any cell at tau 0.3 |
| or7-de-d | (de)'s \|d\| below (d)'s in 4 of 6 (11-30) | 3.3 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | (de)'s \|d\| is smaller than (d)'s in four of six |
| or7-th | tail minus head within 2 SE on all 22, largest -0.015 (11-30) | 3.3 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | within 2 SE on all 22 (largest −0.015, position 33; mean −0.0035) |
| or7-t3a | 11-30 t = 3: (a), (c), (d), (a'), (e) positive, +0.011 to +0.154; (de) +0.006 / -0.004 / ... | 3.4 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | At t = 3, d is positive for (a), (c), (d), (a') and (e) in every arm (+0.011 to +0.154); (de) is +0.006 / −0.004 / |
| or7-t3b | ... (de) +0.022 (A2); (b) +0.052 / -0.036 / +0.017 (11-30) | 3.4 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | +0.022 and (b) +0.052 / −0.036 / +0.017 (A0 / A1 / A2). |
| dir7 | 11-30: MORE at t = 3 in every arm, NOT SEEN at t = 4 (rho_a' = rho_a) | 3.5 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | \| A2 t = 3 \| −0.029 (0.011) \| WINDOW SHRINKS MORE \| WINDOW SHRINKS MORE \| |
| or7-qub | no row MIRROR LOW; r / e 0.708 to 1.000 at t >= 3 (11-30) | 3.6 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | r / e at t >= 3: 0.708 to 1.000 |
| or7-sent | sentinel ON USER QUBITS, overlap 8, as on 11-27 (11-30) | 3.8 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | ON USER QUBITS (overlap 8 of the user circuits' 22 qubits: physical 21, 22, 23, 27, 28, 29, 36, 41), |
| or7-t1 | t = 1, A1 and A2: (c), (d) DIFFER +0.009 .. +0.011 (widths 0.009 .. 0.010), (e) +0.012 (widths 0.011, 0.009); (de) agrees | 5 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | DIFFER (d +0.009 to +0.011, widths 0.009 to 0.010) and (e) DIFFERS (+0.012, widths 0.011 and 0.009), while (b) and |
| or7-pick | under 11-30's queue the pick rule would also have chosen kingston | 5 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | the fifth night's pick rule would also have chosen kingston |
| dry7 | 20 noise-free runs of the 11-30 job: DIFFERS 5 to 7 %; 0.58 of 9 cells beyond per pair; no run with two t = 1 cells DIFFERS | 5 | HEAD | notes/dry7_2026-12-01/README.md | mean 0.58; 0 in 102, 1 in 69, 2 in 16, 3 in 3 |
| dry7-t1 | 500 noise-free runs of the t = 1 circuits: SD of d / SE 1.05 | 5 | HEAD | notes/dry7_2026-12-01/README.md | \| A0 t = 1 \| 1.05 (+-0.03) \| 17 of 500 (3.4 %) \| |
| ver-5 | largest difference 7.1e-15 (11-27) | 2, 3.8 | HEAD | results/ohm-ruler5-night-2026-11-27/README.md | largest difference 7.1e-15 and 3.5e-18; no word differs |
| pool-z-fez-a0 | fez (de) A0 t = 3 pooled d over its error 1.145 | 3.4 | HEAD | results/ohm-ruler6-night-2026-12-01/side_by_side/pooled.csv | A0_t3_L,de,scores4/5,2,0.017,0.014,1.145 |
| pool-z-fez-a1 | fez (de) A1 t = 3 pooled d over its error 3.329 | 3.4 | HEAD | results/ohm-ruler6-night-2026-12-01/side_by_side/pooled.csv | A1_t3_L,de,scores4/5,2,0.038,0.011,3.329 |
| pool-z-fez-a2 | fez (de) A2 t = 3 pooled d over its error 2.959 | 3.4 | HEAD | results/ohm-ruler6-night-2026-12-01/side_by_side/pooled.csv | A2_t3_L,de,scores4/5,2,0.041,0.014,2.959 |
| pool-z-kin-a0 | kingston (de) A0 t = 3 pooled d over its error 3.204 | 3.4 | HEAD | results/ohm-ruler6-night-2026-12-01/side_by_side/pooled.csv | A0_t3_L,de,scores4/5,2,0.015,0.005,3.204 |
| pool-z-kin-a1 | kingston (de) A1 t = 3 pooled d over its error -0.547 | 3.4 | HEAD | results/ohm-ruler6-night-2026-12-01/side_by_side/pooled.csv | A1_t3_L,de,scores4/5,2,-0.004,0.008,-0.547 |
| pool-z-kin-a2 | kingston (de) A2 t = 3 pooled d over its error 1.995 | 3.4 | HEAD | results/ohm-ruler6-night-2026-12-01/side_by_side/pooled.csv | A2_t3_L,de,scores4/5,2,0.013,0.006,1.995 |
| pred7 | 76 declared, 55 held, 20 failed, 1 not read (to 11-30) | 5 | HEAD | results/ohm-ruler7-night-2026-11-30/README.md | 76 declared; 55 held, 20 failed, 1 not read |
