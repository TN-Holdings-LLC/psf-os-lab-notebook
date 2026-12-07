# Where physical 101 to 104 on ibm_fez lose their signal, 2026-12-04: 35 circuits in one job

Declaration: `prereg/split_101_104_2026-12-04.md` (declared in e26d7896). Run script: `run_split_2026-12-04.sh`;
log: `run_log.txt`; words: `score.txt` (and `split/score.json`, the numbers behind them). This page gathers them.

- Fetch 2026-12-04 12:11 CET: pending ibm_marrakesh 0, **ibm_fez 0**, ibm_kingston 0 (`queue.txt`; at most 3: run).
- Build: 35 circuits, check 35 of 35 PASS. tau_M 1 446 dt (5.784 µs); k = 0, 2, 4, 8, 16.
- Job dc99vssaia7s73eph6tg on ibm_fez, submitted 12:11:46 CET, finished 12:12:37 CET; 35 circuits x 4 000 shots;
  SamplerV2's DD and twirling off (`split/job/submission.json`). Charged 39 s (formula 40.3 s, with the delays'
  term 40.5 s; psf-os model 42.3 s).
- No prediction was declared. The words below are the declared beside questions, read by the rules written before
  the data (2 SE, binomial SEs).

## SQ-A, waits (|1>: <Z> at 2 tau_M minus at tau = 0; the |0> preparation must stay within 2 SE)

| qubit | \|1> at tau = 0, tau_M/2, tau_M, 2 tau_M | change (SE) | \|0> change (SE) | word |
|---|---|---|---|---|
| 101 | -0.882, -0.822, -0.792, -0.712 | +0.171 (0.013) | +0.003 (0.007) | MOVES WITH THE WAIT |
| 102 | -0.747, -0.701, -0.639, -0.578 | +0.169 (0.017) | +0.019 (0.010) | MOVES WITH THE WAIT |
| 103 | -0.962, -0.833, -0.721, -0.565 | +0.397 (0.014) | +0.001 (0.002) | MOVES WITH THE WAIT |
| 104 | -0.982, -0.919, -0.857, -0.768 | +0.213 (0.011) | -0.003 (0.004) | MOVES WITH THE WAIT |

## SQ-B, CZ at a fixed length (mean over the edge's two ends of <Z> at k = 0 minus at k = 16)

| edge | <Z> of the two ends at k = 0, 2, 4, 8, 16 | change (SE) | word |
|---|---|---|---|
| 101-102 | (0.89, 0.86), (0.87, 0.87), (0.87, 0.86), (0.83, 0.85), (0.76, 0.82) | +0.090 (0.009) | FALLS WITH CZ |
| 102-103 | (0.89, 0.92), (0.61, 0.68), (0.21, 0.47), (-0.08, 0.07), (-0.40, -0.13) | +1.163 (0.012) | FALLS WITH CZ |
| 103-104 | (0.93, 0.95), (0.92, 0.96), (0.93, 0.95), (0.93, 0.95), (0.89, 0.94) | +0.028 (0.006) | FALLS WITH CZ |

## SQ-A', DD acts (<Z> with DD minus without, the same qubit in both)

| qubit | no DD | DD | difference (SE) | word |
|---|---|---|---|---|
| 101 | 0.805 | 0.837 | +0.032 (0.013) | RAISED BY DD |
| 102 | 0.819 | 0.832 | +0.013 (0.013) | NO CHANGE SEEN |
| 103 | 0.792 | 0.889 | +0.097 (0.012) | RAISED BY DD |
| 104 | 0.753 | 0.912 | +0.159 (0.012) | RAISED BY DD |
| pooled | | | +0.075 (0.006) | RAISED BY DD |

## The reading table (written before the data)

SQ-A: every qubit MOVES; SQ-B: every edge FALLS → **both; their shares from the slopes (beside)**.
SQ-A' RAISED BY DD (pooled, and on 101, 103, 104): by the declaration, DD acts on these qubits, so the DD night's
NO CHANGE SEEN on the mirror's 101 to 104 says that the mirror's low values do not come from what DD removes.

## Beside (no word; numbers for later)

- **102-103 stands apart.** Its two ends fall from about 0.9 at k = 0 to 0.65 at k = 2, 0.34 at k = 4, 0.00 at
  k = 8 and -0.26 at k = 16 (means of the two ends): past zero, which a loss of signal alone does not do (a pure
  decay tends to 0). Part of it looks like an error that adds up from CZ to CZ in one direction (guess, not measured).
  101-102 falls by 0.09 and 103-104 by 0.03 over the same 16 CZ. 102-103 is also the one edge of the three whose CZ is
  22 dt long in the record (17 dt on the other two).
- B' (neighbours |1> minus |0> at k = 16, mean over the edge's ends): 101-102 -0.008, 102-103 +0.011,
  103-104 -0.010: no large crosstalk from the neighbours' state.
