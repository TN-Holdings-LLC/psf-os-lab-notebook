# The kingston night of the readout job and the verdict batch, on ibm_kingston, 2026-12-31

Declaration: `prereg/verdict_accuracy_kingston_2026-12-25.md` (commit **f5bd0062**): kingston-only nights, N = 30,
never pooled with fez. Form B. Run script: home's `run_vt_kingston.sh` (unchanged), NIGHT_MACHINE=home, OpenBLAS
kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`.

**The run** (the first try; no stop):
- Fetch 03:15 CET: pending **ibm_kingston 0**, ibm_fez 0 (`queue_pre.txt`; run).
- **Small readout job** dcqrlq7qvvas73aqh2og, submitted 03:16:07 CET; 153 working qubits (113, 121 and 146 failed);
  formula 4.8 s; check ALL PASS.
- Second fetch 03:16 CET: ibm_kingston 0 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 0, 0); twin check
  and hub check ALL PASS; answers the same bytes as the earlier batches'.
- **Batch job** dcqrmgu0csbc73fiprl0, submitted 03:17:38 CET; formula 19.8 s, psf-os model 20.9 s.
- Calibration at submit (time only): 2026-12-31 03:10:37 CET, the same for both jobs. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-kingston-night-2026-12-31-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch on kingston, batch 7 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.858, READS | 0.787, READS | True |
| N33_th0785_s08 | READS | 0.756, READS | 0.562, READS | True |
| N33_th0785_s12 | READS | 0.649, READS | 0.438, READS | True |

This batch: twin 3 hits; mirror 3 hits. Counted so far on kingston, 21 of 30: twin 21 hits; mirror 21 hits; the
doing-nothing reference 21 of 21 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 153 qubits; the smaller share per qubit: lowest 0.914, median 0.987,
  highest 0.998; below 0.90: none. Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2026-12-31)

In `results/vt-fez-night-2026-12-31/second_hand/vt_kingston/` (both nights of the evening checked together). **The
verdicts agree:** the 78 files of this record the same as the PC folder; copy offset (0, 0); 20 of 21 items the same,
the one other being the second hand's extra B under an SE per shot at 4 steps (not a verdict); the four cells over 21
circuits the same as above.
