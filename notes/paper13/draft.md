# Where the Loss Sits: A User-Side Diagnosis on IBM Heron Without the Calibration Map

Author: TN Holdings (as papers 11 and 12; the owner's decision 9 of 2026-12-16).

DRAFT (body text, from `outline.md`), workplace 2026-12-16, revised 2026-12-17 (twice). Every
number below is in `numbers.md`, which `extract_numbers.py` makes from the committed records; declared words are quoted
as declared; what lies outside a declaration is marked "beside, not declared"; guesses are marked "guess, not
measured". Figures 1 to 10 come from `make_figures.py` and tables 1 to 11 from `make_tables.py`, numbered in the order
the text first names them; `make_tex.py` builds `paper13.tex` from this file (the lines above the abstract are not
part of the paper).

## Abstract

On ibm_fez (IBM Heron), with only the coupling graph and the lists of failed qubits and couplers, we placed a loss seen
on a mirror circuit by a sequence of declared nights, each fixed in git before its data. Idle time did not explain it
(DD changed nothing on the mirror while it did act on the same qubits); one coupler, 102-103, stood apart; a scan of
every working coupler in one job of 15 circuits, charged 18 s, found it again among 173 edges, and found it again on a
second night with 37 of the 43 most-falling edges kept. Running a 12-qubit mirror in its two orders, U then U-dagger and
U-dagger then U, gave a difference at all six places and depths, up to -0.199, although the two orders take the same
gates and length; two explanations are set side by side and neither is chosen. The same mirrors run with and without
a Pauli twirl around every CZ, in one job, lost 1.06 and 0.83 of that difference at the two places (beside, not
declared), near a computation with a coherent turn on every CZ (0.96, 0.92) and unlike one with errors per step, which
the twirl does not touch; one place kept -0.0348. Avoiding the listed edges kept more than running through them (D +0.041, SE 0.0012), about half of what a model gave. No calibration number was read.

## 1. Introduction

Paper 12 [6] left an open item: on its sixth Ohm ruler night, physical qubits 101 to 104 read low on the t = 4 |0> mirror,
and the record could not say whether waiting, readout or gates did it. The question here is narrower than "how good is
the device": can a user, with the coupling graph and the failed lists only, place such a loss without the calibration
map? Each night below answers a narrower question than the one before, and each was declared before its data.

Related work. Choosing qubits by how well a forward-and-back circuit returns is prior work (Peters et al. [1]); the
scan of section 5 belongs to that family, and what this paper adds is only the way it was done here: declared before
the data, every working coupler in one job, no calibration number read. Mirror-shaped folding is run in one order on
the same device by Harris et al. [2]; whether the order difference of section 6 enters such folding has not been
measured here (guess, not measured), and the work is cited as a reason to run both orders, not as a claim about it.
Reading a run from its own executed record has background in Martiel et al. [3]. How errors grow when forward-and-back
is repeated is a theory question treated by Liu and Zhang [4]; it is used once, in section 6.

## 2. Method

Every night was declared in git before its data (the declaration file and its commit), with answers sealed where a
night had answers. The device's own dynamical decoupling and twirling were off in SamplerV2 (each night's
`job/submission.json`). Standard errors are binomial; words are fixed before the data and read at 2 SE; the queue rule
was read at the fetch, and a night whose queue was over its limit was not sent. A second hand with its own code
re-read each night (one of the project's two second hands), and `reproduce.py` re-scores the records from their raw counts.

## 3. The DD night (2026-12-03): idle time is not the cause

The first declaration stopped at its queue rule (ibm_fez pending 3 against a limit of 2): no run. The second ran 350
circuits x 1 000 shots in two interleaved arms, without and with DD. DQ1 (the t = 3 lean) and DQ2 (qubits 101 to 104 on
the t = 4 |0> mirror) read NO CHANGE SEEN everywhere (table 1; for example q104 +0.033 (0.026)). As declared, NO CHANGE
SEEN in DQ2 points away from idle time as the cause. The text does not say that DD "does not work": the next night shows
DD acting on these qubits.

## 4. The split night (2026-12-04): waits move every qubit, and one coupler stands apart

35 circuits x 4 000 shots, charged 39 s. SQ-A: all four qubits read MOVES WITH THE WAIT (|1> relaxes over 2 tau_M;
+0.169 to +0.397). SQ-B: all three edges read FALLS WITH CZ, 102-103 by d +1.163 (0.012) against +0.090 and +0.028
(table 2, figure 1). SQ-A': RAISED BY DD on 101, 103 and 104 (NO CHANGE SEEN on 102), so DD acts on these qubits, and the DD night's NO CHANGE SEEN on the mirror says the mirror's low
values do not come from what DD removes. Beside, not declared: 102-103's ends pass below zero at k = 16, which a loss of
signal alone does not do (guess, not measured).

## 5. The edge scan (2026-12-07): every coupler, one job

15 circuits x 4 000 shots, 173 working edges in 5 groups, k = 0, 4, 16; charged 18 s. ES-1 held: 102-103 FALLS WITH CZ
and is NEGATIVE AT K (d +1.112 (0.012), mean <Z> at k = 16 -0.2015). FALLS WITH CZ on 134 of 173; NEGATIVE AT K on
63-64, 102-103, 27-28; d from -0.491 to 1.218, median 0.035 (table 3, figures 2 and 3). The second hand agreed on all
173 edges. Beside, not declared: six edges have d below 0 by more than 2 SE, four of them sharing qubits 57 and 82; on
82-83, 83 falls (+0.707 to -0.323) while 82 rises (-0.414 to +0.794), so the edge's mean does not fall (figure 4). The list of
edges to avoid has 49 edges ((a) 3, (b) 43, (c) 10); rule (c) was added after the data, for placing circuits only.

## 6. The three questions and the arrow-phase test

Placement avoided reasons (a) and (b) of the 2026-12-07 list; a chain could bend.

**Question 3, the arrow night (2026-12-09; 12 circuits, charged 15 s).** Two mirrors on the same 12-qubit chain:
F = U then U-dagger, B = U-dagger then U, U being s symmetric Trotter steps of the transverse-field Ising chain. All
six read BACKWARD FIRST RETURNS MORE (table 4): D = P_F - P_B from -0.030 (0.011) at A, s = 1, to -0.199 (0.011) at B,
s = 2; the sign the same at A and B at every s (beside, declared, no word). The existing theory's SAME BOTH WAYS did
not come out at any s or place. The declaration's own limit stands with it: a device-wide error with a fixed sign would
also give the same sign at both places, and a second device is its control. F and B take the same CZ count, one-qubit
gate counts and length, so the difference comes from the order of the gates, not their amount.

Two explanations, side by side; neither is chosen (figure 5 for (i), figure 6 for (ii)).

- (i) Per step (a model check at home, 6 qubits, density matrix): backward-first is forward-first with every angle
  negated. With the error put once per Trotter step, D stays 0 with relaxation alone or a fixed Z turn alone, and is
  different from 0 with both together, its sign set by the turn's (+0.0023 at s = 2 and +0.0305 at s = 4; the opposite
  with the turn reversed).
