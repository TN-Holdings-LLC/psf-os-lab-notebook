# A health check of every coupler of ibm_fez, 2026-12-07: 15 circuits in one job

Declaration: `prereg/edge_scan_2026-12-07.md` (declared in 4d660f04). Run script: `run_edge_scan_2026-12-07.sh`;
log: `run_log.txt`; words: `score.txt` (the first 12 lines, as printed), `edges/score.txt` (all 173 edges) and
`edges/score.json`. Home reran `edge_scan.py score` on this folder: the same files, byte for byte. This page gathers them.

- First fetch 2026-12-07 11:17 CET: pending ibm_marrakesh 0, **ibm_fez 5**, ibm_kingston 18 (`fetch1_stop/queue.txt`;
  4 or more: no run, as declared). Nothing was built or sent; the folder and its log are kept in `fetch1_stop/`.
- Second fetch 12:34 CET (the owner's decision at 12:33 CET: one more try the same day, CET): pending
  ibm_marrakesh 0, **ibm_fez 1**, ibm_kingston 0 (`queue.txt`; at most 3: run). The declaration's rule is read at the
  fetch; it does not limit the number of fetches. The run script's stop message ("no run tonight") was home's wording,
  not the declaration's; the second fetch does not follow that message.
- Build: 173 working edges in 5 groups (spacing 1), k = 0, 4, 16; check 15 of 15 PASS, every working edge once per k.
- Job dcb9jsko36ts73d5cgg0 on ibm_fez, submitted 12:35:15 CET, finished 12:35:49 CET; 15 circuits x 4 000 shots;
  SamplerV2's DD and twirling off (`edges/job/submission.json`). **Charged 18 s** (`edges/job/raw_counts.json`,
  metrics; formula 18.7 s, with the delays' term 18.8 s; psf-os model 19.8 s).
- psf-os 0.3.3 (e652257), qiskit 2.5.2, qiskit-ibm-runtime 0.49.0 (`versions.txt`).

## ES-1 (declared): 102-103 FALLS WITH CZ, and is NEGATIVE AT K at k = 16

102-103 is a working coupler on the night's record, so ES-1 is read.

| edge | ends' <Z> at k = 0, 4, 16 | d (SE) | word | ends' mean at k = 16 | beside |
|---|---|---|---|---|---|
| 102-103 | (0.869, 0.953), (0.196, 0.489), (-0.361, -0.042) | +1.112 (0.012) | FALLS WITH CZ | -0.2015 | NEGATIVE AT K |

**ES-1 holds** (both words). On the split night (2026-12-04) the same edge gave d +1.163 (SE 0.012) and ends of -0.40
and -0.13 at k = 16.

## All edges (the declared words; no prediction on the other edges)

- FALLS WITH CZ on 134 of 173; NO FALL SEEN on 39.
- Beside, NEGATIVE AT K on 3: 63-64 (d +1.218, SE 0.011, mean -0.3045), 102-103, 27-28 (d +1.067, SE 0.012,
  mean -0.1205). The fourth by d is 26-27 (+0.902, mean +0.045).
- d over the 173 edges: lowest -0.491, quarter 0.017, median 0.035, three quarters 0.109, highest 1.218.
- The full table: `edges/score.txt`.

## Beside, not declared (seen in the table, read after the data)

- Six edges have d below 0 by more than 2 SE. Two are small: 96-103 (-0.037, SE 0.009) and 98-111 (-0.022, SE 0.008).
  Four are large: 81-82 (-0.491), 57-67 (-0.217), 47-57 (-0.177), 82-83 (-0.090); they share two qubits, 82 and 57.
  Their own <Z> at k = 0, 4, 16 was -0.40, 0.23, 0.62 (82 in 81-82), -0.41, 0.15, 0.79 (82 in 82-83), 0.00, 0.15,
  0.48 (57 in 57-67), 0.05, 0.13, 0.50 (57 in 47-57): far from +1 at k = 0, and rising
  as k grows. The other ends stayed near 0.8 to 0.9 at k = 0. Every circuit has the same length: at k = 0 both ends
  wait in superposition (after sx) through a delay of 16 CZ lengths, and each CZ replaces a part of that delay. So
  for 57 and 82 the wait in superposition loses <Z> and the same time filled with CZ loses less. A phase that turns
  during the wait (a frequency offset, or a constant ZZ with a neighbour) would give this shape (the second hand's
  reading; guess, not measured). Home first wrote "a start not in |0> or a readout fault" here before the data was
  read against the circuit; the circuit's shape fits the second hand's reading better.
- d, as declared, mixes the two ends: on 82-83 the end 83 went from 0.71 to -0.32, but 82 rising kept the edge at NO
  FALL SEEN. 83's own fall is a value beside the reading, not a word.
- Other qubits below 0.5 at k = 0 (the second hand): 20 (0.24), 49 (-0.15, -0.16, -0.16 in its three edges' circuits)
  and 149 (0.16, 0.18). These fall further with CZ, the other way from 57 and 82.
- 27-28 is not monotonic: 27 went 0.94, -0.30, -0.16 at k = 0, 4, 16 (a turning error passing through, guess).
- The split night's 101-102 and 103-104 gave d +0.080 (SE 0.010) and +0.188 (SE 0.008) here (from the ends: 101-102
  (0.764, 0.866) to (0.659, 0.812); 103-104 (0.956, 0.954) to (0.643, 0.890)), against the split night's +0.090 and
  +0.028. 103-104 is larger, 101-102 about the same. Different nights and different neighbours; no reading.

## What the table is for (as the declaration's plan line)

A nightly record per coupler. The plan's next step (`notes/psfos_0.4_plan/workplace_order_from_2026-12-08.md`,
item 1) turns it into a list of edges to avoid; the qubits 57, 82, 20, 49 and 149 above are a question for that list, not a word.

