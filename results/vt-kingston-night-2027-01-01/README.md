# The kingston night of the readout job and the verdict batch, on ibm_kingston, 2027-01-01

Declaration: `prereg/verdict_accuracy_kingston_2026-12-25.md` (commit **f5bd0062**): kingston-only nights, N = 30,
never pooled with fez. Form B. Run script: home's `run_vt_kingston.sh` (unchanged), NIGHT_MACHINE=home, OpenBLAS
kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`.

**The run** (the first try; no stop):
- Fetch 12:13 CET: pending **ibm_kingston 1**, ibm_fez 0 (`queue_pre.txt`; at most 3: run).
- **Small readout job** dcrokqegl3tc73egbif0, submitted 12:13:43 CET; 153 working qubits (113, 121 and 146 failed);
  formula 4.8 s; check ALL PASS.
- Second fetch 12:14 CET: ibm_kingston 0 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 0, 0); twin check
  and hub check ALL PASS; answers the same bytes as the earlier batches'.
- **Batch job** dcrolip17j4s73ddhrhg, submitted 12:15:20 CET; psf-os model 20.9 s.
- Calibration at submit (time only): 2027-01-01 11:54:07 CET, the same for both jobs. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-kingston-night-2027-01-01-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch on kingston, batch 8 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.854, READS | 0.764, READS | True |
| N33_th0785_s08 | READS | 0.753, READS | 0.549, READS | True |
| N33_th0785_s12 | READS | 0.645, READS | 0.430, READS | True |

This batch: twin 3 hits; mirror 3 hits. Counted so far on kingston, 24 of 30: twin 24 hits; mirror 24 hits; the
doing-nothing reference 24 of 24 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 153 qubits; the smaller share per qubit: lowest 0.788, median 0.987,
  highest 0.997; below 0.90: 107, 127, 131. Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2027-01-01)

In `results/vt-fez-night-2027-01-01/second_hand/vt_kingston/` (both nights of the evening checked together). **21 of
21 items the same, the verdicts included:** the 78 files of this record the same as the PC folder; copy offset (0, 0);
the readout median taken the record's way 0.987, the same; the four cells over 24 circuits the same as above.