- C (readout): P(0 | 0000) 0.976, 0.954, 0.997, 0.994 and P(1 | 1111) 0.936, 0.861, 0.985, 0.991 for 101, 102,
  103, 104.
- The last check of the declaration (A's and B's slopes and C applied to the mirror's own waits and CZ counts) is not
  done yet.

One night, one device, four qubits.

## Second hand (home VS, 2026-12-04)

In `second_hand/` (report in Japanese `report_ja.md`, script `split_second_hand.py`, numbers `split2.json`, the tool's
rerun `split_rescore_tool_output.txt`), on Python 3.12.13, qiskit 2.5.2, numpy 2.5.5, psf-os 0.3.3:
1. By hand from `split/job/raw_counts.json`, the manifest and each run's `measured` only: 35 circuits of 4 000 shots;
   SQ-A, SQ-B and SQ-A' values and words, and the beside values, all as recorded.
2. `split1014.py score` on a copy without `score.json` and `score.txt`: both byte for byte the same.
3. The sent circuits' CZ counted without the tool's check: the 15 B circuits as their k, the 6 B' circuits 16, the
   other 14 none.
Beside, from the second hand: 102's |0> change +0.019 is just inside its 2 SE (0.0193); the word is the same, with
little room.

## The last check (beside, never a word; home, 2026-12-04)

`notes/split_2026-12-04/last_check.py` → `last_check.txt`, `last_check.json`. A local model (guess, not measured, that
it fits): for each qubit, the night's own CZ curve on each of its mirror edges raised to the mirror's CZ count on that
edge (102-103 read off its curve), times exp(-idle / T1) with T1 from A (101: 122 µs, 102: 114 µs, 103: 51 µs,
104: 102 µs), with C's readout applied. Compared with the DD night's no-DD mirror values:

| qubit | the wait part | the CZ part (A1/A2) | model (A1/A2) | observed (A1, A2) |
|---|---|---|---|---|
| 101 | 0.968 | +0.833 | +0.775 | +0.206, +0.290 |
| 102 | 0.974 | -0.255 | -0.109 | +0.124, +0.030 |
| 103 | 0.953 | -0.033 | -0.018 | +0.146, +0.212 |
| 104 | 0.981 | +0.978 | +0.947 | -0.092, -0.144 |

- **The waits are small:** 2 to 5 % of the signal at the mirror's own idle lengths (A0 1 to 2 %).
- **On 102 and 103, the 102-103 CZ alone takes the model to about 0**, the same low order as observed (observed a
  little higher: on a mirror, part of an error that repeats in one direction can undo itself in U-dagger; guess).
- **On 101 and 104 the local model does not give the low values** (0.78 and 0.95 against 0.0 to 0.3). Their own
  edges are good on this night. A reading that would fit (guess, not measured): the error made on 102-103 spreads
  through the mirror's later CZ on 101-102 and 103-104 to their ends; a local, per-edge model cannot carry that.
- So the declared "both" is, by share, mostly the 102-103 CZ, with the waits a small part. One night, four qubits;
  the spreading is not shown by this job.

## Reproduce

Added 2026-12-07 (home's instruction f); nothing above is changed.

- **Re-score from the raw counts.** From the notebook's root, with psf-os 0.3.3 on the path:
  `python reproduce.py split-2026-12-04`. It copies `split/` to a temporary folder, runs the declared
  `gpu/split1014.py score` on the copy (the run script's line) and compares the new `split/score.json` with this one.
  By hand: copy `split/`, delete the copy's `score.json` and `score.txt`, run `python gpu/split1014.py score COPY/split`,
  compare.
- **Versions.** The night: `versions.txt` (Python 3.12.13, qiskit 2.5.2, qiskit-aer 0.17.2, numpy 2.5.3) and psf-os
  0.3.3. The re-score of 2026-12-07 (workplace cloud workspace: Python 3.13.18, qiskit 2.6.2, qiskit-aer 0.18.4, numpy
  2.5.3, psf-os 0.3.3): `reproduce.py` SAME; by hand, `score.json` with no number different and `score.txt` byte for
  byte the same. With 200 shots moved between two keys in every row of a copy's raw counts, the re-score differs (first
  at `SQ_A/102/d1`), so the comparison does read the counts.
- **Second hand without the tool.** `second_hand/split_second_hand.py NIGHT_DIR OUT.json` (home VS, 2026-12-04) reads
  only `split/job/raw_counts.json`, `split/job/manifest.json` and the `measured` lists of `split/runs/`; its numbers
  are `second_hand/split2.json` and its report `second_hand/report_ja.md`.

## Still to do

- Whether 102-103 stays like this on another night (one more small job, or the next nights' B-type check).