- (ii) Per CZ (reproduced in the notebook, 12 qubits, exact state vectors): with a fixed Z turn on both qubits right
  after every CZ and no relaxation at all, D is below 0 at every s, largest at s = 2, the same for either sign of the
  turn (0.05: -0.0206, -0.0775, -0.0193; 0.1: -0.0558, -0.1128, -0.0010 at s = 1, 2, 4). At s = 4 its size does not fit
  the night (-0.085 at A, -0.148 at B). Twirled, D at 0.05, s = 2 goes to -0.0050 (SE 0.0015) over 200 random twirls; beside, the exact average over
  the Pauli pairs (no sampling) is -0.002883 at 0.05 and -0.009349 at 0.1.

Either breaks the circuits' symmetry under time reversal; which one, if either, acts on the device is not settled
here by the computations alone (guess, not measured). The text does not say that time itself has a direction. The
test that tells (i) from (ii) apart as computations, the same circuits with and without twirling in one job, was run on
2026-12-17; it closes this section.

**The arrow-phase test (2026-12-11; 28 circuits x 3 000 shots, charged 24 s; figure 7, table 5).** An added rz(phi) on
question 3's s = 2 mirrors. A: slope -0.255 (0.080) per radian, D MOVES WITH THE PHASE, THE SIGN DOES NOT TURN. B:
-0.155 (0.079), D DOES NOT MOVE WITH THE PHASE, THE SIGN DOES NOT TURN. AP-1 (D MOVES WITH THE PHASE at both places) did
not hold; as declared, B's word is read as "no move seen at this sensitivity". At phi = 0 the night gives question 3's
sign again (A -0.077, B -0.168). Beside, declared: the lines cross 0 at phi = -0.33 (A) and -1.10 (B), outside the range.

