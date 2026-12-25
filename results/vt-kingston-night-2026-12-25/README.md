# The kingston night of the readout job and the verdict batch, on ibm_kingston, 2026-12-25

Declaration: `prereg/verdict_accuracy_kingston_2026-12-25.md` (commit **f5bd0062**): kingston-only nights, N = 30, its
own four cells and its own words, never pooled with fez's count. Form B. Run script: home's `run_vt_kingston.sh`
(`notes/drafts_2026-12-25b/run_vt_kingston.sh` unchanged), NIGHT_MACHINE=home, OpenBLAS kernel Haswell, Python 3.12.13,
numpy 2.5.5, qiskit 2.6.2, qiskit-aer 0.18.4, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`. Scores:
`score_pre.txt` and `pre/`, `score_vt.txt` and `vt/`.

**First try, stopped at the queue as declared** (`stopped_2026-12-25/stop1_queue4_148`, with its log; at home
`vt_night_kingston_2026-12-25_stop1_queue4_148`): fetch 11:33 CET, pending **ibm_kingston 4**: the readout job not sent
(the batch goes on, as declared); the batch's fetch 11:34 CET, pending **ibm_kingston 148**: the batch not sent. Neither
job sent.

**The run:**
- Fetch 12:45 CET: pending **ibm_kingston 0**, ibm_fez 0, ibm_marrakesh not visible (`queue_pre.txt`; run).
- **Small readout job** dcn5f3ks3rfc73bg81ag, submitted 12:46:22 CET; 2 circuits x 4 000 shots, 153 working qubits
  (113, 121 and 146 failed); formula 4.8 s, psf-os model 5.2 s; check ALL PASS (`build_pre.txt`, `check_pre.txt`).
- Second fetch 12:47 CET: ibm_kingston 0 (`queue_vt.txt`; run). The batch: `N33_th0785_s04/08/12` with twins and
  mirrors, 16 circuits (copy offset 0, 0); twin check and hub check ALL PASS; answers sha256 aba52adf..., twin answers
  027c6a99... (`vt_answers.sha256`), the same bytes as fez's.
- **Batch job** dcn5frm3bgfs73dudsm0, submitted 12:47:57 CET; formula 19.8 s, psf-os model 20.9 s.
- The night by the formula: 24.6 s. The seconds charged were not read.
- Calibration at submit (time only): 2026-12-25 11:10:44 CET, the same for both jobs.
- Home's checks: `reproduce.py` entries `vt-kingston-night-2026-12-25-pre` and `-vt`: 2 of 2 SAME, after the `.qpy` files
  were stored gzipped (`gzip -n`).

## The verdict batch on kingston, batch 1 of 10: numbers without words

Words only when 30 user circuits on ibm_kingston are pooled.

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.852, READS | 0.797, READS | True |
| N33_th0785_s08 | READS | 0.759, READS | 0.581, READS | True |
| N33_th0785_s12 | READS | 0.665, READS | 0.445, READS | True |

Counted so far on kingston, 3 of 30: twin 3 hits; mirror 3 hits; the doing-nothing reference 3 of 3 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 153 qubits; the smaller of P(0 | |0>) and P(1 | |1>) per qubit: lowest
  0.876, median 0.986, highest 0.996; below 0.90: 131, 132. Read beside only (no word, no placement); the readout
  shares of the batch's qubits are read beside later, as the declaration says.
- The night's local paths (/home/psf/...) in `run_log.txt` and `vt/report.json` are kept as run, as in earlier records.
- The same evening's fez night is `results/vt-fez-night-2026-12-25/`; the two counts are not pooled.
