# Ohm with rulers inside the circuit, the sixth night, 2026-12-01 (Heron)

Drafted by the workplace (2026-11-30; three additions 2026-12-01) and declared by home on 2026-12-01, with the date
filled in and rule 6 run again at home (below); no other word changed except this sentence. **The seventh night (2026-11-30, ibm_kingston) ran first**; neither night's reading depends on the order. The
owner's decision
of 2026-11-29: **two more device nights, then stop** — the sixth fixed on ibm_fez, the seventh fixed on ibm_kingston,
both with the fifth night's design (`prereg/ohm_ruler5_night_2026-11-27.md`, 75787d8c) unchanged; whatever they show,
the Ohm ruler nights end with the seventh. This is the **sixth** night, on **ibm_fez**. Tool `gpu/ohm_ruler_night5.py`
unchanged (declared 75787d8c), psf-os 0.3.3 (e652257), under `prereg/README.md` rules 3 to 6. Everything below that is
not said to differ is the fifth night's declaration word for word.

## What differs from the fifth night

- **The device is fixed: ibm_fez.** The procedure sets `DEV=ibm_fez` in place of the pick by pending jobs. The queue is
  fetched and recorded (`fetch_in/queue.json`) and decides nothing. If ibm_fez does not build or check5 is not ALL
  PASS, **no run**: the night does not move to ibm_kingston or any other device.
- **Predictions**: only those an earlier record grounds (the rule since 11-20), each with its nights (below).
- **Beside**: after both nights have run, one table sets ibm_fez and ibm_kingston side by side, two nights each with
  the same gates (fez: 11-26, 173 circuits, and the sixth night, 175; kingston: 11-27 and the seventh night, both 175),
  cell by cell, under the pairing rule below; never judged.
