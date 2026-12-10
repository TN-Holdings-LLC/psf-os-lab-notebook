# Paper 13: the numbers the text quotes (made by `extract_numbers.py`; do not edit by hand)

Each value is read from the committed record named beside it. "Beside" rows are not declared words.
Values are rounded to 3 decimals here; a page that rounds 0.0315 up (the split night's README: +0.032 for SQ-A'
q101) can differ in the last digit.


## DD night

| number | value | read from |
|---|---|---|
| first declaration (queue limit 2): ibm_fez pending 3, no run | no run | `results/dd-night-2026-12-03/README.md, line 8` |
| DQ1 d: DD minus no DD (SE), R2 word | -0.000 (0.019), NO CHANGE SEEN | `results/dd-night-2026-12-03b/dd/dd_side.json, dq.DQ1.d` |
| DQ1 de: DD minus no DD (SE), R2 word | -0.003 (0.018), NO CHANGE SEEN | `results/dd-night-2026-12-03b/dd/dd_side.json, dq.DQ1.de` |
| DQ1 raw_W_excess: DD minus no DD (SE), R2 word | -0.002 (0.034), NO CHANGE SEEN | `results/dd-night-2026-12-03b/dd/dd_side.json, dq.DQ1.raw_W_excess` |
| DQ2 q101: DD minus no DD (SE), word | +0.009 (0.025), NO CHANGE SEEN | `results/dd-night-2026-12-03b/dd/dd_side.json, dq.DQ2.R2.101` |
| DQ2 q102: DD minus no DD (SE), word | +0.008 (0.026), NO CHANGE SEEN | `results/dd-night-2026-12-03b/dd/dd_side.json, dq.DQ2.R2.102` |
| DQ2 q103: DD minus no DD (SE), word | -0.004 (0.026), NO CHANGE SEEN | `results/dd-night-2026-12-03b/dd/dd_side.json, dq.DQ2.R2.103` |
| DQ2 q104: DD minus no DD (SE), word | +0.033 (0.026), NO CHANGE SEEN | `results/dd-night-2026-12-03b/dd/dd_side.json, dq.DQ2.R2.104` |
| job: circuits x shots | - Job dc8kdj6uqakc73dqi7e0, ibm_fez, submitted 11:39:03 CET, DONE 11:41:45 CET; 350 circuits x 1 000 shots; | `results/dd-night-2026-12-03b/README.md, line 12` |
| charge by the formula | SamplerV2's DD and twirling off (`dd/job/submission.json`). Charge by the formula 96.7 s (psf-os model 110.4 s | `results/dd-night-2026-12-03b/README.md, line 13` |
| running count after the night | Running count over the declared nights: 80 declared, 59 held, 20 failed, 1 not read (was 78 / 57 / 20 / 1). | `results/dd-night-2026-12-03b/README.md, line 24` |

## split night

| number | value | read from |
|---|---|---|
| SQ-A q101: \|1> change over 2 tau_M (SE), word | +0.170 (0.013), MOVES WITH THE WAIT | `results/split-2026-12-04/split/score.json, SQ_A.101` |
| SQ-A q102: \|1> change over 2 tau_M (SE), word | +0.169 (0.017), MOVES WITH THE WAIT | `results/split-2026-12-04/split/score.json, SQ_A.102` |
| SQ-A q103: \|1> change over 2 tau_M (SE), word | +0.397 (0.014), MOVES WITH THE WAIT | `results/split-2026-12-04/split/score.json, SQ_A.103` |
| SQ-A q104: \|1> change over 2 tau_M (SE), word | +0.213 (0.011), MOVES WITH THE WAIT | `results/split-2026-12-04/split/score.json, SQ_A.104` |
| SQ-B 101-102: d over 16 CZ (SE), word | +0.090 (0.009), FALLS WITH CZ | `results/split-2026-12-04/split/score.json, SQ_B.101-102` |
| SQ-B 102-103: d over 16 CZ (SE), word | +1.163 (0.012), FALLS WITH CZ | `results/split-2026-12-04/split/score.json, SQ_B.102-103` |
| SQ-B 103-104: d over 16 CZ (SE), word | +0.028 (0.006), FALLS WITH CZ | `results/split-2026-12-04/split/score.json, SQ_B.103-104` |
| SQ-A' q101: DD minus no DD (SE), word | +0.031 (0.013), RAISED BY DD | `results/split-2026-12-04/split/score.json, SQ_A2.101` |
| SQ-A' q102: DD minus no DD (SE), word | +0.013 (0.013), NO CHANGE SEEN | `results/split-2026-12-04/split/score.json, SQ_A2.102` |
| SQ-A' q103: DD minus no DD (SE), word | +0.097 (0.012), RAISED BY DD | `results/split-2026-12-04/split/score.json, SQ_A2.103` |
| SQ-A' q104: DD minus no DD (SE), word | +0.159 (0.012), RAISED BY DD | `results/split-2026-12-04/split/score.json, SQ_A2.104` |
| charged seconds | 39 s (formula 40.3 s) | `results/split-2026-12-04/README.md, line 9` |

