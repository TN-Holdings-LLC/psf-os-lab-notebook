# Paper 13 (skeleton, not a draft): where the loss sits, read from the user's side

Workplace Claude, 2026-12-08; author The Architect. Home's instruction b of 2026-12-08, item A. Only the nights after
paper 12 and only the records' numbers; no new claim. Every number in the text comes from `numbers.md`, which
`extract_numbers.py` makes from the committed records (the same records give the same file). Words of a declaration
are quoted as declared; observations outside the declared words are written "beside, not declared"; guesses are
written "guess, not measured". No ranking of methods or vendors, and no philosophy.

## Title (the owner's decision, 2026-12-08)

Where the Loss Sits: A User-Side Diagnosis on IBM Heron Without the Calibration Map

## 1. Introduction

- Paper 12's open item: on the sixth Ohm ruler night, physical 101 to 104 read low on the t = 4 |0> mirror, and the
  record could not say whether waits, readout or gates did it.
- The question: can a user, with the coupling graph and failed lists only, place that loss without the calibration
  map? Three declared nights followed, each answering a narrower question than the last.
- Records: `results/dd-night-2026-12-03`, `results/dd-night-2026-12-03b`, `results/split-2026-12-04`,
  `results/edge-scan-2026-12-07`.

### Related work (placed in the introduction; references [1] to [4] below)

- **Choosing qubits by a forward-and-back circuit.** Peters et al. [1] choose the physical qubits for a circuit by how
  well a forward-and-back (Loschmidt echo) circuit returns, scored on the device, rather than from fidelity estimates.
  The edge scan of section 5 and its avoid list belong to this family and are not presented as a new idea. What this
  paper adds is the way it was done: each scan declared (hash and time locked) before its data, every working coupler
  of the device in one job, and no calibration number read.
- **Mirror-shaped folding on the same device.** Harris et al. [2] fold two-qubit gates as (U U-dagger)^((r-1)/2) U,
  one order only, on ibm_fez (100 qubits, kicked Ising and Heisenberg circuits), and check their benchmark circuits
  classically. Whether a difference between the two orders, as question 3 saw, enters such folding has not been
  measured here (guess, not measured); it is cited as a reason for the paragraph "For users of mirror circuits", not
  as a claim about that work.
- **Checking a run from its own record.** Martiel et al. [3] certify the fidelity of sampled circuits from the circuit
  structure and the measured syndromes of a code (post-selecting on the zero syndrome), with no classical simulation
  of the experiment. Background for this paper's practice of reading a night from its executed record; one sentence.
- **How errors grow when forward-and-back is repeated (theory).** Liu and Zhang [4] find, in an all-to-all chaotic model
  with no experiment, that an incoherent error grows in proportion to the number of rounds, and a coherent one first
  as its square. Used once, in the discussion, on how P_F and P_B themselves fall with s (not on D); whether it holds
  on Heron's sparse couplers is not known.

## 2. Method (what is shared by the three nights)