- **Beside, pooled over two nights** (added 2026-12-01): per cell and ruler, the mean of the two nights' d with its
  error and their ratio, for fez 11-26 with this night (declared here, before this night's data); the kingston pair
  in the same table, marked as chosen after the data (below).
- **The pick rule is recorded, not used**: one line before `DEV=ibm_fez` writes what the declared pick rule would have
  chosen; it decides nothing (below).
- Nothing else: the circuits, the rulers, the words, the expected-word table and reading table D, the sealed answers,
  the tool and its arguments are the fifth night's.

## Why (after the 11-24 to 11-27 records)

- 11-24 to 11-26 ran on ibm_fez at copy drow 4; 11-27 ran on ibm_kingston (copy drow 0) because fez had one pending
  job. OR5-2 (101 to 104 on fez) was therefore NOT READ; this night reads it again on fez.
- OR6-2's margin is small: on 11-26 the largest of its twelve values was 0.29 (101 in A2), just below tau = 0.3; a
  101 in one arm at or above 0.3 makes it NOT HELD.
- On fez, d at t = 3 was positive for every ruler on 11-26; on 11-24 ruler (a) and on 11-25 rulers (a) and (b) were
  negative in some arms (`results/ohm-ruler5-night-2026-11-27/README.md`, corrected 2026-11-28). On kingston (11-27),
  (de) at t = 3 was near 0 in A1 and A2 (-0.004, +0.003).
- The owner (2026-11-29): with two nights on each device in the same design, whether the positive d at t = 3 belongs to
  the device is read beside; then the nights stop and the record goes into paper 12.

## Question

On the 11-12 Ohm circuits (as 11-24 to 11-26: light-cone circuits, strings by a bits-only rule, t = 1, 3, 4):
- does the window's transfer, divided by a ruler carried inside the circuit or its job, agree with the exact value?
- which way does the window's shrink lean against the circuit's total over the kept qubits?
- beside: does the readout change between the head and the tail of the job?
The raw M, W and S are read and reported as on 11-23 to 11-26.

## Circuits

- The 11-25 job unchanged (`build3 --smirrors sc --pairs-t 1:7 3:7 4:9`): A0, A1, A2, t = 1, 3, 4, seed **20261124**;
  **7 pairs at t = 1 and 3, 9 at t = 4**; one |0> mirror and two string mirrors (s00, c00) per (arm, t); 169 circuits.
- **6 readout circuits** on the t = 4 cone's 22 physical qubits (positions 12 to 33), each the string prepared with X
  alone, a barrier, then measured at once in the user records' label order (as 11-26):
  - at the head of the job: s00 and c00 (records `a_readout_s00_head`, `a_readout_c00_head`);
  - at the tail: s00, c00, s01, c01 (records `z_readout_*_tail`).
  psf-os 0.3.3 orders a job's pubs by its records' file names (`job.assemble`, sorted), so `a_` sorts before the
  sentinel (`ksent_`) and every user record (`p2d_`), and `z_` after them. build5 reads the assembled order and stops
  unless the head pair is pubs 0 and 1 and the tail four are the last four.
- No floors; no mid-circuit measurement, no delay (nothing to park). **175 circuits** (169 + 6; the 11-26 job's 4 readout
  circuits are replaced by these 6).

## The rulers (rule 3; written before the data)

As 11-26 (`prereg/ohm_ruler4_night_2026-11-26.md`, "The rulers"), with one change in e_q:
- **e_q = the mean of the head pair's and the tail pair's odd parts**, each (Z_s00,q - Z_c00,q) / 2 x (1 - 2 b_s00,q);
  its shot variance (var_head + var_tail) / 4 per qubit, summed over the window with the qubits taken as independent.
  Without noise e_q = 1; a readout that changes during the job enters the ruler at its mean over the job.
- **(de)**, per window qubit rho_q = sqrt(m_q e_q): judged. **(a')** at tau = 0.3: judged (read at t >= 3). The
  direction with rho_a': judged; with rho_a: beside. **(e)** = mean of e_q over the window: beside. (a), (b), (c), (d)
  as 11-25 (score3, unchanged); (b') beside.
- Words per cell as 11-26: AGREES when |d| < t_{0.975,K-1} SE (rule 4: 2.447 with K = 7, 2.306 with K = 9), DIFFERS
  otherwise, NOT READ when SE = 0 (rule 5) or as 11-26 writes; the 2 SE word beside.

## What the dry runs expect (fixed before the data)

The fifth night's job is the fourth night's with its readout circuits moved; no gate changed, so the fourth night's
dry runs carry over. Per ruler and t, the share (%) of cells that AGREE at the t quantile in each dry-run case
(workplace: none, the readout faults ro1, ro2, bo04, 2026-11-26; the workplace VS: dep, damp, rop2, 2026-11-26), and
the class by a rule fixed here: **EXPECTED TO AGREE** when the share is at least 85 % in every case; **EXPECTED TO
DIFFER** when it is at most 15 % in every gate-noise or damping case (dep, damp, rop2); **MIXED** otherwise. Written by
`notes/ohm_ruler5_2026-11-27/expect5.py` (its --check finds every row below); `-` where a case was not run (t = 4
with damping).

| ruler | t | none | ro1 | ro2 | bo04 | dep0.01 | dep0.02 | damp0.005 | damp0.01 | rop2 | class |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (de) | 1 | 94 | 92 | 98 | 96 | 97 | 93 | 97 | 93 | 97 | EXPECTED TO AGREE |
| (de) | 3 | 96 | 96 | 96 | 94 | 97 | 93 | 100 | 93 | 100 | EXPECTED TO AGREE |
| (de) | 4 | 95 | 98 | 98 | 100 | 89 | 100 | - | - | 89 | EXPECTED TO AGREE |
| (a') | 3 | 96 | 94 | 94 | 98 | 0 | 0 | 3 | 0 | 0 | EXPECTED TO DIFFER |
| (a') | 4 | 95 | 96 | 96 | 98 | 56 | 100 | - | - | 67 | MIXED |
| (d) | 1 | 94 | 92 | 92 | 96 | 97 | 93 | 97 | 93 | 97 | EXPECTED TO AGREE |
| (d) | 3 | 96 | 48 | 8 | 94 | 97 | 93 | 100 | 93 | 90 | MIXED |
| (d) | 4 | 95 | 42 | 12 | 100 | 89 | 89 | - | - | 89 | MIXED |
| (e) | 1 | 94 | 94 | 96 | 96 | 97 | 97 | 93 | 87 | 97 | EXPECTED TO AGREE |
| (e) | 3 | 96 | 96 | 92 | 94 | 0 | 0 | 0 | 0 | 0 | EXPECTED TO DIFFER |
| (e) | 4 | 95 | 100 | 98 | 100 | 0 | 0 | - | - | 0 | EXPECTED TO DIFFER |

- (a') at t = 3 AGREES in 0 to 3 % of the cells under every gate-noise or damping case (0 of 30 in four of five): it
  is not a ruler for t = 3. Its use is at t = 4, to leave out the qubits outside the window that fail badly there (the
  11-25 and 11-26 records: 101 to 104); there it is MIXED.
- (de) is EXPECTED TO AGREE at every t, so a (de) DIFFERS on the device reads against the dry runs: the device holds a
  fault none of the illustrative noises holds (11-26: A1 t = 3 and A2 t = 3 would have read so).

score5 writes, per judged cell, the class and table D's reading beside the word.

## Beside, never judged

- **The readout at the head and the tail**: per qubit, e_q at the head, at the tail, tail minus head with its shot SE
  (a change during the job, on the user's own qubits, about a minute apart on 11-25's timing), and at the tail the
  s01 / c01 pair minus the s00 / c00 pair (the neighbours' states).
- **(e)**, the readout ruler, its words and d per cell (table C's (e) rows, read beside).
- **tau 0.2, 0.3, 0.4**: (a')'s and (b')'s words at each tau, with the qubits left out (judged at 0.3).
- **(de) against (d)**, a reading row, not a prediction.
- **`results/<night>/qubits.csv`**, one per night, one row per (arm, t, chain position), with the 11-26 columns
  (device, calibration_time, copy_drow, arm, t, position, physical, in_window, mirror_z, m_q, r_q, e_q,
  left_out_at_tau, MIRROR_LOW, R_LOW, R_HIGH) and three more:
  - e_head, e_tail: the head and tail pairs' e_q (empty off the t = 4 cone)
  - r_over_e: r_q / e_q where both are present and e_q > 0 (a qubit's shrink on the test against its readout's: near
    1, the readout explains the qubit's shrink; well below 1, the gates do)
  **R_LOW and R_HIGH are tested at t >= 3 only** (where the window has a pooled r; at t = 1 they read False), as the
  11-26 tool does. Values to 3 decimals.
- 11-25's beside values (order, growth, smallest difference, (b'), outlying positions, sentinel) as declared then.
- **The two devices side by side** (after the sixth and seventh nights; read only, never judged), by the owner's pairing
  rule of 2026-11-30:
  - pairs: fez 11-26 (173 circuits) with the sixth night (175); kingston 11-27 (175) with the seventh night (175). The
    173- and 175-circuit jobs hold the same 169 circuits (gates, mirrors, string mirrors) and differ only in their
    readout circuits; 11-25 (169 circuits, no readout) stands in its own column;
  - values made from the common 169 circuits (raw M and W, rulers (a) to (d), (a') and (b'), the direction, the
    one-factor word, the qubits left out at tau) are paired as they are;
  - values made from the readout circuits ((e), (de), (de) against (d), the readout's tail minus head) are paired too,
    marked "readout circuits differ" in the fez pair (11-26: one readout pair, 4 circuits; the sixth night: 6
    circuits, s00 / c00 at the head and the tail); the kingston pair carries no mark;
  - per cell: each ruler's d, t width and word; per device: the mean over its two nights and the difference between the
    nights against its shot-noise SE. The workplace VS's `tools/ruler_nights_side.py` writes it.
  - counting (added 2026-12-01, before this night's data): where nights are counted (how many (cell, ruler) have the
    nights' difference beyond the shot error at p < 0.05, analysis D's chi2; the median difference over the shot
    error), **only the eight basic rulers are counted: (a), (b), (c), (d), (d1), (e), (de), (a')**; the tau and
    outside versions ((b'), and (b), (c), (d), (d1) at tau) are set in the table but not counted, since on a night with
    no qubit left out they repeat the basic ruler's value. Never judged.
  - a note for reading the counting (added 2026-12-01; not a threshold and not a test): in 20 runs of the seventh
    night's job without noise (`notes/dry7_2026-12-01/`), two runs read as two nights set on average 0.58 of the 9
    cells beyond the shot error (none in 102 of 190 pairs), the rows coming in blocks of 6 to 8 because every ruler
    shares the raw W's shot noise; and the t-quantile word was DIFFERS in 5 to 7 % of the cells. On a device each ruler
    carries its own noise too, so the blocks may split (guess, not measured).
- **Pooled over two nights** (added 2026-12-01, before this night's data; never judged):
  - for fez, 11-26 with the sixth night: per cell (A0 to A2, t = 1, 3, 4) and per ruler whose d both records hold
    (rulers (a) to (d) of scores3.json; (de), (a') and (e) of scores4.json / scores5.json), the mean of the two nights'
    d, `d_pooled` = (d1 + d2) / 2; its error, `d_pooled_se` = sqrt(se1^2 + se2^2) / 2, from each record's shot SE (se,
    not the t width); and `d_pooled_over_se` = d_pooled / d_pooled_se (empty when the error is 0);
  - no word is given: no AGREES, DIFFERS or any other judgement is made from these columns;
  - the rulers made from the readout circuits ((e), (de)) carry the mark "readout circuits differ", as in the pairing
    rule above (11-26: 4 readout circuits; the sixth night: 6);
  - the same columns for kingston, 11-27 with the seventh night (2026-11-30), are set in the same table and marked
    **"beside, chosen after the data"**: the seventh night's record was seen before this reading was written down;
  - the formula above is the declaration; the side tool (`tools/ruler_nights_side.py`, columns of the same names)
    is the means; if the tool cannot write them, they are computed from the two records' scores files by this formula.

## Job and seconds (2.6 s + 0.000269 s x circuits x shots; psf-os's model beside; 11-27 ran 175 circuits in 49 s)

| plan | pairs (t = 1, 3 / t = 4) | mirrors | readout | circuits | shots | seconds (formula) | psf-os model | check |
|---|---|---|---|---|---|---|---|---|
| 11-26 as declared | 7 / 9 | 9 + 18 | 4 | 173 | 1000 | 49.1 | 55.9 | check4 ALL PASS |
| **readout at the head and the tail** (declared) | 7 / 9 | 9 + 18 | 6 | **175** | 1000 | **49.7** | **56.5** | check5 ALL PASS |

Built for this draft on the 11-26 ibm_fez record (`results/ohm-ruler4-night-2026-11-26/fetch_in/ibm_fez/dev`) with the sealed 9-pair answers of 11-25:
175 circuits, the readout pubs at 0, 1 and 171 to 174; check5 ALL PASS (rule 6 below).

## Device and placement (no quality number)

**ibm_fez, fixed.** The chain by `gpu/hub_build.py`'s rule on ibm_fez; no error number is read; the calibration time is
written into qubits.csv as a time only. On 11-24 to 11-26 the rule put the chain on copy drow 4; if it puts it elsewhere tonight, OR6-2 is NOT READ. psf-os is not changed. If ibm_fez does not build, no run.

## Answers (sealed), pre-run check

- The 11-25 sealed answers (9 pairs, sha256 e581df9d4fbb99ca219f3beb1e3efbf6b2d34be0477d32fc7bf51071207497ac): the same
  circuits, nothing new is sealed. The readout circuits' answers are their strings.
- `check5 OUT ANS`: check3, then every readout circuit noise-free equal to its string within 1e-9. ALL PASS or no run.

## Verdicts (`score5 OUT ANS --tau 0.3`)

Per cell, over its K pairs:
- raw M, W as 11-24 (READS at a ratio of 0.5 or below);
- rulers (a), (b), (c), (d) as 11-25 (scores3.json); (de), (a') (scores5.json): AGREES / DIFFERS / NOT READ (t quantile;
  2 SE beside), each with its class and table D's reading; (e) beside;
- one factor on the window (t >= 3), as 11-24;
- the direction with rho_a' (t >= 3);
- OR6-1, OR6-2;
- beside, as listed above, and qubits.csv.

## Reading tables (fixed before the data; every combination on one row; each row reads on its own conditions)

Tables A and B as 11-25 (rulers (a) to (d), and the direction with ruler (a) for the beside row). Table B's rows are
read with (a') in the place of (a) for the judged direction:

| direction | ruler (a') | reading |
|---|---|---|
| WINDOW SHRINKS LESS | DIFFERS | the window keeps more of its odd part than the kept qubits' total: that total overstates the window's shrink |
| WINDOW SHRINKS LESS | AGREES | the window keeps more than the kept qubits' total, within what ruler (a')'s word can see |
| WINDOW SHRINKS MORE | DIFFERS | the window loses more of its odd part than the kept qubits' total: that total understates the window's shrink |
| WINDOW SHRINKS MORE | AGREES | the window loses more than the kept qubits' total, within what ruler (a')'s word can see |
| NOT SEEN | DIFFERS | no lean between the window and the kept qubits' total is seen, yet that total does not carry the window's shrink: read with the one-factor word |
| NOT SEEN | AGREES | the window and the kept qubits' total shrink alike |

Table C, the readout rulers and (a') (per cell; each ruler on its own rows; the (e) rows are read beside):

| ruler | word | reading |
|---|---|---|
| (e) | AGREES | the readout's shrink on the window carries the window's shrink |
| (e) | DIFFERS | the readout's shrink on the window does not carry the window's shrink |
| (e) | NOT READ | no scatter (rule 5) |
| (de) | AGREES | the string mirrors with the readout's half put back carry the window's shrink |
| (de) | DIFFERS | the string mirrors with the readout's half put back do not carry the window's shrink |
| (de) | NOT READ | no scatter (rule 5), or a mirror or readout value not positive |
| (a') | AGREES | the circuit's total over the kept qubits carries the window's shrink |
| (a') | DIFFERS | the circuit's total over the kept qubits does not carry the window's shrink |
| (a') | NOT READ | fewer than half of the circuit's qubits kept, or no scatter (rule 5) |

Reading row, beside (not a prediction), (de) against (d) per cell:

| (de) against (d) | reading |
|---|---|
| SMALLER | |d| of (de) below |d| of (d): the readout would explain part of (d)'s gap |
| NOT SMALLER | |d| of (de) not below |d| of (d): the readout does not explain (d)'s gap |

Read together (beside, never a word): (e) AGREES with (de) DIFFERS points to a shrink in the readout alone; (de)
AGREES with (e) DIFFERS points to a shrink in the gates that the string mirrors carry; both DIFFER, to neither.

Table D, a judged ruler's word against the dry runs' expectation (per cell; the class from the table above):

| class | word | reading |
|---|---|---|
| EXPECTED TO AGREE | AGREES | as the dry runs expect |
| EXPECTED TO AGREE | DIFFERS | against the dry runs: the device holds a fault that none of the dry runs' illustrative noises holds |
| EXPECTED TO DIFFER | AGREES | against the dry runs: the gates shrank the signal less than the dry runs' gate noise, or not at all |
| EXPECTED TO DIFFER | DIFFERS | as the dry runs expect under gate noise or damping |
| MIXED | AGREES | within what the dry runs allow |
| MIXED | DIFFERS | within what the dry runs allow |

## Predictions

- **OR6-1: the raw W READS at t = 3 in every arm** (A0, A1, A2). Held if the raw W's word is READS in all three cells.
  Grounds: the same prediction held on all four Ohm ruler nights, three on ibm_fez (OR-1 11-24: 0.050, 0.119, 0.261;
  OR3-1 11-25: 0.059, 0.109, 0.243; OR4-1 11-26: 0.071, 0.158, 0.313) and one on ibm_kingston (OR5-1 11-27: 0.033,
  0.067, 0.118).
- **OR6-2** (OR5-2 repeated): if the sixth night is placed at copy drow 4, physical 101, 102, 103 and 104 sit below tau
  = 0.3 on the t = 4 |0> mirror in all three arms. Held if all twelve values (4 qubits x 3 arms) are below 0.3; NOT
  HELD otherwise; NOT READ at another copy, or if a qubit is not on the t = 4 cone. Read from score5's OR5-2 field,
  whose rule (ibm_fez, drow 4, 101 to 104, tau 0.3) is this prediction's word for word. Grounds: on fez, 102 and 104
  below tau in every arm on three nights (11-24, 11-25, 11-26), 101 and 103 on two (11-25, 11-26; on 11-26 the largest
  of the twelve was 0.29, 101 in A2); not read on 11-27 (kingston).
- No other prediction.

## Dry runs

None new: the job, the tool and the arguments are the fifth night's, whose dry runs (`notes/ohm_ruler5_2026-11-27/`,
`notes/ohm_ruler4_2026-11-26/`) and expected-word table carry over unchanged. Rule 6 is run on this draft (below).

## Device procedure (home)

As 11-27: GitHub first (VPN ON), push the declaration. Then the device (VPN OFF), from a fresh notebook clone at the
declaring commit, with psf-os 0.3.3 (e652257) on PYTHONPATH and the sealed answers (9 pairs) outside the repository:
```
python gpu/daily_fetch.py OUT/fetch_in
python gpu/ohm_ruler_night.py pick OUT/fetch_in/queue.json > OUT/pick_rule.txt   # recorded only; DEV is fixed below
DEV=ibm_fez
python gpu/ohm_ruler_night5.py build5 OUT/fetch_in/$DEV/dev OUT/or6 ANSWERS_SEALED OUT/or6_answers --pairs-t 1:7 3:7 4:9
python gpu/ohm_ruler_night5.py check5 OUT/or6 OUT/or6_answers                  # ALL PASS, or no run
python -m psf_os submit --job OUT/or6/job ; python -m psf_os collect --job OUT/or6/job --wait-min 20
python gpu/ohm_ruler_night5.py score5 OUT/or6 OUT/or6_answers --tau 0.3
```
`score5` writes scores3.json first, then scores5.json and qubits.csv; copy qubits.csv to `results/<night>/qubits.csv`.
The `pick` line (added 2026-12-01) only records in `pick_rule.txt` what the declared pick rule of the fifth night
would have chosen from tonight's queue; it is used neither in any verdict nor in choosing the device, which is fixed by
the next line. If ibm_fez does not build, or check5 is not ALL PASS, no run (no other device). Rule 6: before the push, this block was
run word for word on a try-build (`tools/procedure_dry.py`, the 11-26 ibm_fez record, the sealed 9-pair answers):
`notes/ohm_ruler67_2026-11-30/procedure_dry_night6_workplace.txt`; again on 2026-12-01 with the `pick` line added
(PASS 4, FAIL 0, SKIPPED 3): `notes/ohm_ruler67_2026-11-30/procedure_dry_night6_workplace_2026-12-01.txt`. Again at home on the declared text:
`notes/ohm_ruler67_2026-11-30/procedure_dry_night6_home.txt`. The run script is home's 11-27 form (it checks out the
declaring commit and checks psf-os e652257) with the device fixed and "no run if it does not build" added, made by home
on the day; the workplace's `notes/ohm_ruler67_2026-11-30/run_ohm_ruler6_night_DRAFT.sh` is kept for reference only.

## Two nights, then stop

The sixth (ibm_fez) and seventh (ibm_kingston) nights are the last Ohm ruler nights, whatever they show (the owner,
2026-11-29). No eighth night is drafted from their records; the side-by-side table and paper 12 read them.

## Limits

- One device night per declaration; two nights per device at most in this design, so the side-by-side table is
  read beside, never as a test.
- The head and tail pairs are a minute apart at most (11-25's two blocks); a slower drift is not in them.
- e_q is a mean over the job: a readout that changes during the job enters (de) at its mean.
- The expected words come from illustrative noises; a device fault outside them (a coherent rotation, a leak, a
  crosstalk that the dry runs do not hold) is what table D's "against the dry runs" rows point to, without naming it.
- (a') keeps the window always; at t = 3 it DIFFERS under any gate shrink (dry runs), so its t = 3 words are expected.
- Not error correction, not post-selection: every shot counts; the rulers are declared before the data.
