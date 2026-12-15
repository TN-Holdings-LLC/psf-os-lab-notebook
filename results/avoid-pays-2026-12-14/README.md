# Does avoiding the listed edges pay? G and W chains on ibm_fez, 2026-12-14

Declaration: `prereg/avoid_pays_2026-12-14.md` (declared in 12c7e902), run the same night. Run script: home's
`run_avoid_pays.sh` (the declaration's device procedure, with a queue check before each job and a stop before the main
job is sent); log: `run_log.txt`. Words: `pays/score.txt`, `pays/score.json` (also `score.txt`). The list the main job
was placed from: `avoid_edges_e.json`, `list_e.txt`; the small readout job: `pre/readout.json`, `score_pre.txt`.

- First fetch 12:28 CET: pending ibm_marrakesh 2, **ibm_fez 1**, ibm_kingston 1 (`queue_pre.txt`; at most 3: run).
  Calibration at submit 2026-12-14 11:21:34 CET.
- **Small readout job** dcft5qdorb1c738vp9t0 on ibm_fez, created 12:28:42 CET, finished 12:28:49 CET; 2 circuits x
  4 000 shots, 155 working qubits (72 failed); check 2 of 2 PASS. **Charged 4 s** (formula 4.8 s, psf-os model 5.2 s).
- Rule (e) at 0.90: low qubits **25, 81, 83, 102, 113, 148** (smaller share 0.508, 0.622, 0.868, 0.847, 0.874, 0.600).
  The list: 61 edges ((a) 3, (b) 43, (c) 15, (e) 16, of them 10 by (e) alone).
- Second fetch 12:29 CET: **ibm_fez 1** pending (`queue_main.txt`; at most 3: run). The main job was built on the first
  fetch's record, as declared.
- **Main job** dcft6d8m0k8s738obdk0 on ibm_fez, created 12:29:57 CET, finished 12:30:23 CET; 18 circuits x 4 000
  shots; check 18 of 18 PASS. **Charged 21 s** (formula 22.0 s, psf-os model 23.1 s).
- psf-os 0.3.3 (e652257), qiskit 2.5.2, qiskit-ibm-runtime 0.49.0 (`versions.txt`). Home reran the three score lines
  (`readout_pre.py score`, `avoid_edges_e.py score`, `avoid_pays.py score`) on a copy: the same `readout.json`,
  `score.txt`, `score.json` byte for byte, and the same `avoid_edges_e.json` but for its `source` path. The `.qpy`
  files under `pre/runs/` and `pays/runs/` are stored gzipped (`gzip -n`).

## The chains (by the declared rules from the list and the first fetch's record)

| chain | qubits | listed bonds (a, b, c) | low (c) | low (e) |
|---|---|---|---|---|
| G0 | 50-51-52-53-54-55-59-75-74-73-79-93 | 0 | none | none |
| G1 | 64-65-77-85-86-87-88-89-90-91-98-111 | 0 | none | none |
| G2 | 97-107-108-109-118-129-130-131-132-133-134-135 | 0 | none | none |
| W0 | 40..51 | 6 | 41, 49 | none |
| W1 | 144..155 | 6 | 148, 149, 154 | 148 |
| W2 | 3..14 | 5 | none | none |

Model D at build +0.081 (recorded in `build.txt` before the job was sent).

## The words

| chain | m (SE) | P(all 0) |
|---|---|---|
| G0 | 0.9068 (0.0014) | 0.369 |
| G1 | 0.9192 (0.0013) | 0.419 |
| G2 | 0.9170 (0.0014) | 0.402 |
| W0 | 0.8789 (0.0016) | 0.269 |
| W1 | 0.8356 (0.0017) | 0.102 |
| W2 | 0.9051 (0.0015) | 0.342 |

- m(G) 0.9143, m(W) 0.8732, **D = +0.0411 (SE 0.0012): G KEEPS MORE.**
- **AV-1 (G KEEPS MORE): holds.**
- Beside, as declared: the model's D +0.081; the measured D is about half of it.

