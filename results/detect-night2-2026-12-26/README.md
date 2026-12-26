# The second detection night on ibm_fez, declared and run 2026-12-26

Declaration: `prereg/detect_night2_2026-12-26.md` and `prereg/detect_night2_expected_2026-12-26.json` (declared in
**6fbf6482**; the workplace's drafts' bytes; rule 6 PASS 7, FAIL 0, SKIPPED 6 on 2026-12-25's fez record), form B. Run
script: home's `run_detect2.sh` (`notes/drafts_2026-12-25b/run_detect2.sh` unchanged), NIGHT_MACHINE=home, OpenBLAS
kernel Haswell, psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`. Words: `detect/score.txt`,
`detect/score.json` (the run's `score.txt` is the scorer's screen output); the arms: `detect/arm_C/`, `detect/arm_P/`
(each `scan/` and `readout/`); the readout job: `pre/readout.json`, `score_pre.txt`; beside: `beside.txt`,
`plan_vs_expected.txt`.

**The run** (the first try; no stop):
- Fetch 11:30 CET: pending **ibm_fez 0**, ibm_kingston 1, ibm_marrakesh not visible (`queue_pre.txt`; run).
- **Small readout job** dcnpeom3bgfs73dv7360, submitted 11:30:58 CET; 2 circuits x 4 000 shots, 154 working qubits (72
  and 149 failed); formula 4.8 s; check ALL PASS.
- Second fetch 11:31 CET: ibm_fez 0 (`queue_main.txt`). The main job built on the first fetch's record: 34 circuits x
  4 000 shots (15 scan and 2 readout circuits per arm); planted 12 edges (each CZ x3), rotations 0.4 / 0.8 / 1.2 (8
  each), delays 5 000 / 10 000 / 20 000 dt (8 each); check 34 of 34 PASS, plan as drawn, every working edge once per
  k and arm, delays off the grid 0.
- **The sites against the declaration's lists** (`plan_vs_expected.txt`): seed, edges, rotation, delay, r, theta,
  delay_dt, k and shots the same; the 34 circuits' sha256 34 of 34 the same: SAME AS THE DECLARATION'S LISTS.
- **Main job** dcnpf9u3bgfs73dv73o0, submitted 11:32:07 CET; formula 39.2 s, with the delays' term 40.6 s, with fez's
  margin 42.6 s; psf-os model 42.4 s. The seconds charged were not read.
- Calibration at submit (time only): 2026-12-26 10:14:36 CET, the same for both jobs.
- Home's checks: `reproduce.py` entries `detect-night2-2026-12-26-pre`, `detect-night2-2026-12-26` and the four arm
  entries: 6 of 6 SAME, after the `.qpy` files were stored gzipped (`gzip -n`). `detect/logical/` and `pre/logical/` are
  not stored, as in earlier records.

## The words (planted arm against clean arm; beside every rate, doing nothing: detection 0, false alarm 0)

| kind | detection (x of n) | false alarm (x of n) | location-hit | DN-1 | DN-2 | DN-3 |
|---|---|---|---|---|---|---|
| coupler | 7 of 12 = 0.583 (SE 0.143) | 1 of 159 = 0.006 (SE 0.008) | 0.875 (SE 0.132) | FLAGS PLANTED SITES | NO FALSE ALARM SEEN | LANDS ON PLANTED SITES |
| rotation | 16 of 24 = 0.667 (SE 0.097) | 0 of 129 = 0.000 (SE 0.005) | 1.000 (SE 0.042) | FLAGS PLANTED SITES | NO FALSE ALARM SEEN | LANDS ON PLANTED SITES |
| delay | 24 of 24 = 1.000 (SE 0.029) | 0 of 127 = 0.000 (SE 0.006) | 1.000 (SE 0.029) | FLAGS PLANTED SITES | NO FALSE ALARM SEEN | LANDS ON PLANTED SITES |

By strength (DN-1s): rotation rx(0.4) 0 of 8 NOT SHOWN AT THIS STRENGTH; rx(0.8) 8 of 8 and rx(1.2) 8 of 8 FLAGS AT
THIS STRENGTH. Delay 5 000, 10 000 and 20 000 dt: 8 of 8 each, FLAGS AT THIS STRENGTH.

The predictions (each a guess, 推測（測っていない）, as declared in section 5): rotation NOT SHOWN at rx(0.4) and FLAGS at
rx(0.8) and rx(1.2): held. Delay FLAGS at 10 000 and 20 000 dt: held (no prediction at 5 000 dt). Couplers FLAGS
PLANTED SITES and NO FALSE ALARM SEEN: held.

The words hold for these plants, at these strengths, at these sites, on this device and night (the declaration's
limits). The faults are planted: finding them does not show that the rules find, as well, the faults that arise on the
device by themselves.

## Beside, no word

- Couplers at 3 SE: detection 8, false alarms 1; by the first night's rule: detection 2 of 8, false alarms 0; the
  planted edges' z (`detect/score.txt`).
- Rotation and delay by the arms' difference above 3.0 SE: detection 24 each (8 per strength), false alarms 0.
- The arms' scans: arm C FALLS WITH CZ on 139 of 171 edges, NEGATIVE AT K on 3; arm P 144 and 4; avoid lists 43 of 171
  in both arms.
- The planted sites' readout from the small readout job (`beside.txt`): of the coupler qubits, 83, 102 and 113 below
  0.90; of the rotation and delay qubits, none.

## Second hand (home VS, 2026-12-26, the three nights of the evening)

`second_hand/` holds the second hand of all three nights of 2026-12-26: `detect2/` for this night, `vt_fez/` and
`vt_kingston/` for `results/vt-fez-night-2026-12-26/` and `results/vt-kingston-night-2026-12-26/`; `step0.json`,
`report_ja.md`, `SHA256SUMS` once for the three. Computed with its own code (its code of 2026-12-23 and 2026-12-25
reused, as it says), without the notebook's tools; the records' scores opened only after.

**This night, all agree** (the largest difference in an unrounded number 2.2e-16): the 172 files of this record the same
as the PC folder; the planted sites re-drawn by the declaration's seed the same as `plan.json`, the expected lists and
section 3b; the 34 circuits as declared, sha256 34 of 34 the same; the three kinds' counts, rates, SEs, the 15 words
and DN-1s, the 342 NEGATIVE AT K words and the 23 lists the same. What did not agree, as it is: the record's d to 4
places differs in the last place (1e-4) on 98 values, all at a true value on a half (rounding order, as on 2026-12-23);
this night's rule uses the unrounded d, so no word is touched.

Its notes (beside, not differences; not declared): the coupler kind's one false alarm is 103-104; of the five planted
coupler edges not found, 102-103 and 113-119 moved the other way (z -10.1 and -4.73), and read on both sides the
detection would be 9 of 12, a guess not measured (CZ x3 may turn the change to the side this night's one-sided rule
does not see), not the declared rule; the declaration's first line "DRAFT (not declared)" (copied unchanged); local
paths kept as run.
