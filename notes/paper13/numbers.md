# Paper 13: the numbers the text quotes (made by `extract_numbers.py`; do not edit by hand)

Each value is read from the committed record named beside it. "Beside" rows are not declared words.
Values are rounded at the place shown by the paper's rounding below (`halfaway.py`).

**The paper's rounding (2026-12-17, after the second hand):** a number computed from a record is rounded at the
place shown, an exact half away from zero, as the records' READMEs do (so -0.011875 is written -0.0119); a number
quoted from a README is quoted as written. Python's own formatting rounds the binary value, so a value computed
here can differ from that rule only at an exact decimal half; the second hand found one such row (the size
night's B, the same qubits followed across n, quoted from the README as -0.0119).

**Since 2026-12-18 (home, after the last second hand):** the tables and this file read every record value
through `halfaway.py`, which takes a float to 12 significant digits and rounds that decimal half away from
zero; the second hand had found 15 table cells written by Python's rounding (for example the twirl night's B
twirled D, stored as -0.034749999999999996, the binary form of -0.03475: -0.0348 here and in the paper; the
twirl night's own `score.txt` and README print -0.0347).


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
| SQ-A q101: \|1> change over 2 tau_M (SE), word | +0.171 (0.013), MOVES WITH THE WAIT | `results/split-2026-12-04/split/score.json, SQ_A.101` |
| SQ-A q102: \|1> change over 2 tau_M (SE), word | +0.169 (0.017), MOVES WITH THE WAIT | `results/split-2026-12-04/split/score.json, SQ_A.102` |
| SQ-A q103: \|1> change over 2 tau_M (SE), word | +0.397 (0.014), MOVES WITH THE WAIT | `results/split-2026-12-04/split/score.json, SQ_A.103` |
| SQ-A q104: \|1> change over 2 tau_M (SE), word | +0.213 (0.011), MOVES WITH THE WAIT | `results/split-2026-12-04/split/score.json, SQ_A.104` |
| SQ-B 101-102: d over 16 CZ (SE), word | +0.090 (0.009), FALLS WITH CZ | `results/split-2026-12-04/split/score.json, SQ_B.101-102` |
| SQ-B 102-103: d over 16 CZ (SE), word | +1.163 (0.012), FALLS WITH CZ | `results/split-2026-12-04/split/score.json, SQ_B.102-103` |
| SQ-B 103-104: d over 16 CZ (SE), word | +0.028 (0.006), FALLS WITH CZ | `results/split-2026-12-04/split/score.json, SQ_B.103-104` |
| SQ-A' q101: DD minus no DD (SE), word | +0.032 (0.013), RAISED BY DD | `results/split-2026-12-04/split/score.json, SQ_A2.101` |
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
| beside: edges with d below 0 by more than 2 SE (computed from the rows) | 81-82 -0.491, 57-67 -0.217, 47-57 -0.177, 82-83 -0.090, 96-103 -0.037, 98-111 -0.022 | `results/edge-scan-2026-12-07/edges/score.json, rows[].d, se` |
| charged seconds | 18 s | `results/edge-scan-2026-12-07/edges/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| avoid list: edges (a, b, c); low qubits (c, added after the data) | 49 (3, 43, 10); [20, 49, 57, 82, 149] | `results/edge-scan-2026-12-07/avoid_edges.json, counts, low_qubits` |
| beside: own <Z> of 82 and 83 on 82-83, k= 0 (second hand) | 82 -0.414, 83 +0.707 | `notes/workplace_vs_2026-12-08/vs_30/out_q83.txt, line 1` |
| beside: own <Z> of 82 and 83 on 82-83, k=16 (second hand) | 82 +0.794, 83 -0.323 | `notes/workplace_vs_2026-12-08/vs_30/out_q83.txt, line 2` |
| second hand (home VS, own code): agreement | all 173 edges agree with `edges/score.json` (d, SE, | `results/edge-scan-2026-12-07/README.md, line 67` |

## arrow night (question 3)

| number | value | read from |
|---|---|---|
| A, s = 1: P_F, P_B, D = P_F - P_B (SE), word | 0.4880, 0.5180, -0.030 (0.011), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, A_s1` |
| A, s = 2: P_F, P_B, D = P_F - P_B (SE), word | 0.3923, 0.4910, -0.099 (0.011), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, A_s2` |
| A, s = 4: P_F, P_B, D = P_F - P_B (SE), word | 0.2735, 0.3580, -0.085 (0.010), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, A_s4` |
| B, s = 1: P_F, P_B, D = P_F - P_B (SE), word | 0.5178, 0.5875, -0.070 (0.011), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, B_s1` |
| B, s = 2: P_F, P_B, D = P_F - P_B (SE), word | 0.3305, 0.5295, -0.199 (0.011), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, B_s2` |
| B, s = 4: P_F, P_B, D = P_F - P_B (SE), word | 0.1063, 0.2543, -0.148 (0.008), BACKWARD FIRST RETURNS MORE | `results/arrow-night-2026-12-09/arrow/score.json, B_s4` |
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
| 0101..., s = 4: P (SE), P_exact, model low..high, word | 0.022 (0.002), 0.052, 0.016..0.037, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt01_s4` |
| 0101..., s = 6: P (SE), P_exact, model low..high, word | 0.012 (0.002), 0.030, 0.005..0.019, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt01_s6` |
| 0101..., s = 8: P (SE), P_exact, model low..high, word | 0.013 (0.002), 0.026, 0.003..0.014, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt01_s8` |
| 0101..., readout circuit (s = 0): P (SE) | 0.777 (0.007) | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt01_readout` |
| 1010..., s = 1: P (SE), P_exact, model low..high, word | 0.334 (0.007), 0.551, 0.409..0.507, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_s1` |
| 1010..., s = 2: P (SE), P_exact, model low..high, word | 0.113 (0.005), 0.157, 0.087..0.133, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_s2` |
| 1010..., s = 4: P (SE), P_exact, model low..high, word | 0.036 (0.003), 0.052, 0.016..0.037, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_s4` |
| 1010..., s = 6: P (SE), P_exact, model low..high, word | 0.020 (0.002), 0.030, 0.005..0.019, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_s6` |
| 1010..., s = 8: P (SE), P_exact, model low..high, word | 0.017 (0.002), 0.026, 0.003..0.014, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_s8` |
| 1010..., readout circuit (s = 0): P (SE) | 0.746 (0.007) | `results/return-night-2026-12-10/ret/score.json, rows.ret_alt10_readout` |
| 00...0, s = 1: P (SE), P_exact, model low..high, word | 0.402 (0.008), 0.551, 0.409..0.507, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_s1` |
| 00...0, s = 2: P (SE), P_exact, model low..high, word | 0.118 (0.005), 0.157, 0.087..0.133, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_s2` |
| 00...0, s = 4: P (SE), P_exact, model low..high, word | 0.037 (0.003), 0.052, 0.016..0.037, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_s4` |
| 00...0, s = 6: P (SE), P_exact, model low..high, word | 0.024 (0.002), 0.030, 0.005..0.019, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_s6` |
| 00...0, s = 8: P (SE), P_exact, model low..high, word | 0.021 (0.002), 0.026, 0.003..0.014, BELOW THE EXACT | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_s8` |
| 00...0, readout circuit (s = 0): P (SE) | 0.821 (0.006) | `results/return-night-2026-12-10/ret/score.json, rows.ret_zeros_readout` |
| charged seconds | 21 s | `results/return-night-2026-12-10/ret/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| R-1 (declared): the record's sentence | R-1 (at s = 2, \|0101...> or \|1010...> reads ABOVE THE EXACT): fails. Both alternating starts read BE | `results/return-night-2026-12-10/README.md, line 28` |

## question 3: the CZ-wise turn (computation, no device)

| number | value | read from |
|---|---|---|
| Z turn 0.05 on both qubits of every CZ, no relaxation, 12 qubits: D at s = 1, 2, 4 | -0.0206, -0.0775, -0.0193 | `notes/coherent_cz_2026-12-17/out_2026-12-16.json, plain.both_0.05_s*` |
| Z turn -0.05 on both qubits of every CZ, no relaxation, 12 qubits: D at s = 1, 2, 4 | -0.0206, -0.0775, -0.0193 | `notes/coherent_cz_2026-12-17/out_2026-12-16.json, plain.both_-0.05_s*` |
| Z turn 0.1 on both qubits of every CZ, no relaxation, 12 qubits: D at s = 1, 2, 4 | -0.0558, -0.1128, -0.0010 | `notes/coherent_cz_2026-12-17/out_2026-12-16.json, plain.both_0.1_s*` |
| Z turn 0.1, s = 2: P_F, P_B | 0.274, 0.386 | `notes/coherent_cz_2026-12-17/out_2026-12-16.json, plain.both_0.1_s2` |
| twirled (200 random Pauli pairs around every CZ), Z turn 0.05, s = 2: D (SE over the twirls), P_F, P_B | -0.0050 (0.0015), 0.938, 0.943 | `notes/coherent_cz_2026-12-17/out_2026-12-16.json, twirled.both_0.05_s2` |
| twirled (200 random Pauli pairs around every CZ), Z turn 0.1, s = 2: D (SE over the twirls), P_F, P_B | -0.0106 (0.0048), 0.773, 0.784 | `notes/coherent_cz_2026-12-17/out_2026-12-16.json, twirled.both_0.1_s2` |
| twirled, exact average over the Pauli pairs (density matrix, no sampling), Z turn 0.05, s = 2: D, P_F, P_B | -0.002883, 0.937561, 0.940444 | `notes/coherent_cz_2026-12-17/exact_twirl_2026-12-17.json, 0.05` |
| twirled, exact average over the Pauli pairs (density matrix, no sampling), Z turn 0.1, s = 2: D, P_F, P_B | -0.009349, 0.774350, 0.783699 | `notes/coherent_cz_2026-12-17/exact_twirl_2026-12-17.json, 0.1` |
| beside: the turn on the first qubit of every CZ only, 0.05: D at s = 1, 2, 4 | +0.0000, -0.0000, +0.0000 | `notes/coherent_cz_2026-12-17/out_2026-12-16.json, plain.first_0.05_s*` |
| beside: the turn on the second qubit of every CZ only, 0.05: D at s = 1, 2, 4 | -0.0046, -0.0291, -0.0028 | `notes/coherent_cz_2026-12-17/out_2026-12-16.json, plain.second_0.05_s*` |

## size night (question 2)

| number | value | read from |
|---|---|---|
| A, n = 4: interior mean (SE) | 0.9420 (0.0026) | `results/size-night-2026-12-11/size/score.json, size_A_n4_mirror` |
| A, n = 8: interior mean (SE), Delta vs n = 4 (SE), word | 0.9265 (0.0017), -0.0155 (0.0031), MORE LOSS AT LARGER n | `results/size-night-2026-12-11/size/score.json, size_A_n8_mirror` |
| A, n = 12: interior mean (SE), Delta vs n = 4 (SE), word | 0.9167 (0.0014), -0.0253 (0.0029), MORE LOSS AT LARGER n | `results/size-night-2026-12-11/size/score.json, size_A_n12_mirror` |
| A, n = 16: interior mean (SE), Delta vs n = 4 (SE), word | 0.8744 (0.0013), -0.0676 (0.0029), MORE LOSS AT LARGER n | `results/size-night-2026-12-11/size/score.json, size_A_n16_mirror` |
| A, n = 16 in blocks of 4: interior mean (SE), Delta vs n = 4 (SE), word | 0.8840 (0.0016), -0.0580 (0.0031), MORE LOSS AT LARGER n | `results/size-night-2026-12-11/size/score.json, size_A_n16_blocks4` |
| B, n = 4: interior mean (SE) | 0.9608 (0.0022) | `results/size-night-2026-12-11/size/score.json, size_B_n4_mirror` |
| B, n = 8: interior mean (SE), Delta vs n = 4 (SE), word | 0.9192 (0.0017), -0.0416 (0.0028), MORE LOSS AT LARGER n | `results/size-night-2026-12-11/size/score.json, size_B_n8_mirror` |
| B, n = 12: interior mean (SE), Delta vs n = 4 (SE), word | 0.9138 (0.0014), -0.0470 (0.0026), MORE LOSS AT LARGER n | `results/size-night-2026-12-11/size/score.json, size_B_n12_mirror` |
| B, n = 16: interior mean (SE), Delta vs n = 4 (SE), word | 0.8941 (0.0013), -0.0666 (0.0025), MORE LOSS AT LARGER n | `results/size-night-2026-12-11/size/score.json, size_B_n16_mirror` |
| B, n = 16 in blocks of 4: interior mean (SE), Delta vs n = 4 (SE), word | 0.9391 (0.0013), -0.0216 (0.0025), MORE LOSS AT LARGER n | `results/size-night-2026-12-11/size/score.json, size_B_n16_blocks4` |
| S-1 (declared): the record's sentence | S-1 (at n = 16, MORE LOSS AT LARGER n in both arrangements, and SAME PER QUBIT for the blocks in both): fails. | `results/size-night-2026-12-11/README.md, line 27` |
| charged seconds | 29 s | `results/size-night-2026-12-11/size/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| beside: the same qubits (positions 1-2) followed across n, A: Delta n = 8, 12, 16, blocks | \| A \| -0.0072 (0.0038) \| -0.0080 (0.0038) \| -0.0135 (0.0039) \| -0.0082 (0.0038) \| | `results/size-night-2026-12-11/README.md, line 54` |
| beside: the same qubits followed across n, B | \| B \| -0.0119 (0.0033) \| -0.0363 (0.0037) \| -0.0653 (0.0040) \| -0.0026 (0.0031) \| | `results/size-night-2026-12-11/README.md, line 55` |
| beside: the whole n = 16 chain minus the blocks, eight block-interior qubits | On the eight block-interior qubits, the whole n = 16 chain minus the blocks: A -0.0174 (0.0024) (without qubit 90 | `results/size-night-2026-12-11/README.md, line 57` |
| beside: the whole n = 16 chain minus the blocks (continued) | -0.0182 (0.0022)); B -0.0698 (0.0023). The same qubit with the same gates returns less when its chain is one long | `results/size-night-2026-12-11/README.md, line 58` |
| beside: qubit 90 read about half 0 and half 1 | - Qubit 90 (A, chain position 14) read about half 0 and half 1 that night, also with nothing done to it: P(0) = 0.529 | `results/size-night-2026-12-11/README.md, line 40` |
| beside: independent gate errors alone (p2 0.01  p1 0.0005), whole n = 16 minus blocks on the block interiors (model, home, no device) | block interiors, whole n16 minus blocks: -0.0047 | `notes/size_night_2026-12-11/model_check_spread_out.txt, line 4` |
| beside: independent gate errors alone (p2 0.005  p1 0.0003), whole n = 16 minus blocks on the block interiors (model, home, no device) | block interiors, whole n16 minus blocks: -0.0027 | `notes/size_night_2026-12-11/model_check_spread_out.txt, line 9` |

## arrow-phase test

| number | value | read from |
|---|---|---|
| A: slope of D over \|phi\| <= 0.1 per radian (SE), words | -0.255 (0.080), D MOVES WITH THE PHASE, THE SIGN DOES NOT TURN | `results/arrow-phase-2026-12-11/phase/score.json, A_s2` |
| A: D at phi = 0 (SE) | -0.077 (0.013) | `results/arrow-phase-2026-12-11/phase/score.json, A_s2.points[phi=0]` |
| beside (declared): A: where the line crosses 0 | phi = -0.33 | `results/arrow-phase-2026-12-11/phase/score.json, A_s2.beside_zero_crossing_phi` |
| B: slope of D over \|phi\| <= 0.1 per radian (SE), words | -0.155 (0.079), D DOES NOT MOVE WITH THE PHASE, THE SIGN DOES NOT TURN | `results/arrow-phase-2026-12-11/phase/score.json, B_s2` |
| B: D at phi = 0 (SE) | -0.168 (0.013) | `results/arrow-phase-2026-12-11/phase/score.json, B_s2.points[phi=0]` |
| beside (declared): B: where the line crosses 0 | phi = -1.10 | `results/arrow-phase-2026-12-11/phase/score.json, B_s2.beside_zero_crossing_phi` |
| AP-1 (D MOVES WITH THE PHASE at both places) | DOES NOT HOLD | `results/arrow-phase-2026-12-11/phase/score.json, AP_1` |
| charged seconds | 24 s | `results/arrow-phase-2026-12-11/phase/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| beside: where each return is largest (parabola through seven points) | - Where each return is largest. A parabola through the seven points puts the top of each return at a small | `results/arrow-phase-2026-12-11/README.md, line 44` |

## fez repeat scan

| number | value | read from |
|---|---|---|
| ER-1 (27-28, 63-64, 102-103 in the new top quarter): word; their d | HOLDS; 63-64 +1.177, 102-103 +1.105, 27-28 +0.776 | `results/edge-repeat-F-2026-12-12/edges/repeat.json, ER1, ER1_c` |
| ER-2: kept of the 2026-12-07 top quarter, p (SE), words at 0.4, 0.5, 0.6 | 37 of 43, 0.860 (0.053), {'0.4': 'STAYS', '0.5': 'STAYS', '0.6': 'STAYS'} | `results/edge-repeat-F-2026-12-12/edges/repeat.json, ER2` |
| FALLS WITH CZ; NEGATIVE AT K | 146 of 173; ['63-64', '102-103', '0-1'] | `results/edge-repeat-F-2026-12-12/edges/score.json, falls, edges, negative_at_kmax` |
| charged seconds | 18 s | `results/edge-repeat-F-2026-12-12/edges/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| avoid list: edges (a, b, c); low qubits (c, added after the data) | 51 (3, 43, 15); [41, 49, 82, 96, 148, 149, 154] | `results/edge-repeat-F-2026-12-12/edges/avoid_edges.json, counts, low_qubits` |
| beside (declared): qubits below 0.5 at k = 0 on each night | - Beside, as declared: qubits below 0.5 at k = 0: 2026-12-07 20, 49, 57, 82, 149; 2026-12-12 41, 49, 82, 96, 148, 149, | `results/edge-repeat-F-2026-12-12/README.md, line 30` |
| beside (declared): qubits below 0.5 at k = 0 (continued) | 154; on both 49, 82, 149. | `results/edge-repeat-F-2026-12-12/README.md, line 31` |
| beside: d's quartiles then and now; rank correlation | 0.017, 0.035, 0.115 then; 0.020, 0.036, 0.151 now. Rank correlation of d between the two nights over the 173 edges: | `results/edge-repeat-F-2026-12-12/README.md, line 41` |
| beside: rank correlation (continued) | 0.73 (Spearman). | `results/edge-repeat-F-2026-12-12/README.md, line 42` |
| beside: the two avoid lists | - The two avoid lists share 44 edges. Only on 2026-12-07: 103-104, 131-132, 20-21, 47-57, 57-67. Only now: 1-2, | `results/edge-repeat-F-2026-12-12/README.md, line 43` |
| the two lists: edges in one list only, by reason (computed from the two lists; added 2026-12-17 after the second hand) | 12: (c) alone 5, (b) alone 6, both 1 (96-103) | `results/edge-scan-2026-12-07/avoid_edges.json and results/edge-repeat-F-2026-12-12/edges/avoid_edges.json, edges[].reasons` |

## does avoiding pay

| number | value | read from |
|---|---|---|
| G0: m (SE), P(all 0) | 0.9068 (0.0014), 0.369 | `results/avoid-pays-2026-12-14/pays/score.json, chains.G0` |
| G1: m (SE), P(all 0) | 0.9192 (0.0013), 0.419 | `results/avoid-pays-2026-12-14/pays/score.json, chains.G1` |
| G2: m (SE), P(all 0) | 0.9170 (0.0014), 0.402 | `results/avoid-pays-2026-12-14/pays/score.json, chains.G2` |
| W0: m (SE), P(all 0) | 0.8789 (0.0016), 0.269 | `results/avoid-pays-2026-12-14/pays/score.json, chains.W0` |
| W1: m (SE), P(all 0) | 0.8356 (0.0017), 0.102 | `results/avoid-pays-2026-12-14/pays/score.json, chains.W1` |
| W2: m (SE), P(all 0) | 0.9051 (0.0015), 0.342 | `results/avoid-pays-2026-12-14/pays/score.json, chains.W2` |
| m(G), m(W), D (SE), word | 0.9143, 0.8732, +0.0411 (0.0012), G KEEPS MORE | `results/avoid-pays-2026-12-14/pays/score.json, G, W, D, se, word` |
| AV-1 (G KEEPS MORE) | HOLDS | `results/avoid-pays-2026-12-14/pays/score.json, av1` |
| beside (declared): the model's D | +0.081 | `results/avoid-pays-2026-12-14/pays/score.json, model.D` |
| charged seconds, main job | 21 s | `results/avoid-pays-2026-12-14/pays/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| charged seconds, small readout job | 4 s | `results/avoid-pays-2026-12-14/pre/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| the list: edges ((a), (b), (c), (e), (e) alone); readout-rule low qubits (e, added after data) | 61 (3, 43, 15, 16, 10); [25, 81, 83, 102, 113, 148] | `results/avoid-pays-2026-12-14/avoid_edges_e.json, counts, low_qubits_e` |
| beside: readout does not carry the difference | - Readout does not carry the difference: the interior P(reads 0) on each chain's \|0...0> readout is G 0.980, W 0.988 | `results/avoid-pays-2026-12-14/README.md, line 53` |
| beside: most of W's loss on a few qubits | - Most of W's loss sits on a few qubits (`beside/per_qubit.txt`, mirror / readout0): 149 0.411 / 0.979 and 150 | `results/avoid-pays-2026-12-14/README.md, line 55` |
| beside: most of W's loss on a few qubits (continued) | 0.724 / 1.000 in W1; 49 0.664 / 0.990 in W0. 49 and 149 were below 0.5 at k = 0 on both 2026-12-07 and 2026-12-12 | `results/avoid-pays-2026-12-14/README.md, line 56` |
| beside: W2 holds no low qubit | (reason (c)). W2, which has no low qubit (its 5 listed bonds are by (b)), reads 0.905, near G0's 0.907. | `results/avoid-pays-2026-12-14/README.md, line 57` |
| the second hand's note on the SE | PC's files). Its note on the SE: the declaration's "the chains' SEs in quadrature" taken literally (the six SEs without | `results/avoid-pays-2026-12-14/README.md, line 72` |
| the second hand's note on the SE (continued) | the thirds of the arm means) gives 0.0036; the 0.0012 recorded is the SE of the difference of the two arm means. D is | `results/avoid-pays-2026-12-14/README.md, line 73` |
| computed from the per-qubit beside file (added 2026-12-17 after the second hand): W's mean drop (readout0 - mirror over the interior qubits), G's | 0.115, 0.066 | `results/avoid-pays-2026-12-14/beside/per_qubit.txt` |
| 149, 150 and 49: their part of W's mean drop, and its share | 0.039 of 0.115 (share 0.34) | `results/avoid-pays-2026-12-14/beside/per_qubit.txt` |
| 149, 150 and 49: their drop beyond G's mean drop, on W's mean, against D | 0.032 of D 0.041 (about 79%) | `results/avoid-pays-2026-12-14/beside/per_qubit.txt; D from pays/score.json` |
| 149, 150 and 49: readout0 (mirror / readout0) | 49 0.664 / 0.990, 149 0.411 / 0.979, 150 0.724 / 1.000 | `results/avoid-pays-2026-12-14/beside/per_qubit.txt` |