## Beside, not declared (read after the data)

- Readout does not carry the difference: the interior P(reads 0) on each chain's |0...0> readout is G 0.980, W 0.988
  (W slightly higher). Readout0 minus the mirror's m: G 0.067, 0.064, 0.066; W 0.103, 0.156, 0.084.
- Most of W's loss sits on a few qubits (`beside/per_qubit.txt`, mirror / readout0): 149 0.411 / 0.979 and 150
  0.724 / 1.000 in W1; 49 0.664 / 0.990 in W0. 49 and 149 were below 0.5 at k = 0 on both 2026-12-07 and 2026-12-12
  (reason (c)). W2, which has no low qubit (its 5 listed bonds are by (b)), reads 0.905, near G0's 0.907.
- Qubit 90 read half 0 on 2026-12-11 (0.529); tonight its shares were 0.996 / 0.978, so rule (e) did not mark it and G1
  ran through it (mirror 0.952). The qubits rule (e) marked tonight (25, 81, 83, 102, 113, 148) are not the 2026-12-11
  one: readout lows move from night to night here, as the (c) lows did between 2026-12-07 and 2026-12-12, while 49 and
  149 stayed low.
- With rule (e) the G chains changed from the try-build on the 2026-12-12 record (G1 there 91-98-..., G2 94-95-...):
  the night's readout job decides placement, as declared.

## Second hand

Home's VS, 2026-12-14, with its own code (`second_hand/avoid_pays_second_hand.py`; no tool of this notebook): rule (e)'s
low qubits (25, 81, 83, 102, 113, 148) and the 61-edge list with its reasons agree with `pre/readout.json` and
`avoid_edges_e.json`; the six chains' m, SE and P(all 0), D, SE, the word and AV-1 agree with `pays/score.json` (no
difference); "interior" is the 10 qubits between the chain's ends; no G chain uses an edge listed by a, b, c or e; W's
listed bonds by a, b, c are 6, 6, 5. It checked that the PC folder is this record (the 20 `.qpy.gz` here unzip to the
PC's files). Its note on the SE: the declaration's "the chains' SEs in quadrature" taken literally (the six SEs without
the thirds of the arm means) gives 0.0036; the 0.0012 recorded is the SE of the difference of the two arm means. D is
above 2 SE either way, so the word is the same. Beside (no word): the loss in W sits mostly on 149, 49 and 150, whose
readout0 is 0.96 to 1.00; their drops add to about 0.031 on W's mean, about three quarters of D. `second_hand/report_ja.md`,
`SHA256SUMS`.

## Reproduce

Added 2026-12-15 at the workplace (home's instruction of 2026-12-15, item 1); nothing above is changed.

- **Re-score from the raw counts.** From the notebook's root: `python reproduce.py avoid-pays-2026-12-14-pre
  avoid-pays-2026-12-14-list avoid-pays-2026-12-14`. Each copies the record's `pre/` or `pays/` to a temporary folder
  and runs `tools/rescore_avoid_pays.py`, which deletes the copy's outputs and runs the declaration's score line
  unchanged: `gpu/readout_pre.py score`, `tools/avoid_edges_e.py score` (on the 2026-12-12 list and scan, with the
  copy's `pre/`), `gpu/avoid_pays.py score`. For the list, the record's `source` field (a folder path carried over
  from the 2026-12-12 list) is put back, so the comparison leaves that one field out.
- **Versions.** The night: `versions.txt` and psf-os 0.3.3 (e652257). The re-score of 2026-12-15 (workplace cloud
  workspace: Python 3.13.18, qiskit 2.6.2): all three SAME with psf-os 0.3.3 and with psf-os 0.4.1
  (`notes/reproduce_0.4.1_2026-12-15/`).
- **Second hand without the tool.** `second_hand/` (above).
- **Run it again on a device.** `docs/REPRODUCE.md`, "Run a declared night again on a device".
