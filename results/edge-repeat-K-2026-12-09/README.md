# A first health check of every coupler of ibm_kingston, 2026-12-09: 15 circuits in one job (part K)

Declaration: `prereg/edge_scan_repeat_2026-12-09.md` (declared in 047d9055), part K: ibm_kingston's first scan, no
prediction; its place is free of the order of nights (owner, 2026-12-09 01:21 CET). Run script: home's
`run_repeat_part.sh K` (the declaration's device procedure for part K); log: `run_log.txt`; words: `score.txt`
(printed), `edges_kingston/score.txt` (all edges), `edges_kingston/score.json`; the list of edges to avoid:
`edges_kingston/avoid_edges.json` and `avoid.txt`.

- A first try at 11:40 CET was stopped by the owner with Ctrl-C during the fetch (it looked stuck); nothing was built
  or sent (`fetch1_ctrlc/`, empty).
- Fetch 11:41 CET: pending ibm_marrakesh 1, ibm_fez 1, **ibm_kingston 1** (`queue.txt`; at most 3: run). The same
  night ran question 3 on ibm_fez (`results/arrow-night-2026-12-09`) in its own job before this one.
- Build: 167 working edges in 5 groups (spacing 1), k = 0, 4, 16; check 15 of 15 PASS, every working edge once per k.
- Job dccj134o4aoc73fg53eg on ibm_kingston, created 11:42:20 CET, finished 11:43:36 CET; 15 circuits x 4 000 shots.
  **Charged 18 s** (`edges_kingston/job/raw_counts.json`, metrics; formula 18.7 s, with the delays' term 18.8 s;
  psf-os model 19.8 s).
- psf-os 0.3.3 (e652257), qiskit 2.5.2, qiskit-ibm-runtime 0.49.0 (`versions.txt`). Home reran `edge_scan.py score` on
  this folder: the same `score.json` and `score.txt`, byte for byte.

## The words (as the edge scan's declaration, 4d660f04; no prediction for this part)

- FALLS WITH CZ on 148 of 167; NO FALL SEEN on 19.
- Beside, NEGATIVE AT K on 1: 37-45 (d +1.236, SE 0.010; mean at k = 16 -0.2835). The next by d: 9-10 (+0.913), 59-75
  (+0.911), 5-6 (+0.855), 84-85 (+0.847).
- d over the 167 edges: lowest -0.027, quarter 0.020, median 0.044, three quarters 0.181, highest 1.236.
- The list of edges to avoid (`tools/avoid_edges.py`, the rule of 2026-12-07 12:54 CET; ties by the edge's qubit
  numbers): 44 of 167 edges; (a) NEGATIVE AT K 1, (b) the top quarter by d 42, (c) touching a qubit below 0.5 at k = 0
  2 (qubit 79: <Z> 0.29 and 0.23 at k = 0). (c) is a rule added after data were seen on 2026-12-07: for placing
  circuits only, never a word.

## Beside, not declared

- Three edges have d below 0 by more than 2 SE, all small: 24-25 (-0.017), 25-26 (-0.024), 148-149 (-0.027). Nothing
  like ibm_fez's 81-82 (-0.491) on 2026-12-07.
- Kingston's quarter-to-three-quarters spread of d (0.020 to 0.181) is wider than fez's on 2026-12-07 (0.017 to 0.109):
  more edges sit well above the median. Two devices, two nights; no reading.

## Second hand

Home's VS, 2026-12-09, with its own code (`second_hand/edge_second_hand.py`, `avoid_second_hand.py`): all 167 edges
agree with `edges_kingston/score.json` (d, SE, word, NEGATIVE AT K); the avoid list is the same 44 edges with the same
reasons (no tie at the top-quarter cut). Beside: on 47-57 one end falls to -0.28 at k = 16 while the mean of the two
ends stays above 0, so it is not NEGATIVE AT K, the same shape as fez's 82-83 on 2026-12-07.
`second_hand/report_ja.md`, `SHA256SUMS`.

## Reproduce

Added 2026-12-10 at the workplace (home's instruction of 2026-12-10); nothing above is changed.

- **Re-score from the raw counts.** From the notebook's root, with psf-os 0.3.3 on the path:
  `python reproduce.py edge-repeat-K-2026-12-09 edge-repeat-K-2026-12-09-avoid`. The first copies `edges_kingston/` to a
  temporary folder, runs the declared `gpu/edge_scan.py score` on the copy and compares the new
  `edges_kingston/score.json` with this one. The second runs `tools/avoid_edges.py` unchanged on a copy (through
  `tools/rescore_avoid_edges.py`) and compares the new `edges_kingston/avoid_edges.json` with this one; the wrapper puts
  back the record's `source` field, which holds the path of the folder the list was made from (on the night, the night
  machine's folder; in a copy, a temporary folder). By hand: copy `edges_kingston/`, delete the copy's `score.json` and
  `score.txt`, run `python gpu/edge_scan.py score COPY/edges_kingston`, then
  `python tools/avoid_edges.py COPY/edges_kingston COPY/edges_kingston/avoid_edges.json`, compare (all but `source`).
- **Versions.** The night: `versions.txt` and psf-os 0.3.3 (e652257). The re-score of 2026-12-10 (workplace cloud
  workspace: Python 3.13.18, qiskit 2.6.2, numpy 2.5.3, psf-os 0.3.3): `reproduce.py` SAME for both; by hand,
  `edges_kingston/score.json` and `score.txt` byte for byte the same, and `avoid_edges.json` byte for byte the same
  once `source` is put back (44 edges; (a) 1, (b) 42, (c) 2; low qubit 79).
- **Second hand without the tool.** `second_hand/` (home VS, above).
- **Run it again on a device.** `docs/REPRODUCE.md`, "Run a declared night again on a device".
