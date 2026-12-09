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

## 6. The three questions (declared 2026-12-07; question 3 run 2026-12-09, the other two pending)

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
- Return and size: [results pending; the return night is planned for 2026-12-10 on ibm_fez].

### For users of mirror circuits (a lesson paragraph, draft)

A mirror circuit runs U and then its inverse and reads how often the start comes back. On ibm_fez the two orders,
U then U-dagger and U-dagger then U, took the same CZ count, gate counts and length, yet P(all 0) differed by up to
0.20 (B, s = 2: 0.33 against 0.53). A reading made with one order alone carries this difference inside it. If a
mirror is used to measure a device, both orders can be run side by side in one job, and the difference read beside
the mean. This touches mirror-circuit benchmarks (Proctor et al.) and the rulers of paper 12; it is cited as a
reason to run both orders, not as a claim about those works' results.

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
| Table 5 | Kingston scan: counts of words, NEGATIVE AT K, d quartiles (method named), the avoid list's counts | `results/edge-repeat-K-2026-12-09/edges_kingston/score.json`, `avoid_edges.json` |