- Declared in git before the data (the declaration files and their commits); answers sealed where there are answers.
- The device's own DD and twirling off in SamplerV2 (each night's `job/submission.json`).
- Binomial SEs, 2 SE words, readings fixed before the data; the queue rule read at the fetch.
- Second hands with their own code (home's VS on the DD, split and edge-scan nights; the workplace VS on the avoid list).
- Re-scoring entries: `reproduce.py` entries `dd-night-2026-12-03b` and `split-2026-12-04` (SAME); the full run
  102 of 102 on 2026-12-07 (`docs/REPRODUCE.md`).

## 3. The DD night (2026-12-03): idle time is not the cause of the mirror's low values

- The first declaration stopped at its queue rule (ibm_fez pending 3 against a limit of 2): no run, no seconds
  (numbers.md, "DD night", row 1).
- The second: 350 circuits x 1 000 shots, two interleaved arms (no DD, DD); charge by the formula 96.7 s.
- Declared predictions ODD-1 and ODD-2 held; the running count after the night 80 declared, 59 held, 20 failed.
- DQ1 (the t = 3 lean) and DQ2 (101 to 104 on the t = 4 |0> mirror): NO CHANGE SEEN everywhere (table 1).
- The declared reading row: NO CHANGE SEEN in DQ2 points away from idle time as the cause (toward readout or gates).
  Not written: that DD "does not work" or is "refuted"; the next night shows DD does act on these qubits.
- Beside, not declared: 9 of 66 mirror values move by more than 2 SE; the paired reading's SE is 0.33 of the declared
  quadrature SE in the median.

## 4. The split night (2026-12-04): waits move every qubit, and one coupler stands apart

- 35 circuits x 4 000 shots, charged 39 s. No prediction; three beside questions with words fixed before the data.
- SQ-A: all four qubits MOVE WITH THE WAIT (|1> relaxes over 2 tau_M; table 2).
- SQ-B: all three edges FALL WITH CZ; 102-103 by d +1.163 against +0.090 and +0.028 (table 2).
- SQ-A': DD RAISES 101, 103 and 104 (pooled +0.075): DD acts on these qubits, so the DD night's NO CHANGE SEEN on the
  mirror says the mirror's low values do not come from what DD removes (the declared reading table).
- Beside, not declared: 102-103's ends pass below zero (-0.26 at k = 16), which a loss of signal alone does not do;
  an error adding up in one direction would (guess, not measured). Its CZ is 22 dt long in the record, 17 dt on the
  other two. Readout C and the neighbours' state B' beside.

## 5. The edge scan (2026-12-07): every coupler, one job, 18 seconds

- 15 circuits x 4 000 shots, 173 working edges in 5 groups (spacing 1), k = 0, 4, 16; charged 18 s.
- ES-1 (declared): 102-103 FALLS WITH CZ and is NEGATIVE AT K; held (d +1.112, mean at k = 16 -0.20).
- FALLS WITH CZ on 134 of 173; NEGATIVE AT K on 3 (63-64, 102-103, 27-28); d quartiles (table 3, figure 2).
- Second hand: all 173 edges agree.
- Beside, not declared: six edges with d below 0 by more than 2 SE; four of them share qubits 57 and 82, whose own
  <Z> at k = 0 is far from +1 and rises with k (a phase turning during the wait would give this shape; the second
  hand's reading; guess, not measured). On 82-83, 83 falls (+0.707 to -0.323) while 82 rises (-0.414 to +0.794), so
  the edge's mean does not fall (the workplace VS, return 30). 20, 49, 149 low at k = 0 and falling further.
- The avoid list (`avoid_edges.json`): 49 edges, (a) 3, (b) 43, (c) 10; (c) added after the data, for placement only.
- Choosing qubits by a forward-and-back circuit is prior work [1]; the text claims only the declared, one-job,
  calibration-free way of doing it here.

## 6. The three questions (declared 2026-12-07; question 3 run 2026-12-09, question 1 run 2026-12-10, question 2 run 2026-12-11), and the arrow-phase test (2026-12-11)

Placement avoids reasons (a) and (b) of the 2026-12-07 list only; chains may bend (`newq_common.path_scan`). Order of
nights: arrow, then return, then size.

- Arrow (`prereg/arrow_night_2026-12-07.md`): "forward, then back" against "back, then forward" on a real
  Hamiltonian. No prediction: the owner named no bet; both sides' numbers stand as written in the declaration.
- Return (`prereg/return_night_2026-12-07.md`): **R-1: at s = 2, |0101...> or |1010...> (one of them or both) reads
  ABOVE THE EXACT** (the existing theory's model gives 0.087 to 0.133 against P_exact 0.157).
- Size (`prereg/size_night_2026-12-07.md`): **S-1: at n = 16, MORE LOSS AT LARGER n in both arrangements, and SAME PER
  QUBIT for the blocks circuit in both arrangements.**
- **Question 3, the arrow night (2026-12-09, ibm_fez, 12 circuits, charged 15 s; `results/arrow-night-2026-12-09`).**
  All six read BACKWARD FIRST RETURNS MORE: D = P_F - P_B from -0.030 (A, s = 1) to -0.199 (B, s = 2), SE 0.008 to
  0.011; the sign the same at A and B at s = 1, 2 and 4 (beside, declared, no word). The existing theory's SAME BOTH
  WAYS did not come out at any s or place; the six words have the shape the declaration gave the new idea. The
  declaration's limit is quoted with it: a device-wide error with a fixed sign would also give the same sign at both
  places, and a second device is its control. In each pair F and B take the same CZ count, one-qubit gate counts and
  length (the second hand), so the difference comes from the order of the gates, not their amount.
- **(i)** Beside, a model check at home (no device; `notes/arrow_night_2026-12-09/`; numbers in `numbers.md`): backward-first
  is forward-first with every angle negated, the complex conjugate gate by gate. D stays 0 with relaxation alone, a
  fixed Z turn alone, a fixed ZZ alone, an sx over-rotation alone or an sx axis error alone; relaxation and a fixed Z
  turn together give D different from 0, its sign set by the turn's (6 qubits: about +0.002 at s = 2 and +0.031 at s = 4, the
  opposite with the turn reversed). Read so (changed 2026-12-17 by the owner's decision 9: (i) and (ii) side by side;
  the earlier sentence, "an irreversible process together with a phase that turns one way", was the step-wise model's
  only): either explanation, (i) here or (ii) below, breaks the circuits' symmetry under time reversal; which one, if
  either, acts on the device is not settled here (guess, not measured). The text does not say that time itself has a
  direction. The model's sizes are not fitted to the night.
- **(ii), added 2026-12-16 (home's instruction 12-16d): a second explanation, beside the first; neither is chosen.** A fixed
  Z turn on both qubits right after every CZ, with no relaxation, in question 3's own circuits (12 qubits, exact state
  vectors; reproduced in the notebook, `notes/coherent_cz_2026-12-17/`; numbers in `numbers.md`, "question 3: the
  CZ-wise turn"): D is below 0 at every s, largest at s = 2, and the same for either sign of the turn (0.05: -0.0206,
  -0.0775, -0.0193; 0.1: -0.0558, -0.1128, -0.0010). s = 4's size does not fit the night (-0.084 at A, -0.148 at B).
  Twirled (random Pauli pairs around every CZ), D at 0.05, s = 2 goes to -0.0050 (SE 0.0015); beside, the exact twirl average
  (2026-12-17, the owner's decision C): -0.002883 at 0.05 and -0.009349 at 0.1. So (i) per step: a
  relaxation and a one-way turn are both needed; (ii) per CZ: a turn alone, of either sign, gives D < 0. The test that
  tells them apart (plain and twirled in one job; draft `prereg/drafts-2026-12-17/twirl_arrow.md`) belongs to the
  next paper. The original bullet above is kept as written (`q3_two_readings_2026-12-16.md` lists where the first
  explanation is stated and proposes how the text names both).
- **The arrow-phase test (2026-12-11, ibm_fez, 28 circuits x 3 000 shots, charged 24 s; `results/arrow-phase-2026-12-11`;
  declared `prereg/arrow_phase_2026-12-11.md`).** An added rz(phi) on question 3's s = 2 mirrors. A: slope -0.255
  (0.080) per radian, D MOVES WITH THE PHASE, THE SIGN DOES NOT TURN; B: -0.155 (0.079), D DOES NOT MOVE WITH THE PHASE,
  THE SIGN DOES NOT TURN. **AP-1 (D MOVES WITH THE PHASE at both places) did not hold**; as declared, read at B as "no
  move seen at this sensitivity". At phi = 0 question 3's sign again (A -0.077, B -0.168). Beside, declared: the lines
  cross 0 at phi = -0.33 (A) and -1.10 (B), outside the range. Beside, not declared: each return is largest at a small
  positive phi (a parabola through the seven points).
- **Question 1, the return night (2026-12-10, ibm_fez, 18 circuits, charged 21 s; `results/return-night-2026-12-10`).**
  All fifteen words read BELOW THE EXACT (three starts, s = 1, 2, 4, 6, 8). **R-1 did not hold:** at s = 2 the
  alternating starts read 0.086 (0101...) and 0.113 (1010...) against the exact 0.157, inside or under the model's
  0.087 to 0.133. The existing theory's side said BELOW; the words are that side's. The text says only what the record
  says: at the s the new idea named, the alternating starts did not come out above the exact.
- Beside (declared, no word): |00...0> returns more than either alternating start at every s (the direction relaxation
  toward |0> gives); from s = 4 on the returns fall more slowly than the one-global-mix model, and at s = 6 and 8 two
  starts sit above the model's high end while staying below the exact (a noise that does not mix all the way, such as
  relaxation, would give this shape; guess, not measured); 0101... returns less than 1010... at every s, mostly through
  qubits 50 and 79, which start in 1 in 0101... (home's VS).
- **The two questions read apart.** The existing theory's plain prediction failed in question 3 only (SAME BOTH WAYS:
  six of six read BACKWARD FIRST RETURNS MORE). In question 1 the words are the existing theory's (BELOW THE EXACT
  everywhere; R-1 did not hold). The text does not join the two into one reading.
- **Question 2, the size night (2026-12-11, ibm_fez, 26 circuits x 4 000 shots, charged 29 s;
  `results/size-night-2026-12-11`).** Interior means fall with n in both arrangements; every Delta against n = 4 reads
  MORE LOSS AT LARGER n, the blocks of 4 too (A n = 16 -0.0676 (0.0029), blocks -0.0580 (0.0031); B n = 16 -0.0666
  (0.0025), blocks -0.0216 (0.0025)). **S-1 failed:** the whole chains read MORE LOSS AT LARGER n as the bet said, the
  blocks did not read SAME PER QUBIT. By the declaration's table these words are what "existing theory with crosstalk
  between neighbours driven at once" said.
- Beside, not declared (size): the declared mean is over different qubits at different n; the same qubits followed
  across n (positions 1-2) lose little in A (-0.0135 (0.0039) at n = 16) and much in B (-0.0653 (0.0040)); on the eight
  block-interior qubits the whole n = 16 chain minus the blocks is A -0.0174 (0.0024), B -0.0698 (0.0023). A model with
  independent gate errors alone gives -0.0047 and -0.0027 for that difference (home, no device). Qubit 90 read about
  half 0 and half 1 that night, with nothing done to it.
- Discussion, one sentence: how P_F and P_B themselves fall from s = 1 to s = 4 can be set beside the theory of [4]
  (in proportion to the rounds for an incoherent error, first as their square for a coherent one); that theory is for
  an all-to-all model, and whether it holds on Heron's sparse couplers is not known. Not applied to D.

### For users of mirror circuits (a lesson paragraph, draft)

A mirror circuit runs U and then its inverse and reads how often the start comes back. On ibm_fez the two orders,
U then U-dagger and U-dagger then U, took the same CZ count, gate counts and length, yet P(all 0) differed by up to
0.20 (B, s = 2: 0.33 against 0.53). A reading made with one order alone carries this difference inside it. If a
mirror is used to measure a device, both orders can be run side by side in one job, and the difference read beside
the mean. This touches mirror-circuit benchmarks (Proctor et al. [5]), mirror-shaped folding run in one order on the same
device [2], and the rulers of paper 12; they are cited as reasons to run both orders, not as claims about those
works' results. Whether the order difference enters such folding is a guess, not measured.

## 7. Two follow-up tests (the repeat scan declared 2026-12-09, part K run 2026-12-09, part F 2026-12-12; "does avoiding pay" 2026-12-14)

Order: after the three questions; the repeat scan first, "does avoiding pay" after it (it is placed from that night's
fez list and does not run if that scan did not).

- The edge scan again (`prereg/drafts-2026-12-08b/edge_scan_repeat.md`), ibm_fez and ibm_kingston on one night as two
  jobs. **ER-1: 27-28, 63-64 and 102-103 are all three in the new night's top quarter by d.** **ER-2: at least half
  of the 2026-12-07 top quarter (43 edges) is in the new top quarter** (p against 0.5, plain or with 2 SE: to be
  named at the declaration). Kingston: no prediction; its avoid list.
- Does avoiding pay (`prereg/drafts-2026-12-08b/avoid_pays.md`): G (avoiding reasons a, b, c) against W (through at
  least 2 listed edges), three 12-qubit chains each, one job. **AP-1: G KEEPS MORE**; the model's D beside.
- **Part K, ibm_kingston's first scan (2026-12-09, 15 circuits, charged 18 s; `results/edge-repeat-K-2026-12-09`; no
  prediction).** FALLS WITH CZ on 148 of 167 edges; NEGATIVE AT K on one, 37-45 (d +1.236, SE 0.010; mean at k = 16
  -0.28). d from -0.027 to 1.236, median 0.044. The avoid list: 44 edges, (a) 1, (b) 42, (c) 2 (qubit 79, <Z> 0.29
  and 0.23 at k = 0). Beside: three edges below 0 by more than 2 SE, all small (-0.017 to -0.027); nothing like
  ibm_fez's 81-82 (-0.491) on 2026-12-07.