**Question 1, the return night (2026-12-10; 18 circuits, charged 21 s; table 6).** All fifteen words read BELOW THE
EXACT. R-1 did not hold: at s = 2 the alternating starts read 0.086 and 0.113 against the exact 0.157. The words are the
existing theory's side. Beside, declared: |00...0> returns more than either alternating start at every s.

**Question 2, the size night (2026-12-11; 26 circuits x 4 000 shots, charged 29 s; table 7, figure 8).** Every Delta
against n = 4 reads MORE LOSS AT LARGER n, the blocks of 4 too (A n = 16 -0.0676 (0.0029), blocks -0.0580 (0.0031);
B n = 16 -0.0666 (0.0025), blocks -0.0216 (0.0025)). S-1 failed: the blocks did not read SAME PER QUBIT. By the
declaration's table these words are what "existing theory with crosstalk between neighbours driven at once" said.
Beside, not declared: the declared mean is over different qubits at different n; the same two qubits followed across n
lose little in A (-0.0135 (0.0039) at n = 16) and much in B (-0.0653 (0.0040)); on the eight block-interior qubits the
whole chain minus the blocks is A -0.0174 (0.0024) and B -0.0698 (0.0023), where independent gate errors alone give
-0.0047 or -0.0027 in a model (home, no device). Qubit 90 read about half 0 and half 1 that night with nothing done to it.

Read apart: the existing theory's plain prediction failed in question 3 only; in questions 1 and 2 the words are its
side's. The text does not join the questions into one reading. On how P_F and P_B themselves fall from s = 1 to s = 4,
the theory of [4] (incoherent errors growing with the rounds, coherent ones first as their square) is set beside them;
it is for an all-to-all model, and whether it holds on Heron's sparse couplers is not known. It is not applied to D.

For users of mirror circuits. The two orders took the same CZ count, gate counts and length, yet P(all 0) differed by
up to 0.20 (B, s = 2: 0.3305 against 0.5295). A reading made with one order alone carries this difference inside it. If
a mirror measures a device, both orders can run side by side in one job and the difference be read beside the mean.
This touches mirror-circuit benchmarks [5], folding run in one order on the same device [2] and the rulers of paper 12;
they are cited as reasons to run both orders, not as claims about those works' results.

