# The fez night of the readout job and the verdict batch, on ibm_fez, 2026-12-31

Declarations: `prereg/verdict_accuracy_2026-12-24.md` with `prereg/verdict_accuracy_addendum_2026-12-25.md` (commit
**f5bd0062**). Form B. Run script: home's `run_vt_fez.sh` (`notes/drafts_2026-12-25b/run_vt_fez.sh` unchanged),
NIGHT_MACHINE=home, OpenBLAS kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`.

**Before the run:** the script was first started from another Python environment and stopped at its own version check
("qiskit is 2.5.2; the declaration says 2.6.x"), before any fetch and before any job. The same log file name was then
written over by the run below, so that stop is kept only in this line. Nothing was sent to IBM by it.

**The run** (no stop at the queue):
- Fetch 03:11 CET: pending **ibm_fez 0**, ibm_kingston 0 (`queue_pre.txt`; run).
- **Small readout job** dcqrjl8q40ec73func1g, submitted 03:11:32 CET; 154 working qubits (72 and 149 failed); formula
  4.8 s; check ALL PASS.
- Second fetch 03:12 CET: ibm_fez 0 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 4, 0); twin check and
  hub check ALL PASS; answers and twin answers the same bytes as the earlier batches'.
- **Batch job** dcqrkdvqvvas73aqh0j0, submitted 03:13:09 CET; formula 19.8 s, psf-os model 20.9 s.
- Calibration at submit (time only): 2026-12-31 02:56:49 CET, the same for both jobs. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-fez-night-2026-12-31-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch, batch 8 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.714, READS | 0.602, READS | True |
| N33_th0785_s08 | READS | 0.519, READS | 0.381, READS | False |
| N33_th0785_s12 | READS | 0.358, READS | 0.246, DOES NOT READ | False |

At 12 steps: A's MSE 0.09488 against its line 0.11182 (half the mean square 0.22363); the mirror's s 0.246 against the
line 0.29289.

This batch: twin 3 hits; mirror 2 hits and 1 thrown away wrongly (s12).

Counted so far on fez, 24 of 30: twin 22 hits and 2 trusted wrongly (2026-12-24 and 2026-12-30, both at 12 steps);
mirror 19 hits and 5 thrown away wrongly; the doing-nothing reference 22 of 24 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 154 qubits; the smaller share per qubit: lowest 0.538, median 0.986, highest
  0.996; below 0.90: 55, 65, 83, 90, 102, 113, 148. Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2026-12-31, both nights of the evening)

`second_hand/` holds the second hand of both nights: `vt_fez/` for this night and `vt_kingston/` for
`results/vt-kingston-night-2026-12-31/`; `step0.json`, `report_ja.md`, `SHA256SUMS` once for the two (18 files; the
sums check). Computed with its own code, without the notebook's tools; the records' scores opened only after. **The
verdicts agree on both nights** (A, twin and mirror on all six circuits; the largest difference in an unrounded number
1.1e-16): step0 78 of 78 files the same as the PC folder on each night; `run_log.txt` the same bytes as the PC log; the
answers the same bytes as on 2026-12-24 and 2026-12-30; f5bd0062 an ancestor with `prereg/` unchanged; copy offset
(4, 0) here and (0, 0) on kingston; the twin answers recomputed with difference 0. At 12 steps the mirror's s
0.24593767749267945 against the line 0.2928932188134524, the record's value with difference 0. The four cells over 24
circuits on fez and 21 on kingston the same as in the two READMEs.

20 of 21 items the same on each night; the one item that differs on each is not a verdict:
- Here, the small readout job's median of the smaller share: the second hand 0.985, the record 0.986. All 154 values
  agree; with an even count the second hand took the mean of the two middle values (0.98525), the record takes the
  upper one (`mins[len(mins) // 2]` in `gpu/readout_pre.py`, read by the second hand after its own numbers were placed,
  not run). A difference in how the median is taken, not in a number; it can recur on nights with an even count.
- On kingston, the second hand's extra B under an SE per shot at 4 steps (the kind seen since 2026-12-26); the record's
  B agrees with the independent-qubit reading on all 45 circuits so far.

Its notes: the median rule for an even count could be written into a declaration or the record; the declaration's
first line still reads as committed; the run's own files keep the local paths, as decided; this evening's instruction
said nothing of results in advance.
