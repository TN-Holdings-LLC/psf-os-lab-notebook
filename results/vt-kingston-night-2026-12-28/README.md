# The kingston night of the readout job and the verdict batch, on ibm_kingston, 2026-12-28

Declaration: `prereg/verdict_accuracy_kingston_2026-12-25.md` (commit **f5bd0062**): kingston-only nights, N = 30,
never pooled with fez. Form B. Run script: home's `run_vt_kingston.sh` (unchanged), NIGHT_MACHINE=home, OpenBLAS
kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`.

**First try, the batch stopped at the queue as declared** (`stopped_2026-12-28/stop1_batch_queue7/`, with its log):
fetch 09:51 CET, pending ibm_kingston 1: the small readout job dcp267m3bgfs73e0s9m0 sent (09:51:41 CET; calibration
time 09:44:01 CET; its score in that folder: 153 qubits, lowest 0.898, median 0.987, below 0.90: 131); the batch's
fetch 09:53 CET, pending **ibm_kingston 7**: the batch not sent. The first try's readout job is kept in that folder
only; it is not this night's readout.

**The run (second try):**
- Fetch 10:20 CET: pending **ibm_kingston 1**, ibm_fez 0 (`queue_pre.txt`; run).
- **Small readout job** dcp2k3ss3rfc73bim610, submitted 10:21:18 CET; 153 working qubits (113, 121 and 146 failed);
  formula 4.8 s; check ALL PASS.
- Second fetch 10:23 CET: ibm_kingston 1 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 0, 0); twin check
  and hub check ALL PASS; answers the same bytes as the earlier batches'.
- **Batch job** dcp2lj4f4m3s73cmlhig, submitted 10:24:26 CET; formula 19.8 s, psf-os model 20.9 s.
- Calibration at submit (time only): 2026-12-28 10:14:42 CET, the same for both jobs. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-kingston-night-2026-12-28-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch on kingston, batch 4 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.860, READS | 0.763, READS | True |
| N33_th0785_s08 | READS | 0.756, READS | 0.522, READS | True |
| N33_th0785_s12 | READS | 0.648, READS | 0.403, READS | False |

This batch: twin 3 hits; mirror 3 hits. Counted so far on kingston, 12 of 30: twin 12 hits; mirror 12 hits; the
doing-nothing reference 12 of 12 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 153 qubits; the smaller share per qubit: lowest 0.744, median 0.986,
  highest 0.996; below 0.90: 130, 138. Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2026-12-28)

In `results/vt-fez-night-2026-12-28/second_hand/vt_kingston/` (both nights of the evening checked together). **All
agree:** the 112 files of this record the same as the PC folder (the 34 of the stopped first try among them, also the
same as that try's own folder); copy offset (0, 0); the verdicts and lists 21 of 21 the same; the four cells over 12
circuits the same as above.
