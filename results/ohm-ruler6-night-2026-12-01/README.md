# Ohm with rulers inside the circuit, the sixth night, 2026-12-01 on ibm_fez (`prereg/ohm_ruler6_night_2026-12-01.md`)

- Declared in 26d82485 and pushed by the owner before the night's first fetch (the run's notebook clone, from GitHub,
  held 26d82485; the run script checked it out). Rule 6 applied before the push, at the workplace and again at home
  (`notes/ohm_ruler67_2026-11-30/procedure_dry_night6_home.txt`); the declared procedure ran in one try. Run on the
  owner's machine (`versions.txt`) with psf-os 0.3.3 as released (e652257), the sealed 9-pair answers of 11-25 (sha256
  e581df9d...); the answers by label of this job: `answers/ohm_ruler6_answers_by_label.json` (sha256 7e232f4c..., the
  same file as 11-26's).
- **The sixth night ran after the seventh** (2026-11-30, ibm_kingston). The device is fixed by the declaration:
  **ibm_fez** (`pick.txt`). The queue (`fetch_in/queue.json`, read 11:29:45 CET: marrakesh 1, fez 0, kingston 0)
  decided nothing; the declared pick rule's choice is recorded only (`pick_rule.txt`: ibm_fez). Calibration
  2026-12-01 10:55:54 CET; the chain on copy drow 4, as 11-24 to 11-26 (`qubits.csv`, column physical).
- Built as declared (`build.txt`, `or6/build.json`): the fifth night's job unchanged, 175 circuits (169 and 6 readout
  circuits, pubs 0 and 1 at the head and 171 to 174 at the tail); nothing parked.
- Pre-run check (`check.txt`): **ALL PASS** (declared check, string mirrors, readout).
- Scored by the declared tool on the owner's machine (`score.txt`, `or6/scores3.json`, `or6/scores5.json`,
  `or6/qubits.csv`, copied to `qubits.csv` as the declaration's procedure says); re-scored at home with the tool of
  26d82485: the same text and the same three files. The sent circuits (`or6/job/circuits.qpy`) are kept unzipped; the
  other circuit files are gzipped (`*.qpy.gz`), as 11-26, 11-27 and 11-30.

| job | folder | id | circuits | shots | s model | s charged | RU | created - finished (CET) |
|---|---|---|---|---|---|---|---|---|
| job | `or6/job/` | dc7a41inj2vs73do4tl0 | 175 | 1000 | 56.5 | **48** | **0.794** | 11:31:35 - 11:32:36 |

The project's usual formula (2.6 s + 0.000269 s x circuits x shots), used in the declaration, gives 49.7 s; the column
is psf-os's own model.

## Results

Raw M and W (ratio; READS at 0.5 or below):

| cell | raw M | raw W | W device / exact | W excess (2 SE) |
|---|---|---|---|---|
| A0 t = 1 | 0.013 READS | 0.012 READS | 0.260 / 0.250 | +0.010 (0.039) |
| A0 t = 3 | 0.061 READS | 0.060 READS | 0.590 / 0.435 | +0.155 (0.079) |
| A0 t = 4 | 0.100 READS | 0.099 READS | 0.747 / 0.526 | +0.221 (0.161) |
| A1 t = 1 | 0.011 READS | 0.010 READS | 0.263 / 0.250 | +0.013 (0.033) |
| A1 t = 3 | 0.132 READS | 0.128 READS | 0.587 / 0.368 | +0.219 (0.076) |
| A1 t = 4 | 0.222 READS | 0.214 READS | 0.717 / 0.388 | +0.329 (0.170) |
| A2 t = 1 | 0.006 READS | 0.006 READS | 0.264 / 0.250 | +0.014 (0.026) |
| A2 t = 3 | 0.241 READS | 0.255 READS | 0.522 / 0.279 | +0.244 (0.080) |
| A2 t = 4 | 0.428 READS | 0.432 READS | 0.648 / 0.312 | +0.336 (0.180) |

All 18 raw cells READ.

The judged rulers (d = the ruler's W minus the exact W; the t width in brackets; where the 2 SE word differs from the
t word it is given in square brackets):

