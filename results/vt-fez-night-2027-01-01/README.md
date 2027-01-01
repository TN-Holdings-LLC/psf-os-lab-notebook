# The fez night of the readout job and the verdict batch, on ibm_fez, 2027-01-01

Declarations: `prereg/verdict_accuracy_2026-12-24.md` with `prereg/verdict_accuracy_addendum_2026-12-25.md` (commit
**f5bd0062**). Form B. Run script: home's `run_vt_fez.sh` (`notes/drafts_2026-12-25b/run_vt_fez.sh` unchanged),
NIGHT_MACHINE=home, OpenBLAS kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`.

**The run** (the first try; no stop):
- Fetch 12:10 CET: pending **ibm_fez 0**, ibm_kingston 1 (`queue_pre.txt`; run).
- **Small readout job** dcrojfjnd80s73dnv3r0, submitted 12:10:53 CET; 154 working qubits (72 and 149 failed); formula
  4.8 s; check ALL PASS.
- Second fetch 12:11 CET: ibm_fez 0 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 4, 0); twin check and
  hub check ALL PASS; answers and twin answers the same bytes as the earlier batches'.
- **Batch job** dcrok7egl3tc73egbhh0, submitted 12:12:27 CET; psf-os model 20.9 s.
- Calibration at submit (time only): 2027-01-01 11:59:30 CET, the same for both jobs. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-fez-night-2027-01-01-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch, batch 9 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.716, READS | 0.583, READS | True |
| N33_th0785_s08 | READS | 0.538, READS | 0.382, READS | False |
| N33_th0785_s12 | READS | 0.365, READS | 0.253, DOES NOT READ | False |

At 12 steps: A's MSE 0.08391 against its line 0.11182 (half the mean square 0.22363); the mirror's s 0.253 against the
line 0.29289.

This batch: twin 3 hits; mirror 2 hits and 1 thrown away wrongly (s12).

Counted so far on fez, 27 of 30: twin 25 hits and 2 trusted wrongly (2026-12-24 and 2026-12-30, both at 12 steps);
mirror 21 hits and 6 thrown away wrongly; the doing-nothing reference 25 of 27 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 154 qubits; the smaller share per qubit: lowest 0.695, median 0.985, highest
  0.996 (the median with an even count is the upper middle value, as on 2026-12-31); below 0.90: 25, 83, 102, 131, 148.
  Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2027-01-01, both nights of the evening)

`second_hand/` holds the second hand of both nights: `vt_fez/` for this night and `vt_kingston/` for
`results/vt-kingston-night-2027-01-01/`; `step0.json`, `report_ja.md`, `SHA256SUMS` once for the two (18 files; the
sums check). Computed with its own code, without the notebook's tools; the records' scores opened only after. **21 of
21 items the same on each night, the verdicts included** (the largest difference in an unrounded number 2.2e-16):
step0 78 of 78 files the same as the PC folder on each night; `run_log.txt` the same bytes as the PC log; the answers
the same bytes as on 2026-12-24 and 2026-12-31; f5bd0062 an ancestor with `prereg/` unchanged; copy offset (4, 0)
here and (0, 0) on kingston; the twin answers recomputed with difference 0. At 12 steps the mirror's s
0.25322308452493725 against the record's 0.2532230845249373 (difference 5.6e-17). Tonight its extra B under an SE per
shot also agreed on all six circuits. The four cells over 27 circuits on fez and 24 on kingston the same as in the two
READMEs.

As asked, it placed beside the 21 items the readout median taken the record's way (`[n // 2]`, three places): 0.985
here (154 qubits; the two middle values 0.985 and 0.98525 give 0.985 either way) and 0.987 on kingston (153 qubits),
both the same as the records.

Its notes: the declaration's first line still reads as committed; the run's own files keep the local paths, as
decided; the instruction and the commit title said nothing of results in advance.