## the twirl test

| number | value | read from |
|---|---|---|
| A, s = 2: plain D (SE), twirled D (SE), twirled - plain (SE) | -0.0876 (0.0086), +0.0055 (0.0105), +0.0931 (0.0136) | `results/twirl-arrow-2026-12-17/twirl/score.json, A_s2` |
| A: TW-1, TW-2 (declared words) | PLAIN D NEGATIVE; TWIRL SHRINKS D TO NEAR 0 | `results/twirl-arrow-2026-12-17/twirl/score.json, A_s2.word_TW1, word_TW2` |
| A: plain P_F, P_B; twirled P_F, P_B | 0.4158, 0.5034; 0.4064, 0.4009 | `results/twirl-arrow-2026-12-17/twirl/score.json, A_s2` |
| beside, not declared: A, the share of the plain D taken away, (twirled - plain) / -plain (computed from the row) | 1.06 | `results/twirl-arrow-2026-12-17/twirl/score.json, A_s2.diff, plain.D` |
| B, s = 2: plain D (SE), twirled D (SE), twirled - plain (SE) | -0.2005 (0.0073), -0.0348 (0.0123), +0.1658 (0.0143) | `results/twirl-arrow-2026-12-17/twirl/score.json, B_s2` |
| B: TW-1, TW-2 (declared words) | PLAIN D NEGATIVE; TWIRL SHRINKS D, NOT TO 0 | `results/twirl-arrow-2026-12-17/twirl/score.json, B_s2.word_TW1, word_TW2` |
| B: plain P_F, P_B; twirled P_F, P_B | 0.3428, 0.5433; 0.3990, 0.4338 | `results/twirl-arrow-2026-12-17/twirl/score.json, B_s2` |
| beside, not declared: B, the share of the plain D taken away, (twirled - plain) / -plain (computed from the row) | 0.83 | `results/twirl-arrow-2026-12-17/twirl/score.json, B_s2.diff, plain.D` |
| main job: 128 circuits x 500 shots; charged seconds | 20 s | `results/twirl-arrow-2026-12-17/twirl/job/raw_counts.json, metrics.usage.qpu_charge_time_seconds` |
| second hand (home VS, own code, record opened last): agreement | all agree | `results/twirl-arrow-2026-12-17/README.md, line 49` |

