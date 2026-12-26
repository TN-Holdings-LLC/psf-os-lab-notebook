# The kingston night of the readout job and the verdict batch, on ibm_kingston, 2026-12-26

Declaration: `prereg/verdict_accuracy_kingston_2026-12-25.md` (commit **f5bd0062**): kingston-only nights, N = 30,
never pooled with fez. Form B. Run script: home's `run_vt_kingston.sh` (unchanged), NIGHT_MACHINE=home, OpenBLAS
kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`.

**The run** (the first try; no stop):
- Fetch 11:36 CET: pending **ibm_kingston 0**, ibm_fez 0 (`queue_pre.txt`; run).
- **Small readout job** dcnphh63bgfs73dv75sg, submitted 11:36:53 CET; 153 working qubits (113, 121 and 146 failed);
  formula 4.8 s; check ALL PASS.
- Second fetch 11:37 CET: ibm_kingston 0 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 0, 0); twin check
  and hub check ALL PASS; answers the same bytes as the earlier batches'.
- **Batch job** dcnpi8sf4m3s73cl0d00, submitted 11:38:27 CET; formula 19.8 s, psf-os model 20.9 s.
- Calibration at submit (time only): 2026-12-26 10:56:55 CET. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-kingston-night-2026-12-26-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch on kingston, batch 2 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.856, READS | 0.788, READS | True |
| N33_th0785_s08 | READS | 0.742, READS | 0.577, READS | True |
| N33_th0785_s12 | READS | 0.655, READS | 0.442, READS | False |

This batch: twin 3 hits; mirror 3 hits. Counted so far on kingston, 6 of 30: twin 6 hits; mirror 6 hits; the
doing-nothing reference 6 of 6 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 153 qubits; the smaller share per qubit: lowest 0.877, median 0.986, highest
  0.997; below 0.90: 58, 130, 131. Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2026-12-26)

In `results/detect-night2-2026-12-26/second_hand/vt_kingston/` (the evening's three nights checked together; `step0.json`,
`report_ja.md` and `SHA256SUMS` there). Computed with its own code, without the notebook's tools; the record's scores
opened only after. The 78 files of this record the same as the PC folder; the answers the same bytes as 2026-12-24's.
**All agree on the declared readings** (A, twin, mirror, the four cells over 6 circuits; copy offset (0, 0)). Of 21
compared items 20 are the same; the one that differs is B at 4 steps under the second hand's own extra SE per shot
(outside), while under the SE that treats qubits as independent it is inside, as the record says; the record's B agrees
with that reading on all 15 circuits since 2026-12-24. B is beside, no word.
