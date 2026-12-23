# Where the rules find planted faults: the detection night on ibm_fez, declared 2026-12-22, run 2026-12-23

Declaration: `prereg/detect_night_2026-12-22.md` (declared in 93df389c), form B. Run script: home's `run_detect.sh`
(`notes/drafts_2026-12-22/run_detect.sh` unchanged), NIGHT_MACHINE=home, OpenBLAS kernel Haswell (`versions.txt`).
Log: `run_log.txt`. Words: `detect/score.txt`, `detect/score.json` (the run's `score.txt` is the scorer's screen
output); the arms: `detect/arm_C/`, `detect/arm_P/` (each `scan/` and `readout/`); the readout job: `pre/readout.json`,
`score_pre.txt`; beside: `beside.txt`, `plan_vs_expected.txt`.

**Tries that stopped at the queue on 2026-12-22, as declared** (`stopped_2026-12-22/`, each with its log; the
folders were `detect_night_2026-12-22_stop2_queue78`, `_stop3_queue4`, `_stop4_queue4` at home):

- First try, fetch 12:38 CET: pending **ibm_fez 0**, ibm_kingston 2, ibm_marrakesh not visible, so the small readout
  job was built, checked and sent: **dcl62je3bgfs73dramlg**, submitted 12:38:53 CET, charged 5 s (its
  `raw_counts.json`). The second fetch, 12:41 CET, read **ibm_fez 78** pending: the main job not sent, as declared
  (`stopped_2026-12-22/stop2_queue78`). **This readout job is kept as the record of a stopped try and is used for no
  score, no word and no beside line of this night**: the night's readout job is the one sent on the run below, before
  its own main job (form B).
- Second try, fetch 14:54 CET: pending **ibm_fez 4**, ibm_kingston 2: no run, as declared; neither job sent
  (`stopped_2026-12-22/stop3_queue4`).
- Third try, fetch 15:16 CET: pending **ibm_fez 4**, ibm_kingston 7: no run, as declared; neither job sent
  (`stopped_2026-12-22/stop4_queue4`).

**On 2026-12-23:**

- Fourth try, fetch 11:29 CET: pending **ibm_fez 4**, ibm_kingston 0, ibm_marrakesh not visible: no run, as declared;
  neither job sent (`stopped_2026-12-23/stop5_queue4`, with its log; at home `detect_night_2026-12-23_stop5_queue4`).
  Two other starts that day stopped at the script's own checks before any fetch, with no folder and nothing sent: the
  path to psf-verify 0.1.0 not given (`psf_verify.assent` not importable), and a shell in another environment
  (qiskit 2.5.2, where the declaration says 2.6.x).
- The run's fetch 13:36 CET: pending **ibm_fez 1**, ibm_kingston 49 (`queue_pre.txt`; run).
- **Small readout job** dcls0ppkg2os73eoeeag on ibm_fez, submitted 13:36:54 CET; 2 circuits x 4 000 shots, 155
  working qubits (72 failed); charged 5 s (`pre/job/raw_counts.json`; formula 4.8 s).
- Second fetch 13:37 CET: ibm_fez 1 pending, ibm_kingston 40 (`queue_main.txt`). The main job built on the first
  fetch's record: 34 circuits x 4 000 shots (15 scan circuits and 2 readout circuits per arm), check 34 of 34 PASS,
  every working edge once per k and arm, delays off the grid 0.
- **The sites against the declaration's section 3b** (`plan_vs_expected.txt`): seed, edges, rotation, delay, r, theta,
  delay_dt, k and shots the same; the 34 circuits' sha256 the same, 34 of 34: SAME AS THE DECLARATION'S LISTS.
- **Main job** dcls199kg2os73eoeev0 on ibm_fez, submitted 13:37:56 CET; charged 39 s (formula 39.2 s, 40.0 s with the
  delays' term, 42.0 s with fez's margin; psf-os model 41.7 s).