**The twirl test (2026-12-17; declared at e7c78eba; a small readout job first, then 128 circuits x 500 shots, charged
20 s; table 8, figure 9).** Question 3's s = 2 mirrors at places A and B, plain and twirled (a random Pauli pair before
every CZ and its image after, the same pairs in F and B, 16 twirls), alternating in one job. TW-1 read PLAIN D NEGATIVE
at both places (A -0.0876 (0.0086), B -0.2005 (0.0073)). TW-2 read TWIRL SHRINKS D TO NEAR 0 at A (twirled +0.0055
(0.0105); twirled minus plain +0.0931 (0.0136)) and TWIRL SHRINKS D, NOT TO 0 at B (twirled -0.0348 (0.0123); +0.1658
(0.0143)). The second hand, with its own code and the record opened last, agreed on every number and word. Beside, not
declared: the plain D stood where question 3 had it (A -0.099, B -0.199 on 2026-12-09), and the twirl took away 1.06 of
the plain D at A and 0.83 at B. Beside, the two explanations as computations, not measurements (figure 9): under (i)
the twirl leaves D as it was, because each Pauli pair sits next to its CZ while (i)'s errors sit after the step (6
qubits: +0.0023 plain and twirled, -0.0023 with the turn reversed); under (ii) it takes away 0.96 (turn 0.05) and 0.92
(turn 0.1) of D, leaving -0.0029 and -0.0093. In these numbers the device's shares taken away (1.06, 0.83) lie near
(ii)'s and far from (i)'s 0. B's remaining -0.0348 is larger than what (ii) leaves at either size and is not accounted
for by either computation. The text does not choose an explanation: the twirl also turns other coherent errors around
the CZ into random ones, and TW-2 cannot say which one it removed (the declaration's limit).

## 7. Two follow-up tests

**The edge scan again, part K (ibm_kingston, 2026-12-09; 15 circuits, charged 18 s; no prediction; table 9).** FALLS
WITH CZ on 148 of 167; NEGATIVE AT K on 37-45 (d +1.236 (0.010)); the list 44 edges ((a) 1, (b) 42, (c) 2).

**Part F (ibm_fez, 2026-12-12; 15 circuits x 4 000 shots, charged 18 s; table 10).** ER-1 held (63-64 +1.177, 102-103
+1.105, 27-28 +0.776, all in the new top quarter). ER-2 held: 37 of the 43 edges kept, p = 0.860 (0.053). FALLS WITH CZ
on 146 of 173; NEGATIVE AT K on 63-64, 102-103, 0-1; the new list 51 edges ((a) 3, (b) 43, (c) 15). Beside, declared:
the qubits below 0.5 at k = 0 moved between the nights (on both: 49, 82, 149). Beside, not declared: the rank
correlation of d between the two nights is 0.73; the two lists share 44 edges, and of the 12 edges in one list only,
5 carry rule (c) alone, 6 rule (b) alone and 1 both (96-103).

**Does avoiding pay (ibm_fez, 2026-12-14; table 11, figure 10).** A small readout job first (2 circuits, charged 4 s):
rule (e) at 0.90 marked 25, 81, 83, 102, 113, 148, and the list became 61 edges ((a) 3, (b) 43, (c) 15, (e) 16, 10 by
(e) alone). The main job (18 circuits x 4 000 shots, charged 21 s) ran the same mirror on three chains avoiding the list
(G) and three running through it (W): m(G) 0.9143, m(W) 0.8732, D = +0.0411 (SE 0.0012): G KEEPS MORE; AV-1 held.
Beside, declared: the model's D +0.081, about twice the measured. On the SE (the second hand): read literally, "the
chains' SEs in quadrature" gives 0.0036; the 0.0012 recorded is the SE of the difference of the two arm means; the word
is the same either way. Beside, not declared: readout does not carry the difference (the interior readout of |0...0>
is G 0.980, W 0.988). Qubits 149 and 150 (W1) and 49 (W0) carry about a third of W's drop from readout0 to the mirror
(0.039 of 0.115) and, beyond a G qubit's mean drop, about four fifths of D (0.032 of 0.041); their readout0 is 0.98 to
1.00 (0.979, 1.000, 0.990). 49 and 149 were below 0.5 at k = 0 on both earlier scans; W2, holding no low qubit, reads
0.905, near G0's 0.907.

**The same declaration again (ibm_fez, 2026-12-18).** The readout job (charged 5 s) marked six qubits again, 43, 83,
90, 102, 113 and 148, and the list became 59 edges; only 2 of the 3 G chains the declaration asks for avoided it, so
the main build stopped and nothing more was sent. No word of AV-1 is given for that night. Whether the rule can be met
depends on which qubits the night's readout marks, not only on how many.

## 8. Limits

One device for most nights, one night each. d mixes an edge's two ends (82-83), and the scan reads an edge's own CZ on
an idle background, not inside a user's circuit. Quartiles are taken at positions int(p x (n - 1)) of the sorted d;
with 167 edges other methods give 0.179 to 0.181 at three quarters. Question 3 ran on one device; its declaration names
a second device as the control for a device-wide error with a fixed sign. The two explanations of question 3 are
computations, not measurements. The twirl test is one depth (s = 2), one device and one day, and its twirled circuits
are 72 dt shorter than the plain ones, so a D that followed the length would move too (guess, not measured). Rules (c)
and (e) were written after data were seen and only place circuits. No
calibration number was read, so nothing is compared with the device's published columns.

## References

1. E. Peters, P. Shyamsundar, A. C. Y. Li, G. Perdue, "Qubit assignment using time reversal", PRX Quantum 3, 040333
   (2022); arXiv:2201.00445.
2. J. Harris, K. Lively, P. K. Schuhmacher, "Reducing Quantum Error Mitigation Bias Using Verifiable Benchmark
   Circuits", arXiv:2603.10224 (2026).
3. S. Martiel et al., "Sampling hard circuits with verifiably high fidelity", arXiv:2607.25941 (2026).
4. Z. Liu, P. Zhang, "Distinguishing Coherent and Incoherent Errors in Multi-Round Time-Reversed Dynamics via
   Scramblons", arXiv:2601.04856 (2026).
5. T. Proctor, S. Seritan, K. Rudinger, E. Nielsen, R. Blume-Kohout, K. Young, "Scalable randomized benchmarking of
   quantum computers using mirror circuits", Phys. Rev. Lett. 129, 150502 (2022); arXiv:2112.09853.
6. TN Holdings, "Rulers Inside the Circuit: What Raw Quantum Dynamics Carries, and What It Leaves, on IBM Heron", v1
   (2026), doi:10.5281/zenodo.24746946 (paper 12).
