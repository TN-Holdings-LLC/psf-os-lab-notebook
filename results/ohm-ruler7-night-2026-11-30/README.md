# Ohm with rulers inside the circuit, the seventh night, 2026-11-30 on ibm_kingston (`prereg/ohm_ruler7_night_2026-11-30.md`)

- Declared in def0f9f1 and pushed by the owner before the night's first fetch (the run's notebook clone, from GitHub,
  held def0f9f1; the run script checked it out). Rule 6 applied before the push, at the workplace and again at home
  (`notes/ohm_ruler67_2026-11-30/procedure_dry_night7_home.txt`); the declared procedure ran in one try. Run on the
  owner's machine (`versions.txt`) with psf-os 0.3.3 as released (e652257), the sealed 9-pair answers of 11-25 (sha256
  e581df9d...); the answers by label of this job: `answers/ohm_ruler7_answers_by_label.json` (sha256 aeeef7ef..., the
  same file as 11-27's).
- **The seventh night ran before the sixth**: on 2026-11-30 64 jobs were pending on ibm_fez (`fetch_in/queue.json`,
  read 11:32:13 CET: marrakesh 0, fez 64, kingston 2). The device is fixed by the declaration: **ibm_kingston**
  (`pick.txt`); the queue decided nothing. Calibration 2026-11-30 11:22:24 CET; the chain on copy drow 0, the same
  physical qubits as 11-27 (`qubits.csv`, column physical).
- Built as declared (`build.txt`, `or7/build.json`): the fifth night's job unchanged, 175 circuits (169 and 6 readout
  circuits, pubs 0 and 1 at the head and 171 to 174 at the tail); nothing parked.
- Pre-run check (`check.txt`): **ALL PASS** (declared check, string mirrors, readout).
- Scored by the declared tool on the owner's machine (`score.txt`, `or7/scores3.json`, `or7/scores5.json`,
  `or7/qubits.csv`, copied to `qubits.csv` as the declaration's procedure says); re-scored at home with the tool of
  def0f9f1: the same text and the same three files. The sent circuits (`or7/job/circuits.qpy`) are kept unzipped; the
  other circuit files are gzipped (`*.qpy.gz`), as 11-26 and 11-27.

| job | folder | id | circuits | shots | s model | s charged | RU | created - finished (CET) |
|---|---|---|---|---|---|---|---|---|
| job | `or7/job/` | dc6l24ls2omc738i77bg | 175 | 1000 | 56.5 | **49** | **0.803** | 11:33:54 - 11:35:57 |

The project's usual formula (2.6 s + 0.000269 s x circuits x shots), used in the declaration, gives 49.7 s; the column
is psf-os's own model.

## Results

Raw M and W (ratio; READS at 0.5 or below):

| cell | raw M | raw W | W device / exact | W excess (2 SE) |
|---|---|---|---|---|
| A0 t = 1 | 0.001 READS | 0.001 READS | 0.256 / 0.250 | +0.006 (0.011) |
| A0 t = 3 | 0.034 READS | 0.033 READS | 0.565 / 0.435 | +0.129 (0.033) |
| A0 t = 4 | 0.044 READS | 0.043 READS | 0.692 / 0.526 | +0.166 (0.091) |
| A1 t = 1 | 0.004 READS | 0.002 READS | 0.265 / 0.250 | +0.015 (0.012) |
| A1 t = 3 | 0.073 READS | 0.072 READS | 0.536 / 0.368 | +0.168 (0.047) |
| A1 t = 4 | 0.113 READS | 0.108 READS | 0.624 / 0.388 | +0.236 (0.119) |
| A2 t = 1 | 0.002 READS | 0.002 READS | 0.266 / 0.250 | +0.016 (0.010) |
| A2 t = 3 | 0.137 READS | 0.146 READS | 0.466 / 0.279 | +0.187 (0.055) |
| A2 t = 4 | 0.214 READS | 0.214 READS | 0.545 / 0.312 | +0.233 (0.130) |

All 18 raw cells READ.

The judged rulers (d = the ruler's W minus the exact W; the t width in brackets; where the 2 SE word differs from the
t word it is given in square brackets):

