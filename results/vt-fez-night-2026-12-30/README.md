# The fez night of the readout job and the verdict batch, on ibm_fez, 2026-12-30

Declarations: `prereg/verdict_accuracy_2026-12-24.md` with `prereg/verdict_accuracy_addendum_2026-12-25.md` (commit
**f5bd0062**). Form B. Run script: home's `run_vt_fez.sh` (`notes/drafts_2026-12-25b/run_vt_fez.sh` unchanged),
NIGHT_MACHINE=home, OpenBLAS kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`.

**First try, the batch stopped at the queue as declared** (`stopped_2026-12-30/stop1_batch_queue7/`, with its log):
fetch 11:41 CET, pending ibm_fez 0: the small readout job dcqdvpu0csbc73fi5he0 sent (11:41:42 CET; calibration time
11:15:27 CET; its score in that folder); the batch's fetch 11:43 CET, pending **ibm_fez 7**: the batch not sent. The
first try's readout job is kept in that folder only; it is not this night's readout.

**The run (second try):**
- Fetch 12:32 CET: pending **ibm_fez 1**, ibm_kingston 0 (`queue_pre.txt`; run).
- **Small readout job** dcqensgq40ec73fu438g, submitted 12:33:06 CET; 154 working qubits (72 and 149 failed); formula
  4.8 s; check ALL PASS.
- Second fetch 12:33 CET: ibm_fez 1 (`queue_vt.txt`; run). The batch: 16 circuits (copy offset 4, 0); twin check and
  hub check ALL PASS; answers and twin answers the same bytes as the earlier batches'.
- **Batch job** dcqeomnqvvas73aptlg0, submitted 12:34:48 CET; formula 19.8 s, psf-os model 20.9 s.
- Calibration at submit (time only): 2026-12-30 11:45:31 CET, the same for both jobs. The seconds charged were not read.
- Home's checks: `reproduce.py` entries `vt-fez-night-2026-12-30-pre` and `-vt`: 2 of 2 SAME (`.qpy` gzipped).

## The verdict batch, batch 7 of 10: numbers without words

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.680, READS | 0.536, READS | True |
| N33_th0785_s08 | READS | 0.452, READS | 0.324, READS | False |
| N33_th0785_s12 | DOES NOT READ | 0.293, READS | 0.195, DOES NOT READ | False |

At 12 steps: A's MSE 0.11989 against its line 0.11182 (half the mean square 0.22363); the twin's r 0.29347 against
the line 0.29289.

This batch: twin 2 hits and 1 trusted wrongly (s12); mirror 3 hits.

Counted so far on fez, 21 of 30: twin 19 hits and 2 trusted wrongly (2026-12-24 and 2026-12-30, both at 12 steps);
mirror 17 hits and 4 thrown away wrongly; the doing-nothing reference 19 of 21 read.

## Beside, no word

- The small readout job (`score_pre.txt`): 154 qubits; the smaller share per qubit: lowest 0.674, median 0.986, highest
  0.995; below 0.90: 25, 27, 53, 65, 83, 89, 90, 102, 113, 129, 148. Read beside only.
- Local paths in `run_log.txt` and `vt/report.json` kept as run.

## Second hand (home VS, 2026-12-30, both nights of the evening)

`second_hand/` holds the second hand of both nights: `vt_fez/` for this night and `vt_kingston/` for
`results/vt-kingston-night-2026-12-30/`; `step0.json`, `report_ja.md`, `SHA256SUMS` once for the two. Computed with its
own code, without the notebook's tools; the records' scores opened only after. **All agree** (21 of 21 verdicts and
lists; the largest difference in an unrounded number 2.2e-16): the 112 files of this record the same as the PC folder
(the 34 of the stopped first try among them, also the same as that try's own folder); the answers the same bytes as
earlier nights'; f5bd0062 an ancestor with `prereg/` unchanged; copy offset (4, 0). At 12 steps unrounded: A's MSE
0.11989249006872703 against 0.11181581615745852, DOES NOT READ; the twin's r 0.293469696969697 (record
0.29346969696969705), 0.00058 over the line, READS; the mirror's s 0.1948, DOES NOT READ. Its extra B under an SE per
shot agrees with the record on all six circuits this time (the record's B agrees with the independent-qubit reading on
all 39 so far). The four cells over 21 circuits the same as above.

Its notes: the 12-step twin's READS is 0.00058 from the line, closer than the 12-step mirror's on 2026-12-29; its SE
was not measured. The run's own files keep the local paths, as decided; the declaration's first line as committed;
this evening's instruction said nothing of results in advance.
