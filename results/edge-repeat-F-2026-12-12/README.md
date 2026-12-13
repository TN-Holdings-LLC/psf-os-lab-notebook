# The health check of every coupler of ibm_fez again, 2026-12-12: 15 circuits in one job (part F)

Declaration: `prereg/edge_scan_repeat_2026-12-09.md` (declared in 047d9055), part F: ibm_fez on the first open night
after the three questions (arrow 2026-12-09, return 2026-12-10, size 2026-12-11) and the arrow-phase test
(2026-12-11), before "does avoiding pay". Run script: home's `run_repeat_part.sh F` (the declaration's device procedure
for part F); log: `run_log.txt`; words: `score.txt` and `edges/score.txt`, `edges/score.json`; ER-1 and ER-2:
`repeat.txt`, `edges/repeat.json`; the list of edges to avoid: `edges/avoid_edges.json`, `avoid.txt`.

- A first try at about 12:31 CET stopped before the fetch and left an empty folder (`fetch1_empty/`; nothing fetched,
  built or sent; renamed on the PC so the script could run again).
- Fetch 12:33:17 CET: pending ibm_marrakesh 0, **ibm_fez 0**, ibm_kingston 1 (`queue.txt`; at most 3: run).
- Build: 173 edges in 5 groups (spacing 1), k = 0, 4, 16; check 15 of 15 PASS, every working edge once per k.
- Job dcej26gm0k8s738mlm9g on ibm_fez, created 12:33:46 CET, finished 12:34:09 CET; 15 circuits x 4 000 shots.
  **Charged 18 s** (`edges/job/raw_counts.json`, metrics; formula 18.7 s, with the delays' term 18.8 s; psf-os model
  19.8 s).
- psf-os 0.3.3 (e652257), qiskit 2.5.2, qiskit-ibm-runtime 0.49.0 (`versions.txt`). Home reran the three declared lines
  (`edge_scan.py score`, `edge_repeat.py score` against `results/edge-scan-2026-12-07/edges`, `avoid_edges.py score`)
  on a copy of `edges/`: the same `score.json`, `score.txt` and `repeat.json` byte for byte, and the same
  `avoid_edges.json` but for its `source` path. The `.qpy` files under `edges/runs/` are stored gzipped (`gzip -n`).

## The words

- The scan (as the edge scan's declaration, 4d660f04): FALLS WITH CZ on 146 of 173; beside, NEGATIVE AT K on 3:
  63-64 (d +1.177, mean at k = 16 -0.264), 102-103 (+1.105, -0.196), 0-1 (+1.071, -0.287).
- **ER-1 (27-28, 63-64 and 102-103 all in the new top quarter by d): holds.** 63-64 d +1.177, 102-103 +1.105, 27-28
  +0.775, all FALLS WITH CZ and in the top quarter. 102-103 has d above 1.1 on three nights (+1.163 on 2026-12-04, +1.112 on 2026-12-07, +1.105 now).
- **ER-2 (p >= 0.5): holds.** 37 of the 43 edges of the 2026-12-07 top quarter are in the new top quarter: p = 0.860
  (SE 0.053). Beside, as declared: with 2 SE (p - 2 SE >= 0.5) holds; STAYS at the thresholds 0.4 and 0.6 and against
  chance 0.25.
- Beside, as declared: qubits below 0.5 at k = 0: 2026-12-07 20, 49, 57, 82, 149; 2026-12-12 41, 49, 82, 96, 148, 149,
  154; on both 49, 82, 149.
- The list of edges to avoid (`tools/avoid_edges.py`, unchanged): 51 of 173; (a) NEGATIVE AT K 3, (b) the top quarter
  by d 43, (c) touching a qubit below 0.5 at k = 0 15. "Does avoiding pay" is placed from this list (declaration,
  part F).

## Beside, not declared (read after the data)

- 27-28 is no longer NEGATIVE AT K (mean at k = 16 -0.121 on 2026-12-07, +0.153 now) but still in the top quarter; 0-1
  became NEGATIVE AT K (d +0.753 then, +1.071 now).
- 81-82, the edge whose d was -0.491 on 2026-12-07, is at -0.167. d over all edges: quarter, median, three quarters
  0.017, 0.035, 0.115 then; 0.020, 0.036, 0.151 now. Rank correlation of d between the two nights over the 173 edges:
  0.73 (Spearman).
- The two avoid lists share 44 edges. Only on 2026-12-07: 103-104, 131-132, 20-21, 47-57, 57-67. Only now: 1-2,
  136-143, 145-146, 36-41, 5-6, 83-96, 96-103. Most of the change comes through rule (c), whose low qubits moved
  (20 and 57 out; 41, 96, 148, 154 in).

## Second hand

Home's VS, 2026-12-12, with its own code (`second_hand/repeat_second_hand.py`; no tool of this notebook): all 173 edges
agree with `edges/score.json` (d, SE, word, NEGATIVE AT K); ER-1 and ER-2 agree with `edges/repeat.json` (37 of 43,
p 0.86); the avoid list is the same 51 edges with the same reasons and the same low qubits. It checked that the PC
folder it read is byte for byte this record. Its beside notes (no word): 102-103 and 63-64 read nearly the same on both
nights; the qubits low at k = 0 change from night to night (57 no longer low; 82 from -0.41 to 0.46), which would
favour making the avoid list on the night itself (guess, not measured). `second_hand/report_ja.md`, `SHA256SUMS`.

## Reproduce

Added 2026-12-14 at the workplace (home's instruction of 2026-12-14, item 2); nothing above is changed.

- **Re-score from the raw counts.** From the notebook's root, with psf-os 0.3.3 on the path:
  `python reproduce.py edge-repeat-F-2026-12-12 edge-repeat-F-2026-12-12-avoid`. The first copies `edges/` to a
  temporary folder, runs the declared `gpu/edge_scan.py score` on the copy and compares the new `edges/score.json`
  with this one. The second runs `tools/rescore_avoid_edges.py` on a copy: it runs the declared `tools/avoid_edges.py`
  unchanged and puts back the record's `source` field (the folder the list was made from on the night, which a copy
  cannot give), and `reproduce.py` compares every field of `edges/avoid_edges.json`. By hand: copy `edges/`, delete
  the copy's `score.json`, `score.txt` and `avoid_edges.json`, run `python gpu/edge_scan.py score COPY/edges` and
  `python tools/avoid_edges.py COPY/edges COPY/edges/avoid_edges.json`, compare (`source` aside).
- **Versions.** The night: `versions.txt` and psf-os 0.3.3 (e652257). The re-score of 2026-12-14 (workplace cloud workspace: Python 3.13.18, qiskit 2.6.2, numpy 2.5.3, psf-os 0.3.3):
  both SAME; by hand, `edges/score.json` and `edges/score.txt` byte for byte the same, and `edges/avoid_edges.json`
  the same in every field but `source`. `edges/repeat.json` is not in `reproduce.py` (it reads a second night's
  record); the night's own check above re-made it.
- **Second hand without the tool.** `second_hand/` (above).
- **Run it again on a device.** `docs/REPRODUCE.md`, "Run a declared night again on a device".
