# The fez night of the readout job and the verdict batch, on ibm_fez, 2026-12-25

Declarations (one commit, **f5bd0062**): `prereg/verdict_accuracy_addendum_2026-12-25.md` (a night of the readout job
and the batch only carries a batch, counted in the same 30 as `prereg/verdict_accuracy_2026-12-24.md`) and
`prereg/verdict_accuracy_kingston_2026-12-25.md` (not used on this night). Form B. Run script: home's `run_vt_fez.sh`
(`notes/drafts_2026-12-25b/run_vt_fez.sh` unchanged), NIGHT_MACHINE=home, OpenBLAS kernel Haswell, Python 3.12.13,
numpy 2.5.5, qiskit 2.6.2, qiskit-aer 0.18.4, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`. Scores:
`score_pre.txt` and `pre/`, `score_vt.txt` and `vt/`.

**The run** (the first try; no stop):
- Fetch 11:30 CET: pending **ibm_fez 1**, ibm_kingston 4, ibm_marrakesh not visible (`queue_pre.txt`; run).
- **Small readout job** dcn4bucs3rfc73bg6jj0, submitted 11:31:21 CET; 2 circuits x 4 000 shots, 154 working qubits
  (72 and 149 failed); formula 4.8 s, psf-os model 5.2 s; check ALL PASS (`build_pre.txt`, `check_pre.txt`).
- Second fetch 11:32 CET: ibm_fez 1 (`queue_vt.txt`; run). The batch: `N33_th0785_s04/08/12` with twins and mirrors,
  16 circuits; twin check and hub check ALL PASS (`twin_check_vt.txt`, `hub_check_vt.txt`); answers sha256 aba52adf...,
  twin answers 027c6a99... (`vt_answers.sha256`), the same bytes as batch 1's.
- **Batch job** dcn4cmm3bgfs73ducfo0, submitted 11:32:57 CET; formula 19.8 s, psf-os model 20.9 s.
- The night by the formula: 24.6 s. The seconds charged were not read tonight.
- Calibration at submit (time only): 2026-12-25 11:05:21 CET, the same for both jobs.
- Home's checks: `reproduce.py` entries `vt-fez-night-2026-12-25-pre` and `-vt`: 2 of 2 SAME, after the `.qpy` files were
  stored gzipped (`gzip -n`); the 2026-12-24 entries `-pre` and `-vt` again SAME on the same setup.

## The verdict batch, batch 2 of 10: numbers without words

Words only when 30 user circuits are pooled.

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.696, READS | 0.606, READS | False |
| N33_th0785_s08 | READS | 0.503, READS | 0.385, READS | False |
| N33_th0785_s12 | READS | 0.341, READS | 0.249, DOES NOT READ | False |

This batch: twin 3 hits; mirror 2 hits and 1 thrown away wrongly (s12).

Counted so far, 6 of 30 (batch 1 on 2026-12-24, batch 2 here): twin 5 hits and 1 trusted wrongly (batch 1, s12);
mirror 5 hits and 1 thrown away wrongly (batch 2, s12); the doing-nothing reference 5 of 6 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 154 qubits; the smaller of P(0 | |0>) and P(1 | |1>) per qubit: lowest
  0.667, median 0.985, highest 0.997; below 0.90: 83, 102, 113, 123, 141, 143, 148. Read beside only (no word, no
  placement), as the addendum says; the batch does not depend on it.
- The night's local paths (/home/psf/...) in `run_log.txt` and `vt/report.json` are kept as run, as in earlier records.
- The kingston night of the same evening stopped at the queue as declared (ibm_kingston 4, then 148 pending; neither
  job sent); its record goes with the kingston night when it runs.

## Second hand (home VS, 2026-12-25)

`second_hand/` (its own code, outputs, `SHA256SUMS`, `report_ja.md`). Computed with its own code (its 2026-12-24 code
for the batch reused, as it says), without the notebook's tools or psf-verify; the record's scores opened only after.
**All agree; the largest difference in any number is 1.1e-16, the readout shares differ by 0:** the 78 files of this
record the same as the PC folder (`run_log.txt` the same bytes as the night's log; the two answer files the same bytes
as 2026-12-24's); the 16 circuits (3 user, 3 floors, 3 mirrors, 3 twins, 4 sentinels), the twins' RZ all multiples of
pi/2 and their CZ order the user's, the twin answers 0 from its own stabilizer run; the three circuits' A, twin and
mirror verdicts and B the same (A at 12 steps inside the line by 0.0169); the four cells over the 6 circuits counted so
far the same as above; the readout job's seven qubits below 0.90 the same.

Its notes (beside, not differences): the record keeps the night's local path in `vt/report.json` (2) and `run_log.txt`
(7), as earlier records do; its own 2026-12-24 report (`results/demon-q90-vt-night-2026-12-24/second_hand/report_ja.md`)
quoted such a path, left as committed; the declared addendum's first line still reads "DRAFT (not declared)", as the
2026-12-24 declarations do (copied from the drafts unchanged; the commit f5bd0062 is the declaration).

## Limits

As declared. The verdict batch: 6 of 30 circuits counted, no words; one circuit at three depths on ibm_fez on two nights.
The readout job is read beside only.

psf-os 0.4.2 was released the same evening (PyPI; Zenodo version DOI 10.5281/zenodo.25627317); this night ran on 0.4.1.
