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

## 6. The three questions (declared 2026-12-07; question 3 run 2026-12-09, question 1 run 2026-12-10, question 2 pending)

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
- Beside, a model check at home (no device; `notes/arrow_night_2026-12-09/`; numbers in `numbers.md`): backward-first
  is forward-first with every angle negated, the complex conjugate gate by gate. D stays 0 with relaxation alone, a
  fixed Z turn alone, a fixed ZZ alone, an sx over-rotation alone or an sx axis error alone; relaxation and a fixed Z
  turn together give D different from 0, its sign set by the turn's (6 qubits: about +0.002 at s = 2 and +0.031 at s = 4, the
  opposite with the turn reversed). Read so: the device's noise breaks the circuits' time-reversal symmetry, an
  irreversible process together with a phase that turns one way (guess, not measured). The text does not say that
  time itself has a direction. The model's sizes are not fitted to the night.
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
- Size: [results pending; the size night is planned for 2026-12-11 on ibm_fez].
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

## 7. Two follow-up tests (the repeat scan declared 2026-12-09, part K run 2026-12-09; part F and "does avoiding pay" pending)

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
- Part F (ibm_fez, ER-1 and ER-2) and "does avoiding pay": [results pending].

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
| Figure 4 | 82-83: each end's own <Z> at k = 0, 4, 16 (beside, not declared) | `edges/job/raw_counts.json` via the second hand (`notes/workplace_vs_2026-12-08/vs_30/`) |
| Table 4 | Question 3: P_F, P_B, D (SE), word at A and B, s = 1, 2, 4 | `results/arrow-night-2026-12-09/arrow/score.json` |
| Figure 5 | Question 3: D against s at A and B with 2 SE bars; beside, the model's D for relaxation + Z turn (not fitted) | `arrow/score.json`; `notes/arrow_night_2026-12-09/model_check_out.txt` |
| Table 6 | Question 1: P (SE), P_exact, the model's range and the word for three starts at s = 1, 2, 4, 6, 8; readout circuits | `results/return-night-2026-12-10/ret/score.json` |
| Table 5 | Kingston scan: counts of words, NEGATIVE AT K, d quartiles (method named), the avoid list's counts | `results/edge-repeat-K-2026-12-09/edges_kingston/score.json`, `avoid_edges.json` |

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
