# The fez night of the readout job and the verdict batch, on ibm_fez, 2026-12-29

Declarations: `prereg/verdict_accuracy_2026-12-24.md` with `prereg/verdict_accuracy_addendum_2026-12-25.md` (commit
**f5bd0062**). Form B. Run script: home's `run_vt_fez.sh` (`notes/drafts_2026-12-25b/run_vt_fez.sh` unchanged),
NIGHT_MACHINE=home, OpenBLAS kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`. Scores:
`score_pre.txt` and `pre/`, `score_vt.txt` and `vt/`.

**The run** (the first try; no stop):
- Fetch 12:14 CET: pending **ibm_fez 1**, ibm_kingston 0 (`queue_pre.txt`; run).
- **Small readout job** dcppc7412kfc73cgr120, submitted 12:14:36 CET; 154 working qubits (72 and 149 failed); formula
  4.8 s; check ALL PASS.
- Second fetch 12:15 CET: ibm_fez 0 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 4, 0); twin check and
  hub check ALL PASS; answers and twin answers the same bytes as the earlier batches'.
- **Batch job** dcppd290gkds738kkf4g, submitted 12:16:24 CET; formula 19.8 s, psf-os model 20.9 s.
- Calibration at submit (time only): 2026-12-29 12:05:10 CET, the same for both jobs. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-fez-night-2026-12-29-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch, batch 6 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.713, READS | 0.670, READS | True |
| N33_th0785_s08 | READS | 0.537, READS | 0.446, READS | False |
| N33_th0785_s12 | READS | 0.378, READS | 0.298, READS | False |

This batch: twin 3 hits; mirror 3 hits (at 12 steps the mirror's shrink 0.2979 against the line 0.2929).

Counted so far on fez, 18 of 30: twin 17 hits and 1 trusted wrongly; mirror 14 hits and 4 thrown away wrongly; the
doing-nothing reference 17 of 18 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 154 qubits; the smaller share per qubit: lowest 0.651, median 0.986, highest
  0.997; below 0.90: 5, 11, 35, 41, 83, 90, 102, 113, 126, 148. Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2026-12-29, both nights of the evening)

`second_hand/` holds the second hand of both nights: `vt_fez/` for this night and `vt_kingston/` for
`results/vt-kingston-night-2026-12-29/`; `step0.json`, `report_ja.md`, `SHA256SUMS` once for the two. Computed with its
own code (that of 2026-12-28), without the notebook's tools; the records' scores opened only after. **All agree** (the
largest difference in an unrounded number 2.2e-16): the 78 files of this record the same as the PC folder; the answers
the same bytes as earlier nights'; f5bd0062 unchanged; copy offset (4, 0); the verdicts and lists 20 of 21 the same, the
one that differs being B at 4 steps under its own extra SE per shot (under the SE that treats qubits as independent it
is the same as the record, as on all 33 circuits so far; B is beside, no word); the four cells over 18 circuits the
same as above. The 12-step mirror unrounded: 0.29792387834785283 (record 0.2979238783478529), 0.00503 over the line.

Its notes: home's instruction to it said, before it computed, that the 12-step mirror was close to the line, so it knew
part of a result in advance; it says so in its report (home's mistake, not repeated in later instructions). The
12-step mirror's READS is 0.005 from the line; its SE was not measured. The run's own files keep the local paths, as
decided; the declaration's first line as committed.