- Home's checks: `score_pre.txt` and `score.txt` (the scorers' screen output), `pre/readout.json`, `detect/score.json`,
  `detect/score.txt`, the arms' files, `beside.txt` and `plan_vs_expected.txt` rescored the same byte for byte
  (`notes/drafts_2026-12-22e/rescore_check_commands.md`); the only file that differs on a rescore in place is each
  arm's `scan/avoid.json`, whose `source` line holds the folder's path (here the night's path at home, kept as run).
  `reproduce.py` entries `detect-night-2026-12-22-pre`, `detect-night-2026-12-22` and the four arm entries: 6 of 6
  SAME. The `.qpy` files are stored gzipped (`gzip -n`); before that, the 34 main-job circuits' sha256 were checked
  against section 3b again (34 of 34 the same).

## The words (new flags only, planted arm against clean arm; SE over sites; 2 SE)

Beside every rate, doing nothing: detection 0, false alarm 0.

| kind | rule | detection (x of n) | false alarm (x of n) | location-hit | DN-1 | DN-2 | DN-3 |
|---|---|---|---|---|---|---|---|
| coupler | reasons a or b | 2 of 7 = 0.286 (SE 0.175) | 0 of 123 = 0.000 (SE 0.006) | 1.000 (SE 0.264) | NOT SHOWN | NO FALSE ALARM SEEN | LOCATION NOT SHOWN |
| rotation | rule e, P(0 \| \|0>) < 0.90 | 11 of 11 = 1.000 (SE 0.060) | 0 of 143 = 0.000 (SE 0.005) | 1.000 (SE 0.060) | FLAGS PLANTED SITES | NO FALSE ALARM SEEN | LANDS ON PLANTED SITES |
| delay | rule e, P(1 \| \|1>) < 0.90 | 12 of 12 = 1.000 (SE 0.056) | 1 of 139 = 0.007 (SE 0.009) | 0.923 (SE 0.086) | FLAGS PLANTED SITES | NO FALSE ALARM SEEN | LANDS ON PLANTED SITES |

12 sites were planted per kind; the eligible planted sites are those not flagged in the clean arm (coupler 5 of the
12 were already flagged in arm C, rotation 1, delay 0).

The predictions (each a guess, 推測（測っていない）, as declared): DN-1 FLAGS PLANTED SITES for all three kinds: held for
the rotation and delay kinds; did not hold for the coupler kind (NOT SHOWN, detection minus false alarm 0.286, SE
0.175). DN-2 NO FALSE ALARM SEEN for the rotation and delay kinds: held for both. No prediction for the coupler kind's
DN-2 or for DN-3.

The words hold for these plants, at these strengths, at these sites, on this device and night (the declaration's
limits). The faults are planted: finding them does not show that the rules find, as well, the faults that arise on the
device by themselves.

## Beside, no word

- The clean arm's own flags: coupler 43 (planted among them 5), rotation 1 (1), delay 4 (0). The planted arm's flags:
  coupler 43, rotation 12, delay 17.
- Coupler false alarms on edges next to a planted edge: 0.
- The coupler kind read by reason a alone (NEGATIVE AT K, no ranking): detection 1 of 11 = 0.091 (SE 0.100), false
  alarm 0 of 159 = 0.000 (SE 0.004), clean-arm flags 3, planted-arm flags 4.
- The abstention rate is 0 by construction (the rules flag a site or not).
- The planted sites' readout from the small readout job (`beside.txt`): every coupler and delay site's qubits at or
  above 0.90 on both shares; of the rotation sites, qubit 113 below 0.90 (P(0 | |0>) 0.734, P(1 | |1>) 0.674), the
  rotation site already flagged in the clean arm.

## Second hand (home VS, 2026-12-23)

`second_hand/` (`night_detect.py` with the shared code, `step0_detect.py`, outputs, `SHA256SUMS`, `report_ja.md`).
Computed with its own code, without the notebook's tools; the record's scores opened only after (the run logs and this
README not opened). **All agree**: the PC folders and this record the same (221 files: the night's 162, the four
stopped tries' 53, `README.md`, `run_log.txt`; the `.qpy.gz` compared unzipped); the sites re-drawn from the device
record by seed 20261221 the same as `plan.json` and as section 3b; the 34 circuits as declared, qubit by qubit, and
their sha256 34 of 34 the same; the counts, rates and SEs of the three kinds and the beside lines (difference 0; the
readout shares at most 1.1e-16); the 9 words and the 346 NEGATIVE AT K words of both arms; the 17 lists of flagged
sites. What did not agree, as it is: d and the mean <Z> at k = 16, which the record keeps to 4 places, differ in the
last place (1e-4) on 142 of 346 values, all at a true value on a half; the two codes add in a different order, and
the rounding goes up in one and down in the other. The ranking of reason b is not touched: the cut lies well clear of
it (arm C 0.1510 and 0.1458, arm P 0.1585 and 0.1460).

The second hand's notes (beside, not declared): the delay kind's one false alarm is qubit 83, which also reads below
0.90 in the small readout job (P(0 | |0>) 0.887, P(1 | |1>) 0.896); the coupler kind's new flags are 90-91 and
133-134. The reason c in the arms' `avoid.json` was added after data were seen and is used for no word; the second
hand left it out. And, a guess not measured: the coupler false alarms may stay at 0 because reason b takes a fixed
43 edges, so a planted edge that enters the top pushes an unplanted one out.

## Limits

As declared: one device, one night, one set of sites; these rules on these plants at these strengths. The rates say
nothing about faults of other kinds or sizes, and nothing about any other flow's sensitivity.