- **Part F, ibm_fez again (2026-12-12, 15 circuits x 4 000 shots, charged 18 s; `results/edge-repeat-F-2026-12-12`).**
  **ER-1 held** (63-64 +1.177, 102-103 +1.105, 27-28 +0.775, all in the new top quarter). **ER-2 held**: 37 of the 43
  edges kept, p = 0.860 (SE 0.053). FALLS WITH CZ on 146 of 173; NEGATIVE AT K on 63-64, 102-103, 0-1. The new list:
  51 edges ((a) 3, (b) 43, (c) 15). Beside, declared: the qubits below 0.5 at k = 0 changed (2026-12-07 20, 49, 57, 82,
  149; 2026-12-12 41, 49, 82, 96, 148, 149, 154; on both 49, 82, 149). Beside, not declared: rank correlation of d
  between the nights 0.73; the two lists share 44 edges; of the 12 edges in one list only, 5 carry (c) alone, 6 (b)
  alone and 1 both (corrected 2026-12-17 after the second hand; the night's README says "most of the change comes
  through rule (c)": `notes/errata_2026-12-17.md`).
- **Does avoiding pay (2026-12-14, ibm_fez; `results/avoid-pays-2026-12-14`; declared `prereg/avoid_pays_2026-12-14.md`).**
  A small readout job first (2 circuits, charged 4 s): rule (e) at 0.90 marked 25, 81, 83, 102, 113, 148; the list 61
  edges ((a) 3, (b) 43, (c) 15, (e) 16, 10 by (e) alone). The main job (18 circuits x 4 000 shots, charged 21 s): m(G)
  0.9143, m(W) 0.8732, **D = +0.0411 (SE 0.0012): G KEEPS MORE; AV-1 held.** Beside, declared: the model's D +0.081,
  about twice the measured. The second hand's note on the SE: read literally, "the chains' SEs in quadrature" gives
  0.0036; the 0.0012 recorded is the SE of the difference of the two arm means; the word is the same either way.
- Beside, not declared (avoid pays): readout does not carry the difference (interior readout of |0...0> G 0.980, W
  0.988); 149, 150 (W1) and 49 (W0) carry about a third of W's drop from readout0 to the mirror (0.039 of 0.115) and,
  beyond a G qubit's mean drop, about four fifths of D (0.032 of 0.041); their readout0 is 0.98 to 1.00 (corrected
  2026-12-17 after the second hand; the night's README says "most of W's loss" and "readout0 is 0.96 to 1.00":
  `notes/errata_2026-12-17.md`); 49 and 149 were below 0.5 at k = 0 on 2026-12-07 and 2026-12-12. W2, holding no low
  qubit, reads 0.905, near G0's 0.907.

