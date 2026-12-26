# The fez night of the readout job and the verdict batch, on ibm_fez, 2026-12-26

Declarations: `prereg/verdict_accuracy_2026-12-24.md` with `prereg/verdict_accuracy_addendum_2026-12-25.md` (commit
**f5bd0062**). Form B. Run script: home's `run_vt_fez.sh` (`notes/drafts_2026-12-25b/run_vt_fez.sh` unchanged),
NIGHT_MACHINE=home, OpenBLAS kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`. Scores:
`score_pre.txt` and `pre/`, `score_vt.txt` and `vt/`. Run the same evening, after `results/detect-night2-2026-12-26/`.

**The run** (the first try; no stop):
- Fetch 11:33 CET: pending **ibm_fez 0**, ibm_kingston 0 (`queue_pre.txt`; run).
- **Small readout job** dcnpg5kf4m3s73cl0arg, submitted 11:33:58 CET; 154 working qubits (72 and 149 failed); formula
  4.8 s; check ALL PASS.
- Second fetch 11:34 CET: ibm_fez 0 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 4, 0); twin check and
  hub check ALL PASS; answers and twin answers the same bytes as the earlier batches' (`vt_answers.sha256`).
- **Batch job** dcnpgue3bgfs73dv759g, submitted 11:35:37 CET; formula 19.8 s, psf-os model 20.9 s.
- Calibration at submit (time only): 2026-12-26 10:14:36 CET. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-fez-night-2026-12-26-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch, batch 3 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.707, READS | 0.643, READS | True |
| N33_th0785_s08 | READS | 0.513, READS | 0.397, READS | False |
| N33_th0785_s12 | READS | 0.357, READS | 0.264, DOES NOT READ | False |

This batch: twin 3 hits; mirror 2 hits and 1 thrown away wrongly (s12).

Counted so far on fez, 9 of 30: twin 8 hits and 1 trusted wrongly; mirror 7 hits and 2 thrown away wrongly; the
doing-nothing reference 8 of 9 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 154 qubits; the smaller share per qubit: lowest 0.624, median 0.986, highest
  0.995; below 0.90: 53, 83, 90, 102, 113, 148. Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2026-12-26)

In `results/detect-night2-2026-12-26/second_hand/vt_fez/` (the evening's three nights checked together; `step0.json`,
`report_ja.md` and `SHA256SUMS` there). Computed with its own code, without the notebook's tools; the record's scores
opened only after. The 78 files of this record the same as the PC folder; the answers the same bytes as 2026-12-24's.
**All agree** (21 of 21 verdicts and lists): copy offset (4, 0); the four cells over the 9 circuits the same as above
(the three misses all at 12 steps).