## the twirl test: the two explanations under the twirl (computations, no device)

| number | value | read from |
|---|---|---|
| (i) per step, 6 qubits, relaxation 0.02 and Z turn +0.1, s = 2: plain D, twirled D (200 twirls, every one equal) | +0.0023, +0.0023 | `notes/paper13/twirl_models_2026-12-18/model_i_twirl_2026-12-18.json, plain/twirled.relaxation + Z turn.2` |
| (i) per step, 6 qubits, relaxation 0.02 and Z turn -0.1, s = 2: plain D, twirled D (200 twirls, every one equal) | -0.0023, -0.0023 | `notes/paper13/twirl_models_2026-12-18/model_i_twirl_2026-12-18.json, plain/twirled.relaxation + Z turn, other sign.2` |
| (ii) per CZ, 12 qubits, Z turn 0.05, s = 2: plain D, twirled D (exact mean), share taken away | -0.0775, -0.0029, 0.96 | `notes/paper13/twirl_models_2026-12-18/model_i_twirl_2026-12-18.json, ii.0.05` |
| (ii) per CZ, 12 qubits, Z turn 0.1, s = 2: plain D, twirled D (exact mean), share taken away | -0.1128, -0.0093, 0.92 | `notes/paper13/twirl_models_2026-12-18/model_i_twirl_2026-12-18.json, ii.0.1` |

## works cited (not from the records)

| number | value | read from |
|---|---|---|
| [1] Peters et al. 2022: forward-and-back circuits to choose qubits: prior work of the edge scan | introduction (related work); section 5 | `PRX Quantum 3, 040333; arXiv:2201.00445` |
| [2] Harris et al. 2026: mirror-shaped folding (U U-dagger)^((r-1)/2) U, one order, ibm_fez, 100 qubits | introduction (related work); the paragraph for users of mirror circuits | `arXiv:2603.10224` |
| [3] Martiel et al. 2026: fidelity from the circuit's structure and code syndromes, no classical simulation | introduction (related work), one sentence | `arXiv:2607.25941 (v3)` |
| [4] Liu and Zhang 2026: incoherent error grows with the rounds, coherent first as their square (theory) | section 6, discussion, one sentence (P_F and P_B against s, not D) | `arXiv:2601.04856` |