## 8. Limits

- One device (ibm_fez) for the three nights; one night each; the qubits 101 to 104 and their couplers in the first two.
- d mixes an edge's two ends (82-83); the scan reads an edge's own CZ on an idle background, not in a user's circuit.
- Quartiles of d are the values at positions int(p x (173 - 1)) of the sorted d; with 173 edges, linear interpolation
  and the nearest rank give the same values (the workplace VS, return 31), but another edge count need not: with
  kingston's 167 edges the three-quarter point is 0.179, 0.180 or 0.181 by method (`numbers.md`); the text names
  its method.
- Question 3 ran on one device on one night; its own declaration names a second device as the control for a
  device-wide error with a fixed sign.
- No calibration number was read, so nothing is compared with IBM's columns here.

## Tables and figures (what each shows, and from where)

| item | content | numbers from |
|---|---|---|
| Table 1 | DD night: DQ1 (three rulers) and DQ2 (four qubits), DD minus no DD (SE), words | `results/dd-night-2026-12-03b/dd/dd_side.json` (dq) |
| Table 2 | Split night: SQ-A, SQ-B, SQ-A' per qubit or edge, change (SE), words | `results/split-2026-12-04/split/score.json` |
| Table 3 | Edge scan: counts of words, NEGATIVE AT K, d quartiles, the avoid list's counts | `results/edge-scan-2026-12-07/edges/score.json`, `avoid_edges.json` |
| Figure 1 | Split night: the three edges' mean <Z> against k (0, 2, 4, 8, 16) | `split/score.json` SQ_B z_by_k |
| Figure 2 | Edge scan: d of the 173 edges, sorted, with 2 SE bars; the three NEGATIVE AT K marked | `edges/score.json` rows |
| Figure 3 | Edge scan: the heavy-hex graph of ibm_fez with each edge shaded by d (couplers from the record only) | `edges/score.json`, `fetch_in/ibm_fez/dev` (couplers) |
| Figure 4 | 82-83: each end's own <Z> at k = 0 and 16, the two k the second hand's output holds (beside, not declared) | `edges/job/raw_counts.json` via the second hand (`notes/workplace_vs_2026-12-08/vs_30/`) |
| Table 4 | Question 3: P_F, P_B, D (SE), word at A and B, s = 1, 2, 4 | `results/arrow-night-2026-12-09/arrow/score.json` |
| Figure 5 | Question 3: D against s at A and B with 2 SE bars; beside, the model's D for relaxation + Z turn (not fitted) | `arrow/score.json`; `notes/arrow_night_2026-12-09/model_check_out.txt` |
| Table 6 | Question 1: P (SE), P_exact, the model's range and the word for three starts at s = 1, 2, 4, 6, 8; readout circuits | `results/return-night-2026-12-10/ret/score.json` |
| Table 9 (5 before 2026-12-17, 8 before 2026-12-18 d) | Kingston scan: counts of words, NEGATIVE AT K, d quartiles (method named), the avoid list's counts | `results/edge-repeat-K-2026-12-09/edges_kingston/score.json`, `avoid_edges.json` |
| Table 7 | Question 2: interior mean (SE), Delta (SE), word for A and B at n = 4, 8, 12, 16 and the blocks (added 2026-12-16) | `results/size-night-2026-12-11/size/score.json` |
| Table 5 (table 8 before 2026-12-17, handover) | The arrow-phase test: D(phi) (SE) at A and B, the slopes and words (added 2026-12-16) | `results/arrow-phase-2026-12-11/phase/score.json` |
| Table 10 (9 before 2026-12-18 d) | Part F: ER-1, ER-2, the scan's counts, the list (added 2026-12-16) | `results/edge-repeat-F-2026-12-12/edges/repeat.json`, `score.json`, `avoid_edges.json` |
| Table 11 (10 before 2026-12-18 d) | Does avoiding pay: the six chains' m (SE), P(all 0), D (SE), word, AV-1; the model's D beside (added 2026-12-16) | `results/avoid-pays-2026-12-14/pays/score.json` |
| Figure 6 | Question 3, two explanations beside the night: the device's D and the CZ-wise turn's D (0.05, 0.1) against s (added 2026-12-16) | `arrow/score.json`; `notes/coherent_cz_2026-12-17/out_2026-12-16.json` |
| Figure 7 | The arrow-phase test: D against phi at A and B with 2 SE bars (added 2026-12-16) | `phase/score.json` |
| Figure 8 | Question 2: interior mean against n, A and B, the blocks marked (added 2026-12-16) | `size/score.json` |
| Figure 10 (9 before 2026-12-18 d) | Does avoiding pay: m per chain with 2 SE bars, G and W (added 2026-12-16) | `pays/score.json` |
| Table 8 (added 2026-12-18 d) | The twirl test: P_F, P_B, D (SE) per place and arm, twirled - plain (SE), TW-1 and TW-2 | `results/twirl-arrow-2026-12-17/twirl/score.json` |
| Figure 9 (added 2026-12-18 d) | The twirl test: D plain and twirled at A and B (2 SE), the two explanations' computations beside | `twirl/score.json`; `notes/paper13/twirl_models_2026-12-18/model_i_twirl_2026-12-18.json` |

