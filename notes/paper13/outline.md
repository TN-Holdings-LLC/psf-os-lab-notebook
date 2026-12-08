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

## 6. The three questions (declared 2026-12-07; not run yet) [results pending]

Placement avoids reasons (a) and (b) of the 2026-12-07 list only; chains may bend (`newq_common.path_scan`). Order of
nights: arrow, then return, then size.

- Arrow (`prereg/arrow_night_2026-12-07.md`): "forward, then back" against "back, then forward" on a real
  Hamiltonian. No prediction: the owner named no bet; both sides' numbers stand as written in the declaration.
- Return (`prereg/return_night_2026-12-07.md`): **R-1: at s = 2, |0101...> or |1010...> (one of them or both) reads
  ABOVE THE EXACT** (the existing theory's model gives 0.087 to 0.133 against P_exact 0.157).
- Size (`prereg/size_night_2026-12-07.md`): **S-1: at n = 16, MORE LOSS AT LARGER n in both arrangements, and SAME PER
  QUBIT for the blocks circuit in both arrangements.**
- [results: words, numbers, and whether R-1 and S-1 held]

## 7. Two follow-up tests (drafts of 2026-12-08 b; not declared yet) [results pending]

Order: after the three questions; the repeat scan first, "does avoiding pay" after it (it is placed from that night's
fez list and does not run if that scan did not).

- The edge scan again (`prereg/drafts-2026-12-08b/edge_scan_repeat.md`), ibm_fez and ibm_kingston on one night as two
  jobs. **ER-1: 27-28, 63-64 and 102-103 are all three in the new night's top quarter by d.** **ER-2: at least half
  of the 2026-12-07 top quarter (43 edges) is in the new top quarter** (p against 0.5, plain or with 2 SE: to be
  named at the declaration). Kingston: no prediction; its avoid list.
- Does avoiding pay (`prereg/drafts-2026-12-08b/avoid_pays.md`): G (avoiding reasons a, b, c) against W (through at
  least 2 listed edges), three 12-qubit chains each, one job. **AP-1: G KEEPS MORE**; the model's D beside.
- [results]

## 8. Limits

- One device (ibm_fez) for the three nights; one night each; the qubits 101 to 104 and their couplers in the first two.
- d mixes an edge's two ends (82-83); the scan reads an edge's own CZ on an idle background, not in a user's circuit.
- Quartiles of d are the values at positions int(p x (173 - 1)) of the sorted d; with 173 edges, linear interpolation
  and the nearest rank give the same values (the workplace VS, return 31), but another edge count need not.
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