## edge scan

| number | value | read from |
|---|---|---|
| scored edges; FALLS WITH CZ | 173; 134 | `results/edge-scan-2026-12-07/edges/score.json, edges, falls` |
| NEGATIVE AT K | 63-64, 102-103, 27-28 | `results/edge-scan-2026-12-07/edges/score.json, negative_at_kmax` |
| ES-1 102-103: d (SE), word, mean at k = 16 | +1.112 (0.012), FALLS WITH CZ, -0.2015 | `results/edge-scan-2026-12-07/edges/score.json, rows[edge=102-103]` |
| d over the edges: lowest, quarter, median, three quarters, highest (computed from the d column) | -0.491, 0.017, 0.035, 0.109, 1.218 | `results/edge-scan-2026-12-07/edges/score.json, rows[].d` |
| beside: edges with d below 0 by more than 2 SE (computed from the rows) | 81-82 -0.491, 57-67 -0.217, 47-57 -0.177, 82-83 -0.089, 96-103 -0.037, 98-111 -0.022 | `results/edge-scan-2026-12-07/edges/score.json, rows[].d, se` |
| charged seconds | 18 s | `results/edge-scan-2026-12-07/edges/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| avoid list: edges (a, b, c); low qubits (c, added after the data) | 49 (3, 43, 10); [20, 49, 57, 82, 149] | `results/edge-scan-2026-12-07/avoid_edges.json, counts, low_qubits` |
| beside: own <Z> of 82 and 83 on 82-83, k= 0 (second hand) | 82 -0.414, 83 +0.707 | `notes/workplace_vs_2026-12-08/vs_30/out_q83.txt, line 1` |
| beside: own <Z> of 82 and 83 on 82-83, k=16 (second hand) | 82 +0.794, 83 -0.323 | `notes/workplace_vs_2026-12-08/vs_30/out_q83.txt, line 2` |
| second hand (home VS, own code): agreement | all 173 edges agree with `edges/score.json` (d, SE, | `results/edge-scan-2026-12-07/README.md, line 67` |

## arrow night (question 3)

| number | value | read from |
|---|---|---|
| A, s = 1: P_F, P_B, D = P_F - P_B (SE), word | 0.4880, 0.5180, -0.030 (0.011), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, A_s1` |
| A, s = 2: P_F, P_B, D = P_F - P_B (SE), word | 0.3922, 0.4910, -0.099 (0.011), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, A_s2` |
| A, s = 4: P_F, P_B, D = P_F - P_B (SE), word | 0.2735, 0.3580, -0.084 (0.010), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, A_s4` |
| B, s = 1: P_F, P_B, D = P_F - P_B (SE), word | 0.5178, 0.5875, -0.070 (0.011), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, B_s1` |
| B, s = 2: P_F, P_B, D = P_F - P_B (SE), word | 0.3305, 0.5295, -0.199 (0.011), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, B_s2` |
| B, s = 4: P_F, P_B, D = P_F - P_B (SE), word | 0.1062, 0.2542, -0.148 (0.008), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, B_s4` |
| beside (declared, no word): sign of D at A and B, s = 1, 2, 4 | same, same, same | `results/arrow-night-2026-12-09/arrow/score.json, sign_s1, sign_s2, sign_s4` |
| charged seconds | 15 s | `results/arrow-night-2026-12-09/arrow/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| beside, model (home, no device, 6 qubits): relaxation only | s1 D=+0.0000 s2 D=+0.0000 s4 D=+0.0000 | `notes/arrow_night_2026-12-09/model_check_out.txt, line 16` |
| beside, model (home, no device, 6 qubits): Z turn only | s1 D=+0.0000 s2 D=-0.0000 s4 D=-0.0000 | `notes/arrow_night_2026-12-09/model_check_out.txt, line 17` |
| beside, model (home, no device, 6 qubits): relaxation + Z turn | s1 D=+0.0000 s2 D=+0.0023 s4 D=+0.0305 | `notes/arrow_night_2026-12-09/model_check_out.txt, line 18` |
| beside, model (home, no device, 6 qubits): relaxation + Z turn, other sign | s1 D=-0.0000 s2 D=-0.0023 s4 D=-0.0305 | `notes/arrow_night_2026-12-09/model_check_out.txt, line 19` |

## kingston scan