| cell | (de) √(m_q e_q), window | (a') the total over the kept qubits | (de) against (d) | (e) readout alone (beside) |
|---|---|---|---|---|
| A0 t = 1 | −0.001 (0.011) AGREES | — | NOT SMALLER | +0.002 (0.010) AGREES |
| A0 t = 3 | +0.006 (0.016) AGREES | 0.916; +0.016 (0.012) DIFFERS | SMALLER | +0.099 (0.031) DIFFERS |
| A0 t = 4 | +0.022 (0.031) AGREES | 0.890; −0.026 (0.034) AGREES | SMALLER | +0.131 (0.084) DIFFERS |
| A1 t = 1 | +0.008 (0.009) AGREES [DIFFERS] | — | SMALLER | +0.012 (0.011) DIFFERS |
| A1 t = 3 | −0.004 (0.025) AGREES | 0.904; +0.033 (0.023) DIFFERS | SMALLER | +0.137 (0.048) DIFFERS |
| A1 t = 4 | −0.017 (0.032) AGREES | 0.868; −0.001 (0.042) AGREES | NOT SMALLER | +0.200 (0.117) DIFFERS |
| A2 t = 1 | +0.007 (0.011) AGREES | — | SMALLER | +0.012 (0.009) DIFFERS |
| A2 t = 3 | +0.022 (0.019) DIFFERS | 0.902; +0.040 (0.017) DIFFERS | SMALLER | +0.154 (0.056) DIFFERS |
| A2 t = 4 | −0.023 (0.039) AGREES | 0.861; −0.024 (0.041) AGREES | NOT SMALLER | +0.195 (0.126) DIFFERS |

- At t >= 3: (de) AGREES in five of six cells (DIFFERS at A2 t = 3, d +0.022 against the width 0.019), (a') in three
  (the three at t = 4), (e) in none. (de)'s |d| is smaller than (d)'s in four of six (NOT SMALLER at A1 t = 4 and
  A2 t = 4). At t = 1, A1's (de) word is AGREES by the t width and DIFFERS by 2 SE.
- Table D (`or7/scores5.json`, cells): (de), EXPECTED TO AGREE at every t, reads "as the dry runs expect" in eight of
  nine cells and "against the dry runs: the device holds a fault that none of the dry runs' illustrative noises holds"
  at A2 t = 3. (a') at t = 3, EXPECTED TO DIFFER, DIFFERS in all three; at t = 4, MIXED, AGREES in all three.
- (a') leaves out no qubit in any cell at tau 0.3 (the smallest t = 4 |0> mirror value is 0.332, physical 34 in A1):
  (a') is ruler (a) tonight, and the direction with rho_a' is the direction with rho_a.
- The direction (judged with rho_a'; rho_a beside):

| cell | r − rho_a' (t width) | judged | with rho_a (beside) |
|---|---|---|---|
| A0 t = 3 | −0.014 (0.004) | WINDOW SHRINKS MORE | WINDOW SHRINKS MORE |
| A0 t = 4 | −0.005 (0.020) | NOT SEEN | NOT SEEN |
| A1 t = 3 | −0.026 (0.017) | WINDOW SHRINKS MORE | WINDOW SHRINKS MORE |
| A1 t = 4 | −0.012 (0.018) | NOT SEEN | NOT SEEN |
| A2 t = 3 | −0.029 (0.011) | WINDOW SHRINKS MORE | WINDOW SHRINKS MORE |
| A2 t = 4 | +0.002 (0.018) | NOT SEEN | NOT SEEN |

Beside, never judged:
- **The readout at the head and the tail** (`or7/scores5.json` readout_beside, 22 cone qubits): tail minus head lies
  within 2 SE on all 22 (largest −0.015, position 33; mean −0.0035). At the tail, s01 / c01 minus s00 / c00: largest
  +0.019 (position 23). e_q (mean of head and tail) lowest at positions 12 (0.941), 17 (0.948), 33 (0.961), physical
  12, 35, 41.
- The rulers of 11-25, scored again by score3 (`or7/scores3.json`), at t >= 3: (d) AGREES in three of six (A1 t = 3,
  A1 t = 4, A2 t = 4), (a) in three (t = 4), (b) and (b') in two (A0 t = 4, A2 t = 3), (c) in two (A1 t = 4, A2 t = 4).
  At t = 3, d is positive for (a), (c), (d), (a') and (e) in every arm (+0.011 to +0.154); (de) is +0.006 / −0.004 /
  +0.022 and (b) +0.052 / −0.036 / +0.017 (A0 / A1 / A2).
- t = 1, every ruler (added 2026-11-30 after the home VS's note): in A0 all AGREE; in A1 and A2, (c), (d) and (d1)
  DIFFER (d +0.009 to +0.011, widths 0.009 to 0.010) and (e) DIFFERS (+0.012, widths 0.011 and 0.009), while (b) and
  (de) AGREE. The declaration's expected-word table holds (d) and (e) at t = 1 as EXPECTED TO AGREE, so in table D's
  words these four read "against the dry runs"; they are not judged rulers here (table D reads (de) and (a') only). On
  11-27 every ruler agreed at t = 1.
- tau 0.2 / 0.3 / 0.4: (a')'s and (b')'s words are the same at the three values in every cell. The qubits left out:
  none at 0.2 and 0.3; position 18 at 0.4 in A1 t = 4.
- qubits.csv (beside): MIRROR LOW on no row. R LOW on 9 rows (A0 t = 3: 23, 27; A0 t = 4: 33; A1 t = 3: 19;
  A1 t = 4: 19, 33; A2 t = 4: 19, 27, 33), R HIGH on 50; both tested at t >= 3 only. r / e at t >= 3: 0.708 to 1.000
  over the 111 rows with both (the lowest two at position 33, physical 41, in A2 t = 4 and A0 t = 4); in the window,
  0.864 (A1 t = 4, position 20, physical 32) to 0.946 (A0 t = 3, position 20, physical 32).
- One factor on the window (as 11-25): UNIFORM in A0 t = 4, A2 t = 3, A2 t = 4 (p 0.62, 0.29, 0.16), NOT UNIFORM in
  A0 t = 3 (p 0.001), A1 t = 3 (p < 0.001), A1 t = 4 (p 0.021). Pooled r: 0.901 / 0.881 / 0.874 at t = 3,
  0.885 / 0.855 / 0.866 at t = 4. Outlying positions: A0 t = 3 23; A1 t = 3 22; A1 t = 4 22; A2 t = 3 22.
- smallest difference: the t widths in the judged ruler table; at t = 4, 0.03 to 0.04 for (de) and (a').
- order: A0 > A1 > A2 by every measure at t = 3 and t = 4. growth W(t) / W(1): raw 2.21 / 2.02 / 1.75 at t = 3 and
  2.71 / 2.35 / 2.05 at t = 4, against exact 1.74 / 1.47 / 1.11 and 2.11 / 1.55 / 1.25.
- sentinel: CLEAN; ON USER QUBITS (overlap 8 of the user circuits' 22 qubits: physical 21, 22, 23, 27, 28, 29, 36, 41),
  as on 11-27. Placement is not wired to the sentinel (the decision of 11-06); a beside fact only.
- The raw W is above the exact value in every cell at t = 3 and 4, each beyond 2 SE (+0.129 to +0.236).

## Against the declaration

- **OR7-1 (the raw W READS at t = 3 in every arm): held** (0.033 / 0.072 / 0.146).
- score5 also prints its OR5-2 field ("NOT READ": another device); tonight's declaration holds no such prediction.
- Predictions over the nights of 11-16 to 11-30: 76 declared; 55 held, 20 failed, 1 not read.

## Two numbers side by side

- Vanity: OR7-1 held; all 18 raw cells READ; (de) AGREES in five of six cells at t >= 3.
- Essence: on ibm_kingston the raw W is 0.13 to 0.24 above the exact value at 3 and 4 cycles. Putting the readout's
  half back ((de)) brought the window to the exact value within the t width in five of six cells at t >= 3; at
  A2 t = 3 a shrink remains (+0.022, width 0.019), and the circuit's total (a') stays on the positive side at t = 3 in
  every arm (+0.016 to +0.040). 49 s charged.

## Limits

- One device night, 7 or 9 pairs; t widths at t = 4 are 0.03 to 0.04 for (de).
- The second ibm_kingston night of this design (11-27 was the first); the side-by-side table of the two devices is made
  after the sixth night (ibm_fez), read beside, never as a test.
- The head and tail readout pairs are about two minutes apart (created to finished, 2 min 3 s); a slower drift is not
  in them.
- The rulers' readings of the kind of shrink are readings of their directions; nothing here measures the noise.

## Independent check (home VS, 2026-11-30)

Re-counted from the raw counts, the sent circuits and the sealed answers with qiskit, Aer and numpy only (the home VS's
tool of 11-27, unchanged in design): every value and word of `or7/scores3.json` and `or7/scores5.json` agrees (largest
difference 3.6e-15; no word differs), and all 126 rows of `or7/qubits.csv`; the sent circuits (175, the readout pubs at
0, 1 and 171 to 174), the answers by label (byte for byte the 11-27 file), OR7-1 and the README's numbers agree;
reproduce SAME for nights 7 and 5; the side-by-side table of the two kingston nights builds. One note, not a
discrepancy: under tonight's queue (fez 64, kingston 2) the fifth night's pick rule would also have chosen kingston, so
the record's files alone cannot tell the fixed device from a pick; the run script, which holds no pick call, is kept at
`notes/ohm_ruler67_2026-11-30/run_ohm_ruler7_night_2026-11-30.sh`. Tool and output: `notes/verify_2026-11-30/`.

## Reproduce

`python reproduce.py --psf-os <psf-os 0.3.3> ohm-ruler7-night-2026-11-30` (SAME at home; ohm-ruler5 SAME again).
