# The DD night, 2026-12-03, ibm_fez: two arms (no DD, DD) in one job of 350 circuits

Declaration: `prereg/ohm_ruler_dd_night_2026-12-03b.md` (declared in 2af40763; queue limit 3). The first declaration
(f90cbed6, limit 2) stopped at its queue rule six minutes earlier (`results/dd-night-2026-12-03`). Run script:
`run_dd_night_2026-12-03b.sh`; log: `run_log.txt`. Raw numbers are in `dd/dd_side.txt` and each arm's `score.txt`;
this page only gathers them.

- Fetch 2026-12-03 11:36 CET: pending ibm_marrakesh 0, **ibm_fez 0**, ibm_kingston 15 (`queue.txt`; at most 3: run).
- build5: 175 circuits, check5 ALL PASS; answers by label sha256 7e232f4c..., byte for byte the sixth night's.
- DD build (sequence X X, windows of 0 dt or more): DD in 165 of 175 circuits; 1 914 of 12 644 windows filled,
  449 350 of 514 216 idle dt; the five DD checks 175 of 175 PASS.
- Job dc8kdj6uqakc73dqi7e0, ibm_fez, submitted 11:39:03 CET, DONE 11:41:45 CET; 350 circuits x 1 000 shots;
  SamplerV2's DD and twirling off (`dd/job/submission.json`). Charge by the formula 96.7 s (psf-os model 110.4 s).
- The sent circuits are `dd/job/circuits.qpy` (unzipped); every other circuit file is gzipped. The unsent builds of
  build5 (`base/unsent_*`) are not kept.

## Predictions (the no-DD arm)

| | prediction | numbers | word |
|---|---|---|---|
| ODD-1 | raw W READS at t = 3 in every arm | A0 0.075, A1 0.167, A2 0.302 (all READS) | **held** |
| ODD-2 | 101 to 104 below tau = 0.3 on the t = 4 \|0> mirror, all arms, copy drow 4 | largest 0.290 (A2 q101); OR5-2 field HELD | **held** |

Running count over the declared nights: 80 declared, 59 held, 20 failed, 1 not read (was 78 / 57 / 20 / 1).

## Beside questions on DD (words by the declared reading; never a verdict)

**DQ1, the t = 3 lean (R2, mean over A0, A1, A2):**

| ruler | no DD | DD | difference (SE) | word |
|---|---|---|---|---|
| (d) | +0.062 | +0.062 | -0.000 (0.019) | NO CHANGE SEEN |
| (de) | +0.044 | +0.041 | -0.003 (0.018) | NO CHANGE SEEN |
| raw W excess | +0.233 | +0.230 | -0.002 (0.034) | NO CHANGE SEEN |

R1 beside: NO CHANGE SEEN in all nine (3 cells x 3 rulers).

**DQ2, physical 101 to 104 on the t = 4 |0> mirror (R2, per qubit over the three arms):** q101 +0.009 (0.025),
q102 +0.008 (0.026), q103 -0.004 (0.026), q104 +0.033 (0.026): NO CHANGE SEEN for all four. R1 beside: 12 of 12
NO CHANGE SEEN. Beside: all twelve DD values below 0.3: no (A2 q101 0.312 with DD, 0.290 without; the DD arm's OR5-2
field reads NOT HELD; no prediction was made on the DD arm).

By the declared reading rows: NO CHANGE SEEN in DQ1 points away from the waits inside the light cone (or to waits
that DD does not reach) as part of the t = 3 lean; NO CHANGE SEEN in DQ2 points away from idle time as the cause of
101 to 104's low values (toward their readout or their gates). One night, one device.

