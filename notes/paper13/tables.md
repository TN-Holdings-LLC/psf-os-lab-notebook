# Paper 13: tables 1 to 10 (made by `make_tables.py` from the records; do not edit by hand)

## Table 1. The DD night (2026-12-03): DD minus no DD (SE) and the declared words

From `results/dd-night-2026-12-03b/dd/dd_side.json`.

| item | DD minus no DD (SE) | word |
|---|---|---|
| DQ1 (d) | -0.000 (0.019) | NO CHANGE SEEN |
| DQ1 (de) | -0.003 (0.018) | NO CHANGE SEEN |
| DQ1 (raw W excess) | -0.002 (0.034) | NO CHANGE SEEN |
| DQ2 q101 | +0.009 (0.025) | NO CHANGE SEEN |
| DQ2 q102 | +0.008 (0.026) | NO CHANGE SEEN |
| DQ2 q103 | -0.004 (0.026) | NO CHANGE SEEN |
| DQ2 q104 | +0.033 (0.026) | NO CHANGE SEEN |

DQ1: the t = 3 lean of three rulers (d, de, the raw W's excess); DQ2: physical qubits 101 to 104 on the t = 4 |0> mirror. Binomial SEs; words at 2 SE as declared.

## Table 2. The split night (2026-12-04): change (SE) and the declared words

From `results/split-2026-12-04/split/score.json`.

| item | change | value (SE) | word |
|---|---|---|---|
| SQ-A q101 | \|1> change over 2 tau_M | +0.170 (0.013) | MOVES WITH THE WAIT |
| SQ-A q102 | \|1> change over 2 tau_M | +0.169 (0.017) | MOVES WITH THE WAIT |
| SQ-A q103 | \|1> change over 2 tau_M | +0.397 (0.014) | MOVES WITH THE WAIT |
| SQ-A q104 | \|1> change over 2 tau_M | +0.213 (0.011) | MOVES WITH THE WAIT |
| SQ-B 101-102 | d over 16 CZ | +0.090 (0.009) | FALLS WITH CZ |
| SQ-B 102-103 | d over 16 CZ | +1.163 (0.012) | FALLS WITH CZ |
| SQ-B 103-104 | d over 16 CZ | +0.028 (0.006) | FALLS WITH CZ |
| SQ-A' q101 | DD minus no DD | +0.031 (0.013) | RAISED BY DD |
| SQ-A' q102 | DD minus no DD | +0.013 (0.013) | NO CHANGE SEEN |
| SQ-A' q103 | DD minus no DD | +0.097 (0.012) | RAISED BY DD |
| SQ-A' q104 | DD minus no DD | +0.159 (0.012) | RAISED BY DD |
| SQ-A' pooled | DD minus no DD | +0.075 (0.006) | RAISED BY DD |

No prediction; the words were fixed before the data.

## Table 3. The edge scan (ibm_fez, 2026-12-07): every working coupler in one job

From `results/edge-scan-2026-12-07/edges/score.json`, `results/edge-scan-2026-12-07/avoid_edges.json`.

| item | value |
|---|---|
| scored edges | 173 |
| FALLS WITH CZ | 134 of 173 |
| NEGATIVE AT K | 63-64, 102-103, 27-28 |
| ES-1: 102-103, d (SE), word, mean <Z> at k = 16 | +1.112 (0.012), FALLS WITH CZ, -0.2015 |
| d: lowest, quarter, median, three quarters, highest | -0.491, 0.017, 0.035, 0.109, 1.218 |
| the list: edges (a, b, c) | 49 (3, 43, 10) |
| low qubits (c, added after the data) | 20, 49, 57, 82, 149 |

Quartiles at positions int(p x (n - 1)) of the sorted d. Rule (c) was added after the data, for placing circuits only.

## Table 4. Question 3, the arrow night (ibm_fez, 2026-12-09): F = U then U-dagger, B = U-dagger then U

From `results/arrow-night-2026-12-09/arrow/score.json`.

| place, s | P_F | P_B | D = P_F - P_B (SE) | word |
|---|---|---|---|---|
| A, s = 1 | 0.4880 | 0.5180 | -0.030 (0.011) | BACKWARD FIRST RETURNS MORE |
| A, s = 2 | 0.3922 | 0.4910 | -0.099 (0.011) | BACKWARD FIRST RETURNS MORE |
| A, s = 4 | 0.2735 | 0.3580 | -0.084 (0.010) | BACKWARD FIRST RETURNS MORE |
| B, s = 1 | 0.5178 | 0.5875 | -0.070 (0.011) | BACKWARD FIRST RETURNS MORE |
| B, s = 2 | 0.3305 | 0.5295 | -0.199 (0.011) | BACKWARD FIRST RETURNS MORE |
| B, s = 4 | 0.1062 | 0.2542 | -0.148 (0.008) | BACKWARD FIRST RETURNS MORE |

Beside (declared, no word): the sign of D at A and B, s = 1, 2, 4: same, same, same.

## Table 5. The arrow-phase test (ibm_fez, 2026-12-11): D(phi) = P_F - P_B (SE) at s = 2, slopes and words

From `results/arrow-phase-2026-12-11/phase/score.json`.

| phi (radians) | A | B |
|---|---|---|
| -0.20 | -0.038 (0.012) | -0.152 (0.011) |
| -0.10 | -0.063 (0.013) | -0.154 (0.012) |
| -0.05 | -0.074 (0.013) | -0.154 (0.013) |
| +0.00 | -0.077 (0.013) | -0.168 (0.013) |
| +0.05 | -0.087 (0.013) | -0.211 (0.012) |
| +0.10 | -0.120 (0.013) | -0.164 (0.013) |
| +0.20 | -0.091 (0.012) | -0.150 (0.012) |
| slope per radian (SE) | -0.255 (0.080) | -0.155 (0.079) |
| word (moves) | D MOVES WITH THE PHASE | D DOES NOT MOVE WITH THE PHASE |
| word (sign) | THE SIGN DOES NOT TURN | THE SIGN DOES NOT TURN |

AP-1 (D MOVES WITH THE PHASE at both places): DOES NOT HOLD.

## Table 6. Question 1, the return night (ibm_fez, 2026-12-10): P(start returns) (SE), the exact value, the model's range and the word

From `results/return-night-2026-12-10/ret/score.json`.

| start | circuit | P (SE) | P_exact | model | word |
|---|---|---|---|---|---|
| 0101... | readout (s = 0) | 0.776 (0.007) |  |  |  |
| 0101... | s = 1 | 0.301 (0.007) | 0.551 | 0.409 to 0.507 | BELOW THE EXACT |
| 0101... | s = 2 | 0.086 (0.004) | 0.157 | 0.087 to 0.133 | BELOW THE EXACT |
| 0101... | s = 4 | 0.021 (0.002) | 0.052 | 0.016 to 0.037 | BELOW THE EXACT |
| 0101... | s = 6 | 0.012 (0.002) | 0.030 | 0.005 to 0.019 | BELOW THE EXACT |
| 0101... | s = 8 | 0.013 (0.002) | 0.026 | 0.003 to 0.014 | BELOW THE EXACT |
| 1010... | readout (s = 0) | 0.746 (0.007) |  |  |  |
| 1010... | s = 1 | 0.334 (0.007) | 0.551 | 0.409 to 0.507 | BELOW THE EXACT |
| 1010... | s = 2 | 0.113 (0.005) | 0.157 | 0.087 to 0.133 | BELOW THE EXACT |
| 1010... | s = 4 | 0.035 (0.003) | 0.052 | 0.016 to 0.037 | BELOW THE EXACT |
| 1010... | s = 6 | 0.020 (0.002) | 0.030 | 0.005 to 0.019 | BELOW THE EXACT |
| 1010... | s = 8 | 0.017 (0.002) | 0.026 | 0.003 to 0.014 | BELOW THE EXACT |
| 00...0 | readout (s = 0) | 0.821 (0.006) |  |  |  |
| 00...0 | s = 1 | 0.402 (0.008) | 0.551 | 0.409 to 0.507 | BELOW THE EXACT |
| 00...0 | s = 2 | 0.117 (0.005) | 0.157 | 0.087 to 0.133 | BELOW THE EXACT |
| 00...0 | s = 4 | 0.036 (0.003) | 0.052 | 0.016 to 0.037 | BELOW THE EXACT |
| 00...0 | s = 6 | 0.024 (0.002) | 0.030 | 0.005 to 0.019 | BELOW THE EXACT |
| 00...0 | s = 8 | 0.021 (0.002) | 0.026 | 0.003 to 0.014 | BELOW THE EXACT |

The model's range is as declared (`prereg/return_night_2026-12-07.md`).

## Table 7. Question 2, the size night (ibm_fez, 2026-12-11): interior mean (SE), Delta against n = 4 (SE), word

From `results/size-night-2026-12-11/size/score.json`.

| arrangement | n | interior mean (SE) | Delta against n = 4 (SE) | word |
|---|---|---|---|---|
| A | 4 | 0.9420 (0.0026) | reference |  |
| A | 8 | 0.9265 (0.0017) | -0.0155 (0.0031) | MORE LOSS AT LARGER n |
| A | 12 | 0.9167 (0.0014) | -0.0253 (0.0029) | MORE LOSS AT LARGER n |
| A | 16 | 0.8744 (0.0013) | -0.0676 (0.0029) | MORE LOSS AT LARGER n |
| A | 16 in blocks of 4 | 0.8840 (0.0016) | -0.0580 (0.0031) | MORE LOSS AT LARGER n |
| B | 4 | 0.9607 (0.0022) | reference |  |
| B | 8 | 0.9192 (0.0017) | -0.0416 (0.0028) | MORE LOSS AT LARGER n |
| B | 12 | 0.9138 (0.0014) | -0.0470 (0.0026) | MORE LOSS AT LARGER n |
| B | 16 | 0.8941 (0.0013) | -0.0666 (0.0025) | MORE LOSS AT LARGER n |
| B | 16 in blocks of 4 | 0.9391 (0.0013) | -0.0216 (0.0025) | MORE LOSS AT LARGER n |

Binomial SEs; words at 2 SE as declared.

## Table 8. The twirl test (ibm_fez, 2026-12-17): plain and twirled at s = 2, D = P_F - P_B over 16 blocks (SE)

From `results/twirl-arrow-2026-12-17/twirl/score.json`.

| place | arm | P_F | P_B | D (SE) | twirled - plain (SE) | word |
|---|---|---|---|---|---|---|
| A | plain | 0.4158 | 0.5034 | -0.0876 (0.0086) |  | TW-1: PLAIN D NEGATIVE |
| A | twirled | 0.4064 | 0.4009 | +0.0055 (0.0105) | +0.0931 (0.0136) | TW-2: TWIRL SHRINKS D TO NEAR 0 |
| B | plain | 0.3427 | 0.5433 | -0.2005 (0.0073) |  | TW-1: PLAIN D NEGATIVE |
| B | twirled | 0.3990 | 0.4338 | -0.0347 (0.0123) | +0.1658 (0.0143) | TW-2: TWIRL SHRINKS D, NOT TO 0 |

SE = the spread of the 16 block values / 4; the difference's SE in quadrature. Words as declared (e7c78eba).

## Table 9. The edge scan again, part K (ibm_kingston, 2026-12-09; no prediction)

From `results/edge-repeat-K-2026-12-09/edges_kingston/score.json`, `results/edge-repeat-K-2026-12-09/edges_kingston/avoid_edges.json`.

| item | value |
|---|---|
| scored edges | 167 |
| FALLS WITH CZ | 148 of 167 |
| NEGATIVE AT K | 37-45 |
| 37-45: d (SE), word, mean <Z> at k = 16 | +1.236 (0.010), FALLS WITH CZ, -0.2835 |
| d: lowest, quarter, median, three quarters, highest | -0.027, 0.020, 0.044, 0.179, 1.236 |
| the list: edges (a, b, c) | 44 (1, 42, 2) |
| low qubits (c, added after the data) | 79 |

Quartiles at positions int(p x (n - 1)); with 167 edges other methods give 0.179 to 0.181 at three quarters.

## Table 10. Part F, ibm_fez again (2026-12-12): ER-1, ER-2, the scan, the list

From `results/edge-repeat-F-2026-12-12/edges/repeat.json`, `results/edge-repeat-F-2026-12-12/edges/score.json`, `results/edge-repeat-F-2026-12-12/edges/avoid_edges.json`.

| item | value |
|---|---|
| ER-1 (27-28, 63-64, 102-103 in the new top quarter) | HOLDS: 63-64 d +1.177, 102-103 d +1.105, 27-28 d +0.775 |
| ER-2 (at least half of the 2026-12-07 top quarter kept) | 37 of 43, p = 0.860 (SE 0.053); at 0.4, 0.5, 0.6: STAYS, STAYS, STAYS |
| FALLS WITH CZ | 146 of 173 |
| NEGATIVE AT K | 63-64, 102-103, 0-1 |
| the list: edges (a, b, c) | 51 (3, 43, 15) |
| low qubits (c, added after the data) | 41, 49, 82, 96, 148, 149, 154 |

## Table 11. Does avoiding pay (ibm_fez, 2026-12-14): the six chains, D and AV-1

From `results/avoid-pays-2026-12-14/pays/score.json`.

| chain | m (SE) | P(all 0) |
|---|---|---|
| G0 | 0.9068 (0.0014) | 0.369 |
| G1 | 0.9192 (0.0013) | 0.419 |
| G2 | 0.9170 (0.0014) | 0.402 |
| W0 | 0.8789 (0.0016) | 0.269 |
| W1 | 0.8356 (0.0017) | 0.102 |
| W2 | 0.9051 (0.0015) | 0.342 |

m(G) 0.9143, m(W) 0.8732, D = +0.0411 (SE 0.0012): G KEEPS MORE; AV-1 (G KEEPS MORE): HOLDS. Beside, declared: the model's D +0.081.
