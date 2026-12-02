# Paper 12: draft text, version 0 (workplace, 2026-11-30; the seventh and sixth nights filled in 2026-12-01; introduction, method, results, limits)

Author: TN Holdings. Working title (one of the three in `outline.md`; the owner chooses): *Rulers Inside the Circuit:
What Raw Quantum Dynamics Carries, and What It Leaves, on IBM Heron*. Every number below is a row of `numbers.md`
(checked by `numbers_check.py --calib-ref HEAD`; `draft_check.py` checks that every decimal in this text is one of
them). The sixth night (12-01) and the seventh (11-30) are filled in.

## 1. Introduction

Raw, unmitigated dynamics on IBM's Heron devices can be read at moderate depth: a result reads when its mean squared
error is at most half the mean square of the exact answer, and on the records of this series that is mostly decided by
the share of the exact pattern the device keeps (paper 9). A result that reads is not a result that is exact. How far it
sits from the exact value is not visible in the result itself; error mitigation estimates it with a model of the noise,
and the provider's calibration map describes the device, not the job.

This paper asks whether rulers made of the job's own circuits, declared before the data and run in the same job, can say
how far a raw result can be trusted, without correcting it. The circuits are the Ohm circuits of this series (12 November): a
40-qubit chain, light-cone circuits for three arms and three depths, and a transfer W across a window whose exact value
is known. On 11-23 (ibm_kingston) the window read in all 24 cells; on the nights that followed (11-24 to 11-26 on
ibm_fez, 11-27 and 11-30 on ibm_kingston, and 12-01 on ibm_fez) a set of rulers was judged against the exact W,
one night at a time, each ruler written down before the night it was first judged on. The seventh night (11-30) ran
before the sixth, because many jobs were waiting on ibm_fez that day; the device of each of the last two nights was
fixed by its declaration, and neither night's reading depends on the order.

What the rulers say is the result, not any corrected value. A ruler AGREES when the window's W divided by it agrees with
the exact W within the t quantile of its scatter; it DIFFERS otherwise. The paper reports which rulers agreed, on which
nights and in which cells, what none of them carried, and how a record of single qubits built from the same circuits
held up from one night to the next and against IBM's calibration. The series' prediction ledger, its re-run of every
record and the full comparison with IBM's calibration are reported in the synthesis paper (TN Holdings,
doi:10.5281/zenodo.24641066, analyses A, E and C) and are cited here, not repeated.

## 2. Method

Dates are written month-day in 2026; 11-24 is 24 November 2026.

**Circuits.** Arms A0, A1 and A2 differ in the window's exact transfer; depths t = 1, 3 and 4. Each test circuit
prepares a string s by a bits-only rule (seed 20261124) and its complement c; their odd part O = (Z_s - Z_c)/2 holds the
transfer, and W = -sum over the window of O / 2 plus a constant. Seven pairs at t = 1 and 3 and, from 11-25, nine at
t = 4. The answers were computed on a classical machine and sealed by hash before each night.

**Rulers.** Each was declared before the night it was first judged on (`prereg/`):
- (a), the circuit's total: the sum of O over the circuit divided by its exact sum.
- (b) and (c): the square root of the |0> mirror's mean, over the circuit and over the window. The mirror is the
  compiled circuit followed by its inverse; it passes the gates twice and the readout once.
- (d): the string mirrors' odd part m_q per window qubit, the square root of its window mean. A string mirror starts
  from the test's own string, so a fault that a |1> suffers and a |0> does not stays in it.
- (e): a readout pair, the strings prepared with X alone and measured at once, its odd part e_q per qubit (beside).
- (de): per window qubit, the square root of m_q e_q. The mirror carries the gates twice and the readout once (m = g^2
  e), the test carries each once (g e), so the square root of m e is g e: (de) puts back the readout's half that a
  mirror's square root leaves out.
- (a') and (b'): (a) and (b) over the qubits kept when an outside qubit's |0> mirror falls below tau = 0.3.

