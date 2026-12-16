# Paper 13: tables 7 to 10 (made by `make_tables.py` from the records; do not edit by hand)

## Table 7. Question 2 (the size night, 2026-12-11): interior mean (SE), Delta against n = 4 (SE), word

From `results/size-night-2026-12-11/size/score.json`. Binomial SEs; words at 2 SE as declared.

| | A: interior mean | A: Delta | A: word | B: interior mean | B: Delta | B: word |
|---|---|---|---|---|---|---|
| n = 4 | 0.9420 (0.0026) | reference |  | 0.9607 (0.0022) | reference |  |
| n = 8 | 0.9265 (0.0017) | -0.0155 (0.0031) | MORE LOSS AT LARGER n | 0.9192 (0.0017) | -0.0416 (0.0028) | MORE LOSS AT LARGER n |
| n = 12 | 0.9167 (0.0014) | -0.0253 (0.0029) | MORE LOSS AT LARGER n | 0.9138 (0.0014) | -0.0470 (0.0026) | MORE LOSS AT LARGER n |
| n = 16 | 0.8744 (0.0013) | -0.0676 (0.0029) | MORE LOSS AT LARGER n | 0.8941 (0.0013) | -0.0666 (0.0025) | MORE LOSS AT LARGER n |
| n = 16 in blocks of 4 | 0.8840 (0.0016) | -0.0580 (0.0031) | MORE LOSS AT LARGER n | 0.9391 (0.0013) | -0.0216 (0.0025) | MORE LOSS AT LARGER n |

## Table 8. The arrow-phase test (2026-12-11): D(phi) = P_F - P_B (SE) at s = 2, slopes and words

From `results/arrow-phase-2026-12-11/phase/score.json`.

| phi | -0.20 | -0.10 | -0.05 | +0.00 | +0.05 | +0.10 | +0.20 | slope per radian (SE) | words |
|---|---|---|---|---|---|---|---|---|---|
| A | -0.038 (0.012) | -0.063 (0.013) | -0.074 (0.013) | -0.077 (0.013) | -0.087 (0.013) | -0.120 (0.013) | -0.091 (0.012) | -0.255 (0.080) | D MOVES WITH THE PHASE; THE SIGN DOES NOT TURN |
| B | -0.152 (0.011) | -0.154 (0.012) | -0.154 (0.013) | -0.168 (0.013) | -0.211 (0.012) | -0.164 (0.013) | -0.150 (0.012) | -0.155 (0.079) | D DOES NOT MOVE WITH THE PHASE; THE SIGN DOES NOT TURN |

AP-1 (D MOVES WITH THE PHASE at both places): DOES NOT HOLD.

## Table 9. Part F, ibm_fez again (2026-12-12): ER-1, ER-2, the scan, the list

From `results/edge-repeat-F-2026-12-12/edges/repeat.json`, `edges/score.json`, `edges/avoid_edges.json`.

| item | value |
|---|---|
| ER-1 (27-28, 63-64, 102-103 in the new top quarter) | HOLDS: 63-64 d +1.177, 102-103 d +1.105, 27-28 d +0.775 |
| ER-2 (at least half of the 2026-12-07 top quarter kept) | 37 of 43, p = 0.860 (SE 0.053); at 0.4, 0.5, 0.6: STAYS, STAYS, STAYS |
| FALLS WITH CZ | 146 of 173 |
| NEGATIVE AT K | 63-64, 102-103, 0-1 |
| the list: edges (a, b, c) | 51 (3, 43, 15) |
| low qubits (c, added after the data) | 41, 49, 82, 96, 148, 149, 154 |

## Table 10. Does avoiding pay (2026-12-14): the six chains, D and AV-1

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