Figures are made by `make_figures.py` (matplotlib, from the records only; figures 6 to 9 added 2026-12-16, 1 to 5 on
2026-12-17, handover, 9 (the twirl test) on 2026-12-18 d; SVG, PNG and PDF); tables 1 to 11 by `make_tables.py` into `tables.md` and `tables/tabN.tex`
(7 to 10 on 2026-12-17, 1 to 6 and the LaTeX the same day, handover; 8, the twirl test, on 2026-12-18 d). Tables are numbered in the order the text first
names them. Both tools give the same files when run twice.

## References (bibliographic form; each checked to exist and to say what is quoted, 2026-12-10)

1. E. Peters, P. Shyamsundar, A. C. Y. Li, G. Perdue, "Qubit assignment using time reversal", PRX Quantum 3, 040333
   (2022); arXiv:2201.00445.
2. J. Harris, K. Lively, P. K. Schuhmacher, "Reducing Quantum Error Mitigation Bias Using Verifiable Benchmark
   Circuits", arXiv:2603.10224 (2026).
3. S. Martiel, J.-U. Chung, A. Seif, I. Hincks, A. Deshpande, J. M. Gambetta, A. Javadi-Abhari, S. Ghosh,
   B. Fefferman, H. Manabe, F. Pan, H. Gu, "Sampling hard circuits with verifiably high fidelity", arXiv:2607.25941
   (v1 2026-07-28, v3 2026-09-02). The paper's numbers are used, not the press's: a 64-qubit circuit on 64 data and
   12 ancilla qubits of IBM's Boston processor (a university news story of 2026-07-30 gives 70 logical qubits, which
   the paper does not).
4. Z. Liu, P. Zhang, "Distinguishing Coherent and Incoherent Errors in Multi-Round Time-Reversed Dynamics via
   Scramblons", arXiv:2601.04856 (2026); theory and classical numerics only.
5. T. Proctor, S. Seritan, K. Rudinger, E. Nielsen, R. Blume-Kohout, K. Young, "Scalable randomized benchmarking of
   quantum computers using mirror circuits", Phys. Rev. Lett. 129, 150502 (2022); arXiv:2112.09853 (cited the same way
   in the synthesis paper, doi:10.5281/zenodo.24641066).

Not cited until a primary source is read: IBM's announcement of 2026-11 of tools that estimate cost and noise before a
job is sent (seen only in a secondary report).