| number | value | read from |
|---|---|---|
| scored edges; FALLS WITH CZ | 167; 148 | `results/edge-repeat-K-2026-12-09/edges_kingston/score.json, edges, falls` |
| NEGATIVE AT K | 37-45 | `results/edge-repeat-K-2026-12-09/edges_kingston/score.json, negative_at_kmax` |
| 37-45: d (SE), word, mean at k = 16 | +1.236 (0.010), FALLS WITH CZ, -0.2835 | `results/edge-repeat-K-2026-12-09/edges_kingston/score.json, rows[edge=37-45]` |
| d over the edges: lowest, quarter, median, three quarters, highest (computed from the d column at positions int(p x (n - 1)); with 167 edges the methods part at three quarters: the night's README gives 0.181 (position int(p x n)), linear interpolation 0.180) | -0.027, 0.020, 0.044, 0.179, 1.236 | `results/edge-repeat-K-2026-12-09/edges_kingston/score.json, rows[].d` |
| beside: edges with d below 0 by more than 2 SE (computed from the rows) | 148-149 -0.027, 25-26 -0.024, 24-25 -0.017 | `results/edge-repeat-K-2026-12-09/edges_kingston/score.json, rows[].d, se` |
| charged seconds | 18 s | `results/edge-repeat-K-2026-12-09/edges_kingston/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| avoid list: edges (a, b, c); low qubits (c, added after the data) | 44 (1, 42, 2); [79] | `results/edge-repeat-K-2026-12-09/edges_kingston/avoid_edges.json, counts, low_qubits` |

## return night (question 1)

| number | value | read from |
|---|---|---|
| 0101..., s = 1: P (SE), P_exact, model low..high, word | 0.301 (0.007), 0.551, 0.409..0.507, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt01_s1` |
| 0101..., s = 2: P (SE), P_exact, model low..high, word | 0.086 (0.004), 0.157, 0.087..0.133, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt01_s2` |
| 0101..., s = 4: P (SE), P_exact, model low..high, word | 0.021 (0.002), 0.052, 0.016..0.037, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt01_s4` |
| 0101..., s = 6: P (SE), P_exact, model low..high, word | 0.012 (0.002), 0.030, 0.005..0.019, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt01_s6` |
| 0101..., s = 8: P (SE), P_exact, model low..high, word | 0.013 (0.002), 0.026, 0.003..0.014, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt01_s8` |
| 0101..., readout circuit (s = 0): P (SE) | 0.776 (0.007) | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt01_readout` |
| 1010..., s = 1: P (SE), P_exact, model low..high, word | 0.334 (0.007), 0.551, 0.409..0.507, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_s1` |
| 1010..., s = 2: P (SE), P_exact, model low..high, word | 0.113 (0.005), 0.157, 0.087..0.133, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_s2` |
| 1010..., s = 4: P (SE), P_exact, model low..high, word | 0.035 (0.003), 0.052, 0.016..0.037, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_s4` |
| 1010..., s = 6: P (SE), P_exact, model low..high, word | 0.020 (0.002), 0.030, 0.005..0.019, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_s6` |
| 1010..., s = 8: P (SE), P_exact, model low..high, word | 0.017 (0.002), 0.026, 0.003..0.014, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_s8` |
| 1010..., readout circuit (s = 0): P (SE) | 0.746 (0.007) | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_readout` |
| 00...0, s = 1: P (SE), P_exact, model low..high, word | 0.402 (0.008), 0.551, 0.409..0.507, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_s1` |
| 00...0, s = 2: P (SE), P_exact, model low..high, word | 0.117 (0.005), 0.157, 0.087..0.133, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_s2` |
| 00...0, s = 4: P (SE), P_exact, model low..high, word | 0.036 (0.003), 0.052, 0.016..0.037, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_s4` |
| 00...0, s = 6: P (SE), P_exact, model low..high, word | 0.024 (0.002), 0.030, 0.005..0.019, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_s6` |
| 00...0, s = 8: P (SE), P_exact, model low..high, word | 0.021 (0.002), 0.026, 0.003..0.014, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_s8` |
| 00...0, readout circuit (s = 0): P (SE) | 0.821 (0.006) | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_readout` |
| charged seconds | 21 s | `results/return-night-2026-12-10/ret/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| R-1 (declared): the record's sentence | R-1 (at s = 2, \|0101...> or \|1010...> reads ABOVE THE EXACT): fails. Both alternating starts read BE | `results/return-night-2026-12-10/README.md, line 28` |

## works cited (not from the records)

| number | value | read from |
|---|---|---|
| [1] Peters et al. 2022: forward-and-back circuits to choose qubits: prior work of the edge scan | introduction (related work); section 5 | `PRX Quantum 3, 040333; arXiv:2201.00445` |
| [2] Harris et al. 2026: mirror-shaped folding (U U-dagger)^((r-1)/2) U, one order, ibm_fez, 100 qubits | introduction (related work); the paragraph for users of mirror circuits | `arXiv:2603.10224` |
| [3] Martiel et al. 2026: fidelity from the circuit's structure and code syndromes, no classical simulation | introduction (related work), one sentence | `arXiv:2607.25941 (v3)` |
| [4] Liu and Zhang 2026: incoherent error grows with the rounds, coherent first as their square (theory) | section 6, discussion, one sentence (P_F and P_B against s, not D) | `arXiv:2601.04856` |
