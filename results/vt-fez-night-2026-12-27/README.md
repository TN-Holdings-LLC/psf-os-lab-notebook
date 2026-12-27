# The fez night of the readout job and the verdict batch, on ibm_fez, 2026-12-27

Declarations: `prereg/verdict_accuracy_2026-12-24.md` with `prereg/verdict_accuracy_addendum_2026-12-25.md` (commit
**f5bd0062**). Form B. Run script: home's `run_vt_fez.sh` (`notes/drafts_2026-12-25b/run_vt_fez.sh` unchanged),
NIGHT_MACHINE=home, OpenBLAS kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`. Scores:
`score_pre.txt` and `pre/`, `score_vt.txt` and `vt/`.

**The run** (the first try; no stop):
- Fetch 11:39 CET: pending **ibm_fez 1**, ibm_kingston 3 (`queue_pre.txt`; run).
- **Small readout job** dcoem563bgfs73e018ug, submitted 11:40:20 CET; 154 working qubits (72 and 149 failed); formula
  4.8 s; check ALL PASS.
- Second fetch 11:41 CET: ibm_fez 1 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 4, 0); twin check and
  hub check ALL PASS; answers and twin answers the same bytes as the earlier batches'.
- **Batch job** dcoemt4f4m3s73clq200, submitted 11:41:51 CET; formula 19.8 s, psf-os model 20.9 s.
- Calibration at submit (time only): 2026-12-27 10:33:46 CET, the same for both jobs. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-fez-night-2026-12-27-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch, batch 4 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.707, READS | 0.571, READS | True |
| N33_th0785_s08 | READS | 0.507, READS | 0.351, READS | False |
| N33_th0785_s12 | READS | 0.367, READS | 0.209, DOES NOT READ | False |

This batch: twin 3 hits; mirror 2 hits and 1 thrown away wrongly (s12).

Counted so far on fez, 12 of 30: twin 11 hits and 1 trusted wrongly; mirror 9 hits and 3 thrown away wrongly; the
doing-nothing reference 11 of 12 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 154 qubits; the smaller share per qubit: lowest 0.592, median 0.985, highest
  0.996; below 0.90: 1, 21, 35, 41, 83, 102, 126, 148. Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2026-12-27, both nights of the evening)

`second_hand/` holds the second hand of both nights: `vt_fez/` for this night and `vt_kingston/` for
`results/vt-kingston-night-2026-12-27/`; `step0.json`, `report_ja.md`, `SHA256SUMS` once for the two. Computed with its
own code, without the notebook's tools; the records' scores opened only after. **All agree** (the largest difference
1.1e-16; 21 of 21 verdicts and lists the same): the 78 files of this record the same as the PC folder; the answers the
same bytes as 2026-12-24's and 2026-12-26's; no change in `prereg/` since f5bd0062 but the detection night's two
files; copy offset (4, 0); the four cells over 12 circuits the same as above.

Its notes (beside, not differences; a guess not measured): on fez the mirror said DOES NOT READ at 12 steps on all four
nights; it was right only on 2026-12-24 (when A also did not read) and threw away wrongly on the other three; at 12
steps the mirror's shrink may come out stricter than A. The declarations' first line "DRAFT (not declared)"; local
paths kept as run.