**Beside, not read as words:** of the 66 t = 4 |0> mirror values (22 qubits x 3 arms), 9 move by more than 2 SE
(binomial, in quadrature): 7 up with DD (A1 q92 +0.068, q94 +0.080, q95 +0.074; A2 q94 +0.104, q95 +0.110,
q114 +0.156 (4.0 SE), q115 +0.078) and 2 down (A1 q108 -0.062; A2 q116 -0.118 (3.5 SE)); about 3 would be expected
from shot noise alone if the values were independent (guess, not measured: they share their circuits). 39 of the 66
differences are positive. Of the 120 per-ruler differences in `dd_side.txt`, 1 is above 1.0 in |difference / SE|
(A2_t4_L (a') -0.079 (0.067), -1.2). None of these was declared as a question; they are numbers for a later one.

## Beside, after the data: the paired reading (home, 2026-12-03; never a word)

`notes/dd_night_2026-12-03/paired_beside.py` (numbers in `paired_beside.json` beside it) differences each ruler's
per-pair values between the arms, pair by pair (the arms run the same circuits interleaved in one job), with each
arm's shot-noise term added in quadrature. score5 is rerun unchanged; the kept arrays give the recorded means to
1e-12. The paired SE is 0.33 of the declared quadrature SE in the median (0.07 to 0.60 over 108 rows).

| DQ1 at t = 3, pooled | difference | SE paired | SE quadrature (declared) |
|---|---|---|---|
| (d) | -0.0004 | 0.0084 | 0.0194 |
| (de) | -0.0033 | 0.0082 | 0.0184 |
| raw W excess | -0.0023 | 0.0055 | 0.0339 |

With the paired SE, (de)'s lean of +0.044 changed by -0.003 +/- 0.016 (2 SE) with DD, and the raw W excess of
+0.233 by -0.002 +/- 0.011. Of the 108 rows, 2 are above 2 in |difference / paired SE|, and they are one value
(A1_t4_L (d1) and (d1_tau), +0.052, paired SE 0.024). Chosen after the data, so a reading for the next declaration,
not for this one.

## Second hand (home VS, 2026-12-03)

In `second_hand/` (report in Japanese, `report_ja.md`; script `dd_second_hand.py`; numbers `dd2.json`; the tool's
rerun `dd_rescore_tool_output.txt`), on Python 3.12.13, qiskit 2.5.2, numpy 2.5.5, psf-os 0.3.3:
1. `ohm_ruler_dd.py score` rerun on a copy without `dd/arms/` and `dd/dd_side.*`: dd_side.json and both arms'
   scores5 and scores3 with no number different; dd_side.txt and both qubits.csv byte for byte the same.
2. By hand from `dd/job/raw_counts.json` and `manifest.json` only: 175 + 175 by the `_dd` suffix; raw W at t = 3, the
   twelve 101 to 104 values in both arms, and DQ2's R2 (largest q104 +0.033, 2 SE 0.051): all as recorded.
3. Five sent DD copies (three at t = 4, two at t = 3) against their originals without the tool's check: the same
   qubits, the original operations in the same order, only X pairs and delays added. Their placement in time (ALAP,
   window lengths) was not checked.

## Reproduce

Added 2026-12-07 (home's instruction f); nothing above is changed.

- **Re-score from the raw counts.** From the notebook's root, with psf-os 0.3.3 on the path:
  `python reproduce.py dd-night-2026-12-03b`. It copies `dd/`, `base/` and `base_answers` to a temporary folder and
  runs `tools/rescore_dd_night.py` on the copy, which points the copy's `dd/dd.json` at the copy's `base/` (the record
  names the base folder by the absolute path it had on the night's machine), removes the copy's `dd/arms/` and
  `dd/dd_side.*`, and runs the declared `gpu/ohm_ruler_dd.py score COPY/dd COPY/base_answers --tau 0.3` unchanged (the
  run script's line). `reproduce.py` compares the new `dd/dd_side.json` with this one.
- **Versions.** The night: `versions.txt` (Python 3.12.13, qiskit 2.5.2, qiskit-aer 0.17.2, numpy 2.5.3) and psf-os
  0.3.3. The re-score of 2026-12-07 (workplace cloud workspace: Python 3.13.18, qiskit 2.6.2, qiskit-aer 0.18.4, numpy
  2.5.3, psf-os 0.3.3): `reproduce.py` SAME; by hand, `dd/dd_side.json` and both arms' `scores5.json` and
  `scores3.json` with no number different, `dd/dd_side.txt` and both arms' `qubits.csv` byte for byte the same.
- **Second hand without the tool.** `second_hand/dd_second_hand.py NIGHT_DIR OUT.json` (home VS, 2026-12-03) reads
  only `dd/job/` (raw counts, manifest, circuits), `base/build.json` and `base_answers`; its numbers are
  `second_hand/dd2.json` and its report `second_hand/report_ja.md`.

## Still to do

- A reproduce entry for this record (reproduce.py does not yet know `ohm_ruler_dd.py score`). **Done
  2026-12-07:** `dd-night-2026-12-03b` (see Reproduce).
