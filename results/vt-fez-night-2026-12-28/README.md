# The fez night of the readout job and the verdict batch, on ibm_fez, 2026-12-28

Declarations: `prereg/verdict_accuracy_2026-12-24.md` with `prereg/verdict_accuracy_addendum_2026-12-25.md` (commit
**f5bd0062**). Form B. Run script: home's `run_vt_fez.sh` (`notes/drafts_2026-12-25b/run_vt_fez.sh` unchanged),
NIGHT_MACHINE=home, OpenBLAS kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`. Scores:
`score_pre.txt` and `pre/`, `score_vt.txt` and `vt/`.

**The run** (the first try; no stop):
- Fetch 09:48 CET: pending **ibm_fez 0**, ibm_kingston 1 (`queue_pre.txt`; run).
- **Small readout job** dcp24q1kg2os73eso4a0, submitted 09:48:39 CET; 154 working qubits (72 and 149 failed); formula
  4.8 s; check ALL PASS.
- Second fetch 09:49 CET: ibm_fez 0 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 4, 0); twin check and
  hub check ALL PASS; answers and twin answers the same bytes as the earlier batches'.
- **Batch job** dcp25hhkg2os73eso5rg, submitted 09:50:13 CET; formula 19.8 s, psf-os model 20.9 s.
- Calibration at submit (time only): 2026-12-27 12:57:08 CET, the same for both jobs. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-fez-night-2026-12-28-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch, batch 5 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.688, READS | 0.559, READS | True |
| N33_th0785_s08 | READS | 0.491, READS | 0.340, READS | False |
| N33_th0785_s12 | READS | 0.336, READS | 0.211, DOES NOT READ | False |

This batch: twin 3 hits; mirror 2 hits and 1 thrown away wrongly (s12).

Counted so far on fez, 15 of 30: twin 14 hits and 1 trusted wrongly; mirror 11 hits and 4 thrown away wrongly; the
doing-nothing reference 14 of 15 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 154 qubits; the smaller share per qubit: lowest 0.567, median 0.985, highest
  0.994; below 0.90: 1, 21, 83, 102, 113, 126, 148. Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run (the change to `~` comes with the output-only tool
  changes after 30, as decided on 2026-12-27).