## Second hand

Home's VS, 2026-12-07, with its own code (`second_hand/edge_second_hand.py`; reads only `edges/runs/*.json`, the
manifest and the raw counts; no `edge_scan.py` or `split1014.py`): all 173 edges agree with `edges/score.json` (d, SE,
word, mean at k = 16, NEGATIVE AT K); FALLS WITH CZ on 134; NEGATIVE AT K on 27-28, 63-64 and 102-103; ES-1 holds.
Report: `second_hand/report_ja.md`; numbers: `second_hand/edge_second_hand.json`; `second_hand/SHA256SUMS`.

## Reproduce

Added 2026-12-09 (home's instruction of 2026-12-09); nothing above is changed.

- **Re-score from the raw counts.** From the notebook's root, with psf-os 0.3.3 on the path:
  `python reproduce.py edge-scan-2026-12-07`. It copies `edges/` to a temporary folder, runs the declared
  `gpu/edge_scan.py score` on the copy (the run script's line) and compares the new `edges/score.json` with this one.
  By hand: copy `edges/`, delete the copy's `score.json` and `score.txt`, run `python gpu/edge_scan.py score COPY/edges`,
  compare.
- **Versions.** The night: `versions.txt` and psf-os 0.3.3 (e652257). The re-score of 2026-12-09 (workplace cloud
  workspace: Python 3.13.18, qiskit 2.6.2, qiskit-aer 0.18.4, numpy 2.5.3, psf-os 0.3.3): `reproduce.py` SAME; by hand,
  `edges/score.json` and `edges/score.txt` byte for byte the same (home found the same on 2026-12-07).
- **Second hand without the tool.** `second_hand/edge_second_hand.py` (home VS, above); the workplace VS rebuilt the
  avoid list from the raw counts with its own code (`notes/workplace_vs_2026-12-08/vs_30/`).
- **Run it again on a device.** `docs/REPRODUCE.md`, "Run a declared night again on a device".