| cell | (de) √(m_q e_q), window | (a') the total over the kept qubits | (de) against (d) | (e) readout alone (beside) |
|---|---|---|---|---|
| A0 t = 1 | +0.002 (0.040) AGREES | — | SMALLER | +0.006 (0.044) AGREES |
| A0 t = 3 | +0.011 (0.057) AGREES | 0.896; +0.003 (0.024) AGREES | SMALLER | +0.132 (0.090) DIFFERS |
| A0 t = 4 | +0.011 (0.089) AGREES | 0.828; −0.039 (0.044) AGREES [DIFFERS] | SMALLER | +0.196 (0.173) DIFFERS |
| A1 t = 1 | +0.004 (0.030) AGREES | — | SMALLER | +0.010 (0.037) AGREES |
| A1 t = 3 | +0.038 (0.041) AGREES [DIFFERS] | 0.870; +0.026 (0.036) AGREES | SMALLER | +0.196 (0.086) DIFFERS |
| A1 t = 4 | +0.001 (0.088) AGREES | 0.793; +0.005 (0.056) AGREES | SMALLER | +0.304 (0.183) DIFFERS |
| A2 t = 1 | +0.004 (0.019) AGREES | — | SMALLER | +0.011 (0.027) AGREES |
| A2 t = 3 | +0.033 (0.050) AGREES | 0.879; +0.057 (0.018) DIFFERS | SMALLER | +0.220 (0.091) DIFFERS |
| A2 t = 4 | −0.012 (0.045) AGREES | 0.797; −0.006 (0.056) AGREES | SMALLER | +0.310 (0.190) DIFFERS |

- At t >= 3: (de) AGREES in all six cells (at A1 t = 3 by the t width; DIFFERS by 2 SE), (a') in five (DIFFERS at
  A2 t = 3, d +0.057 against the width 0.018), (e) in none. (de)'s |d| is smaller than (d)'s in all nine cells.
- The t widths of (de) are wide tonight (`or6/scores5.json`, t_se of de): 0.041 to 0.057 at t = 3. At t = 4, 0.045 to
  0.089. On kingston, 11-30: 0.016 to 0.025 and 0.031 to 0.039
  (`results/ohm-ruler7-night-2026-11-30/or7/scores5.json`, t_se of de).
- Table D (`or6/scores5.json`, cells): (de), EXPECTED TO AGREE at every t, reads "as the dry runs expect" in all nine
  cells. (a') at t = 3, EXPECTED TO DIFFER, DIFFERS at A2 ("as the dry runs expect under gate noise or damping") and
  AGREES at A0 and A1 ("against the dry runs: the gates shrank the signal less than the dry runs' gate noise, or not at
  all"); at t = 4, MIXED, AGREES in all three ("within what the dry runs allow").
- (a') leaves out four qubits in every t = 4 cell at tau 0.3: positions 28 to 31, physical 104, 103, 102 and 101 (none
  at t = 3). So at t = 4, (a') is not ruler (a): (a) DIFFERS there (−0.217 / −0.206 / −0.248), (a') AGREES.
- The direction (judged with rho_a'; rho_a beside):

| cell | r − rho_a' (t width) | judged | with rho_a (beside) |
|---|---|---|---|
| A0 t = 3 | −0.026 (0.028) | NOT SEEN | NOT SEEN |
| A0 t = 4 | −0.009 (0.026) | NOT SEEN | WINDOW SHRINKS LESS |
| A1 t = 3 | −0.032 (0.027) | WINDOW SHRINKS MORE | WINDOW SHRINKS MORE |
| A1 t = 4 | −0.014 (0.031) | NOT SEEN | WINDOW SHRINKS LESS |
| A2 t = 3 | −0.051 (0.046) | WINDOW SHRINKS MORE | WINDOW SHRINKS MORE |
| A2 t = 4 | +0.003 (0.023) | NOT SEEN | WINDOW SHRINKS LESS |

Beside, never judged:
- **The readout at the head and the tail** (`or6/scores5.json` readout_beside, 22 cone qubits): tail minus head lies
  within 2 SE on 20 of 22; outside on two: position 19 (+0.046, SE 0.021) and position 13 (−0.025, SE 0.011); mean
  −0.0005. At the tail, s01 / c01 minus s00 / c00: largest −0.026 (position 19). e_q (mean of head and tail) lowest at
  positions 19 (0.739), 30 (0.820), 31 (0.907), physical 113, 102, 101.
- The rulers of 11-25, scored again by score3 (`or6/scores3.json`), at t >= 3: (d) AGREES in all six, (b) in three
  (t = 3), (c) and (d1) in three (A0 t = 3, A0 t = 4, A1 t = 4), (a) in two (A0 t = 3, A1 t = 3); (b) with tau (b')
  AGREES in all six. At t = 3, d is positive for every ruler in every arm: (a) +0.003 / +0.026 / +0.057, (b) +0.018 /
  +0.016 / +0.048, (c) +0.039 / +0.069 / +0.101, (d) +0.019 / +0.043 / +0.043, (de) +0.011 / +0.038 / +0.033, (e)
  +0.132 / +0.196 / +0.220 (A0 / A1 / A2).
- t = 1, every ruler: all AGREE in all three arms ((b), (c), (d), (d1), (de), (e)). On 11-30 (kingston), (c), (d), (d1)
  and (e) differed at t = 1 in A1 and A2; on 11-26 (fez) every ruler agreed at t = 1.
- tau 0.2 / 0.3 / 0.4: (a')'s words are the same at the three values in every cell; (b')'s also, except A2 t = 4 at 0.2
  (DIFFERS). The qubits left out at t = 4: positions 28 to 31 at 0.3 in every arm; at 0.2, three of them in A1 (28, 30,
  31) and A2 (28, 29, 30); at 0.4, positions 14 and 19 also in A1.
- **OR6-2's twelve values** (`or6/scores5.json` or5_2, the t = 4 |0> mirror): 101: 0.034 / 0.198 / 0.218; 102:
  0.174 / 0.072 / −0.002; 103: 0.166 / 0.212 / 0.158; 104: −0.010 / −0.080 / −0.076 (A0 / A1 / A2). The largest is
  0.218 (101 in A2); on 11-26 it was 0.29.
- qubits.csv (beside): MIRROR LOW on 12 rows, the four qubits above at t = 4 in every arm. R LOW on 38 rows, R HIGH on
  44; both tested at t >= 3 only. r / e at t >= 3: 0.368 to 1.031 over the 111 rows with both (the lowest three:
  physical 102 at t = 4, all arms); in the window, 0.755 (A1 t = 4, position 25, physical 107) to 0.912 (A0 t = 3,
  position 24, physical 108).
- One factor on the window (as 11-25): NOT UNIFORM in all six cells (p 6e-13, 6e-24, 0.008, 5e-15, 0.013, 9e-9 for
  A0 t = 3, A0 t = 4, A1 t = 3, A1 t = 4, A2 t = 3, A2 t = 4). Pooled r: 0.874 / 0.838 / 0.840 at t = 3,
  0.826 / 0.790 / 0.809 at t = 4. Outlying positions: A0 t = 3 21, 22, 24; A0 t = 4 22 to 26; A1 t = 3 24; A1 t = 4 22,
  24, 25, 26; A2 t = 3 21; A2 t = 4 20, 24, 25, 26.
- smallest difference: the t widths in the judged ruler table; at t = 4, 0.045 to 0.089 for (de), 0.044 to 0.056 for
  (a').
- order: A0 > A1 > A2 by every measure at t = 3 and t = 4. growth W(t) / W(1): raw 2.27 / 2.23 / 1.98 at t = 3 and
  2.88 / 2.73 / 2.46 at t = 4, against exact 1.74 / 1.47 / 1.11 and 2.11 / 1.55 / 1.25.
- sentinel: DEAD; NOT ON USER QUBITS (overlap 0), as 11-24 to 11-26. Placement is not wired to the sentinel (the
  decision of 11-06); a beside fact only.
- The raw W is above the exact value in every cell at t = 3 and 4, each beyond 2 SE (+0.155 to +0.336).

## The two devices side by side (beside; never judged)

`side_by_side/` (`tools/ruler_nights_side.py`, the four nights of this design): fez 11-26 with tonight (declared before
this night's data), and kingston 11-27 with 11-30 (**chosen after the data**). Values made from the readout circuits
carry `readout_differs` on fez (4 readout circuits on 11-26, 6 tonight).

- **Pooled over two nights**, (de) at t = 3, d_pooled (its error) A0 / A1 / A2:
  - fez: +0.017 (0.014) / +0.038 (0.011) / +0.041 (0.014); ratio 1.1 / 3.3 / 3.0.
  - kingston: +0.015 (0.005) / −0.004 (0.008) / +0.013 (0.006); ratio 3.2 / −0.5 / 2.0.
- Pooled (de) at t = 4: fez +0.011 / +0.016 / +0.002, kingston +0.009 / −0.019 / −0.018 (`side_by_side/pooled.csv`,
  d_pooled_se: 0.010 to 0.028).
- Pooled (a') at t = 3: fez +0.012 / +0.034 / +0.059, kingston +0.019 / +0.034 / +0.038 (`side_by_side/pooled.csv`,
  d_pooled_se: 0.003 to 0.010).
- The counting of analysis D (66 counted rows each): fez, 1 row with the night difference beyond the shot error
  (p < 0.05: (a') at A1 t = 4), median night difference / shot error 0.44; kingston, 0 rows, median 0.87. The guide for
  shot noise alone (not a threshold; `notes/dry7_2026-12-01/`): about 0.6 of 9 cells per pair of nights.
- The errors here are shot errors (√(se₁² + se₂²) / 2), not t widths.

## Against the declaration

- **OR6-1 (the raw W READS at t = 3 in every arm): held** (0.060 / 0.128 / 0.255).
- **OR6-2 (copy drow 4; physical 101 to 104 below tau 0.3 on the t = 4 |0> mirror in every arm): held** (all twelve
  below 0.3; the largest 0.218). score5's OR5-2 field reads HELD; its rule is OR6-2's word for word.
- Predictions over the nights of 11-16 to 12-01: 78 declared; 57 held, 20 failed, 1 not read.

## Two numbers side by side

- Vanity: OR6-1 and OR6-2 held; all 18 raw cells READ; (de) AGREES in all six cells at t >= 3, and every ruler
  agrees at t = 1.
- Essence: on ibm_fez the raw W is 0.16 to 0.34 above the exact value at 3 and 4 cycles. Putting the readout's half
  back ((de)) brought the window to the exact value within the t width in six of six cells at t >= 3, but the widths
  are wide tonight (0.04 to 0.09). Read with 11-26 (beside), (de) at t = 3 keeps about +0.04 in A1 and A2 (3.3 and 3.0
  shot errors); on kingston the same pooled value (a pooling chosen after the data) is −0.004 and +0.013. The
  circuit's total (a') stays on the positive side at t = 3 in every arm on both devices. On the t = 4 |0> mirror,
  physical 102 and 104 sat below tau on the fourth fez night in a row, and all four of 101 to 104 on the third (on
  11-24, 101 and 103 did not). 48 s charged.

## Limits

- One device night, 7 or 9 pairs; t widths at t = 4 are 0.045 to 0.089 for (de).
- The fez pair differs in its readout circuits (4 on 11-26, 6 tonight), so the pooled (e) and (de) on fez carry
  `readout_differs`. The kingston pooling was chosen after its data.
- Two nights per device: the side-by-side table is read beside, never as a test. This was the last Ohm ruler night
  (the owner, 2026-11-29).
- The head and tail readout pairs are about one minute apart (created to finished, 1 min 1 s); a slower drift is not
  in them.
- The rulers' readings of the kind of shrink are readings of their directions; nothing here measures the noise.

## Independent check (home VS, 2026-12-01)

Re-counted with `tools/ohm_ruler_verify.py` on the home VS's machine (qiskit, Aer and numpy; not the notebook's scoring
tools): every value and word of `or6/scores3.json` (largest difference 5.6e-17) and `or6/scores5.json` (difference 0)
agrees, no word differs, and all 126 rows of `or6/qubits.csv`; OR6-1 and OR6-2 HELD (score5's OR5-2 field set apart as
not this night's prediction); the sent circuits (175, the readout pubs at 0, 1 and 171 to 174), the device fixed on
ibm_fez, the answers by label (byte for byte the 11-26 file) agree; reproduce SAME for nights 6 and 4; the four-night
side-by-side table rebuilds byte for byte. The two range sentences that check_readme_numbers reads against the wrong
column agree with `side_by_side/pooled.csv`. One sentence of the Essence was corrected after its note (on 11-24,
101 and 103 were not below tau), and the kingston pooling there is marked as chosen after the data. As on 11-30,
tonight's queue would have led the pick rule to the same device, so the record's files alone cannot tell the fixed
device from a pick; the run script is kept at `notes/ohm_ruler67_2026-11-30/run_ohm_ruler6_night_2026-12-01.sh`.
Report and output: `notes/verify_2026-12-01/`.

## Reproduce

`python reproduce.py --psf-os <psf-os 0.3.3> ohm-ruler6-night-2026-12-01` (SAME at home; ohm-ruler4 SAME again).