**Words.** For each cell, d is the ruler's W minus the exact W over the pairs. AGREES when |d| is below the t quantile
of its standard error with K - 1 degrees of freedom (rule 4); NOT READ when the error is zero (rule 5). The direction
compares the window's own factor with the kept qubits' total (WINDOW SHRINKS LESS, MORE, or NOT SEEN). The reading of
every word was fixed in tables before the data. Before each declaration was pushed, its device procedure was run word
for word on a try-build (rule 6).

**Placement and cost.** psf-os 0.3.3 placed every chain from the coupling graph and the failed elements alone; no
calibration number was read. The jobs ran 173 circuits in 48 s on 11-26 and 175 circuits in 49 s on 11-27 and again
on 11-30, where the chain sat on the same physical qubits as on 11-27 (copy drow 0), and 175 circuits in 48 s on
12-01, on fez copy drow 4 as on 11-24 to 11-26. The fifth
night placed one readout pair at the head of the job and another at its tail, so their difference reads a change during
the job on the user's own qubits.

**Dry runs.** Before each night the rulers were run on the night's own job under illustrative noise written by hand
(readout faults, gate depolarizing, damping; and, beside, a fixed ZZ rotation after every CZ), never fitted to a
device. From them each judged ruler carried an expectation per depth (fifth night): (de) was expected to agree at every
depth, (a') to differ at t = 3 under any gate noise.

**Checks of the record.** Every night was scored again from its raw counts by an independent script; the largest
difference was 3.3e-16 on 11-24, 5.7e-14 on 11-25, 1.1e-16 on 11-26, 7.1e-15 on 11-27, 3.6e-15 on 11-30 and 5.6e-17
on 12-01, with no word changed.

## 3. Results

### 3.1 The raw window

The vanity numbers first: the window read in 24 of 24 cells on 11-23, and the raw W read at t = 3 in every arm on every
ruler night (OW-1 held, 0.011 / 0.028 / 0.048; OR5-1 held, 0.033 / 0.067 / 0.118; OR7-1 held, 0.033 / 0.072 /
0.146; OR6-1 held, 0.060 / 0.128 / 0.255). On 11-26, 17 of 18 raw cells read; on 11-27, 11-30 and 12-01 all 18 cells
read.

The essence numbers beside them: the raw W stays above the exact value by +0.142 to +0.467 at t = 3 and 4 on 11-24,
+0.153 to +0.337 on 11-25, +0.130 to +0.224 on 11-27, +0.129 to +0.236 on 11-30 and +0.155 to +0.336 on 12-01, each
beyond 2 SE on 11-30 and 12-01. On 11-26 the cell A2 t = 4 stopped reading (raw M 0.529, W 0.526); on 12-01, on the
same device and qubits, it read (0.428, 0.432).

### 3.2 Which ruler carries the window's shrink

The circuit's total (a) differed in every cell where it was read on 11-24. On 11-25, at t >= 3, the string mirror (d)
agreed in five of six cells, the window mirror (c) in five, the circuit mirror (b) in three and (a) in two. On 11-26 the
readout-corrected (de) agreed in four of six and (a') in two; on 11-27, on another device, (de) agreed in five of six
and (a') in three, with no qubit left out at tau 0.3, so that (a') was (a) that night. On 11-30, on the same device and
qubits, (de) agreed in five of six (it differed at A2 t = 3, d +0.022 against the width 0.019) and (a') in three
(the three at t = 4), with no qubit left out; the readout ruler (e) agreed in none. The two kingston nights are
set side by side here, not compared. On 12-01, back on fez and its copy of 11-24 to 11-26, (de) agreed in all six
cells at t >= 3, as did the string mirror (d), and (a') in five (it differed at A2 t = 3, d +0.057 against the width
0.018); (e) agreed in none.
(a') left out physical 101 to 104 in every cell at t = 4, so that there (a') was not (a), which differed in all three.
The widths of (de) were wide that night, 0.041 to 0.057 at t = 3 and 0.045 to 0.089 at t = 4, against 0.016 to 0.025
and 0.031 to 0.039 on kingston on 11-30; six agreements within wide widths are not six agreements within narrow
ones.

### 3.3 The readout's half

A mirror's square root takes out half of the readout's shrink; (de) puts it back. In the dry runs, under a one-sided
readout fault of 0.02, (d) agreed in 43 of 96 cells and (de) in 93. On 11-26 (de)'s |d| was below (d)'s in all six cells
at t >= 3; on 11-27 in four of six, and on 11-30 in four of six. The readout pairs at the head and the tail of the job
agreed within 2 SE on all 22 cone qubits on 11-27 and again on 11-30 (largest difference -0.015). On 12-01 (de)'s |d|
was below (d)'s in all nine cells, and the head and tail agreed within 2 SE on 20 of 22 qubits (outside: +0.046,
SE 0.021, at one qubit, and -0.025, SE 0.011, at another).

### 3.4 What the rulers leave at t = 3

At t = 3 the rulers' d leans positive, but not uniformly. On 11-26 it was positive for every ruler and arm (+0.021 to
+0.110 for (a) to (d), (de) and (a'); higher for (d1) and for the readout ruler (e)); on 11-24 ruler (a) was negative
in every arm, and on 11-25 rulers (a) and (b) in some arms. On 11-27 (de) was +0.023,
-0.004 and +0.003 in the three arms, and (b) +0.042, -0.032 and +0.006; on 11-30, on the same qubits, (de) was +0.006,
-0.004 and +0.022, (b) +0.052, -0.036 and +0.017, and (a), (c), (d), (a') and (e) were positive in every arm (+0.011
to +0.154). A fixed ZZ rotation after every CZ, in the dry
runs, moved (de) to the negative side (-0.008 and -0.034 at the two rotation angles), opposite to the device; it does
not explain the lean. Guess (not measured): a shrink tied to the light cone's own waits or spectators, which the mirrors
do not hold. Whether the lean belongs to the device is read from the two nights per device with the same gates, beside
(kingston: 11-27 and 11-30, both above; fez: 11-26 and 12-01). On 12-01 d at t = 3 was positive for every ruler in
every arm again, (de) +0.011, +0.038 and +0.033. Pooled over the two nights of each device (beside; for fez declared
before 12-01's data, for kingston chosen after the data), (de) at t = 3 was +0.017, +0.038 and +0.041 on fez (shot
errors 0.014, 0.011, 0.014) and +0.015, -0.004 and +0.013 on kingston (0.005, 0.008, 0.006); over its shot error,
1.145, 3.329 and 2.959 on fez and 3.204, -0.547 and 1.995 on kingston. The two fez nights sent different readout
circuits (4 on 11-26, 6 on 12-01), so fez's pooled (de), which is made from them, joins two readout layouts. These
pooled values are set side by side, not compared.

### 3.5 The direction

The direction compares the window's own factor r with the total of the kept qubits. Measured against the circuit's
total (rho_a), the window seemed to shrink less than the total at t = 4 in every arm on 11-25. With the badly failing
outside qubits left out of the total (rho_a', judged from 11-26), the window shrank more than the total at t = 3 in every
arm on 11-26 and on 11-27, and no lean was seen at t = 4 where rho_a had read LESS on 11-26 (A1, A2); on 11-30 they were MORE at t = 3 in every arm and NOT SEEN at t = 4, with rho_a' and rho_a alike. Guess (not
measured): the lean at t = 4 with rho_a came from the few outside qubits that pulled the total down (on fez, 101 to
104); the lean at t = 3 is the window's own. On 12-01, with rho_a', the window shrank more than the total at t = 3
in A1 and A2 (not seen in A0) and no lean was seen at t = 4; with rho_a, beside, it seemed to shrink less at t = 4 in
every arm, where (a') had left out 101 to 104.

### 3.6 A record of single qubits

The rulers' circuits give, per night, a row per qubit (`qubits.csv`). On fez the record predicted the next night: OR4-2
held, physical 104 and 102 below tau on the t = 4 mirror in every arm, the third night running. The record also shows
that a low mirror and a low r are two facts: on 11-26 qubit 104 had mirror 0.05 at t = 4 (A0) while its own factor on
the test was r 0.846 and its readout e 0.989. On kingston no row's mirror was low on either night; r / e lay between
0.848 and 0.996 at t >= 3 on 11-27 and between 0.708 and 1.000 on 11-30 (the lowest two at one outside qubit, physical
41, at t = 4). On fez the record predicted again: OR6-2 held on 12-01, all twelve values of 101 to 104 on the t = 4
mirror below tau (the largest 0.218); 102 and 104 have now been below tau on four fez nights running, all four
qubits on three.

### 3.7 Against IBM's calibration

The comparison was made after a memo fixed before any calibration number was read (synthesis paper, analysis C, where
it is reported in full). Two of its counts bear on the rulers. IBM's CZ column marked our mirror findings at 2.29 times
chance and its readout column marked fez's at 2.48 times; and IBM marked no column for fez's qubit 104, which our
mirrors found 68 times. A calibration map describes the device's level; the in-job record points at the qubit.

### 3.8 The record's own checks

The independent re-counts agreed with every night's score (section 2), and each check corrected sentences of the night's
README before it was final. On 11-27 the sentinel's ring overlapped the user's qubits (overlap 8), and on 11-30 the
same eight. On 12-01, on fez, it was DEAD and off the user's qubits, as on the earlier fez nights.

## 4. Discussion

**What an in-job ruler is.** A ruler here reads; it does not correct. Its word says whether dividing by it would have
reached the exact value within the night's own scatter, and the reading tables fixed before the data say what each word
means. A word set against the dry runs' expectation adds one more reading: a (de) that differs where the dry runs expect
it to agree points to a fault none of the illustrative noises holds, without naming it.

**What a mirror cannot see.** Every mirror ruler shares one blind spot: an error that cancels in U U^dagger never reaches
it. The dry runs with a fixed ZZ rotation did not reproduce the device's lean at t = 3 (section 3.4), so that error is not
its explanation here; the lean stays unexplained, and the blind spot stays a limit of the rulers.

**Maps and in-job records.** IBM's calibration describes a device's level and changes from day to day; the rulers'
per-qubit record describes the qubits a job actually met, in the same job. They answer different questions, and the
comparison (synthesis paper, analysis C) shows where they part: qubits our mirrors find again and again that the map
does not mark.

**Toward an operating layer.** The rulers need only the compiled circuit, its inverse and a few readout circuits, so they
can travel with any circuit an operating layer places (`notes/psfos_direction_2026-11-27/`, a proposal; nothing built).

## 5. Limits

- Two devices and one placement on each (fez copy drow 4, kingston copy drow 0); one circuit family; 7 to 9 pairs per
  cell. The device change of 11-27 came from the declared pick rule; the last two nights fix the device. On 11-30 the
  pick rule would also have chosen kingston, and on 12-01 fez, so those records alone cannot tell the fixed device from
  a pick; the run scripts are kept with the records (on 12-01 the pick rule's choice was recorded only).
- The rulers' worth is read night by night; the dry runs' noises are illustrative and never fitted.
- An error that cancels in U U^dagger is invisible to every mirror ruler; the lean at t = 3 is not explained.
- At t = 1 on 11-30, in A1 and A2, (c) and (d) differed by +0.009 to +0.011 (widths 0.009 to 0.010) and (e) by
  +0.012 (widths 0.011 and 0.009) while (de) agreed, against the dry runs' expectation for (d) and (e) (on 11-27 every
  ruler agreed at t = 1, and on 12-01, on fez, every ruler agreed at t = 1 again); these are beside values, not
  judged words.
- Shot noise alone, beside: in 20 runs of the seventh night's job without noise (only the shot seed changed), the
  t-quantile word was DIFFERS in 5 to 7 % of the cells (a second set of 20 runs, by the workplace VS with other seeds,
  gave 10 % at t = 1, within what 20 runs can give), and two runs read as two nights set on average 0.58 of the 9
  cells beyond the shot error, the rows coming in blocks because every ruler shares the raw W's shot noise. No run had
  two t = 1 cells DIFFER, and 500 further runs of the t = 1 circuits alone put the spread of d at 1.05 times its SE, so
  the 11-30 t = 1 pattern is not what shot noise alone readily gives.
- The calibration comparison is beside: counted after the records, with its memo fixed first; it decides nothing.
- Predictions: 78 declared to 12-01, 57 held, 20 failed, 1 not read; the ledger over the whole
  series is the synthesis paper's analysis A.
- Not error correction and not post-selection: no shot is discarded, and no ruler corrects a result.
