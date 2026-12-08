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
| beside: qubits 82 and 83 on 82-83, k= 0 (second hand) | q82 clbit 44: 0 in 1172, 1 in 2828, <Z> -0.414; q83 clbit 45: 0 in 3413, 1 in 587, <Z> +0.707 | `notes/workplace_vs_2026-12-08/vs_30/out_q83.txt, line 1` |
| beside: qubits 82 and 83 on 82-83, k=16 (second hand) | q82 clbit 44: 0 in 3588, 1 in 412, <Z> +0.794; q83 clbit 45: 0 in 1355, 1 in 2645, <Z> -0.323 | `notes/workplace_vs_2026-12-08/vs_30/out_q83.txt, line 2` |
| second hand (home VS, own code): agreement | all 173 edges agree with `edges/score.json` (d, SE, | `results/edge-scan-2026-12-07/README.md, line 67` |
