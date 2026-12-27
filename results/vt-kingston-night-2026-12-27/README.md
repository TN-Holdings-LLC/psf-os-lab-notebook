# The kingston night of the readout job and the verdict batch, on ibm_kingston, 2026-12-27

Declaration: `prereg/verdict_accuracy_kingston_2026-12-25.md` (commit **f5bd0062**): kingston-only nights, N = 30,
never pooled with fez. Form B. Run script: home's `run_vt_kingston.sh` (unchanged), NIGHT_MACHINE=home, OpenBLAS
kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`.

**The run** (the first try; no stop):
- Fetch 11:42 CET: pending **ibm_kingston 0**, ibm_fez 1 (`queue_pre.txt`; run).
- **Small readout job** dcoengm3bgfs73e01be0, submitted 11:43:14 CET; 153 working qubits (113, 121 and 146 failed);
  formula 4.8 s; check ALL PASS.
- Second fetch 11:43 CET: ibm_kingston 0 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 0, 0); twin check
  and hub check ALL PASS; answers the same bytes as the earlier batches'.
- **Batch job** dcoeo84s3rfc73bhqu30, submitted 11:44:47 CET; formula 19.8 s, psf-os model 20.9 s.
- Calibration at submit (time only): the readout job 2026-12-27 10:58:37 CET, the batch job 11:39:37 CET (the device's
  calibration time moved between the two jobs). The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-kingston-night-2026-12-27-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch on kingston, batch 3 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.841, READS | 0.751, READS | False |
| N33_th0785_s08 | READS | 0.723, READS | 0.518, READS | False |
| N33_th0785_s12 | READS | 0.655, READS | 0.396, READS | True |

This batch: twin 3 hits; mirror 3 hits. Counted so far on kingston, 9 of 30: twin 9 hits; mirror 9 hits; the
doing-nothing reference 9 of 9 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 153 qubits; the smaller share per qubit: lowest 0.804, median 0.986, highest
  0.996; below 0.90: 87, 103. Read beside only. The readout job ran on an earlier calibration time than the batch.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2026-12-27)

In `results/vt-fez-night-2026-12-27/second_hand/vt_kingston/` (both nights of the evening checked together). **All
agree on the declared readings** (A, twin, mirror; copy offset (0, 0); the four cells over 9 circuits; the readout
shares). Of 21 compared items 20 are the same; the one that differs is B at 12 steps under the second hand's own extra
SE per shot, while under the SE that treats qubits as independent it is the same as the record (the record's B agrees
with that reading on all 21 circuits so far; the same kind as 2026-12-26's at 4 steps). B is beside, no word.
