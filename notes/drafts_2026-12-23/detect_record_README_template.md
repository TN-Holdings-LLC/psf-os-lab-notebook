# Where the rules find planted faults: the detection night on ibm_fez, declared 2026-12-22, run ___

<!-- Template (workplace Claude, 2026-12-22e; changed 2026-12-23 for the three stops of 2026-12-22; author The
     Architect), in the form of results/echo-night-2026-12-21/README.md. Fill every ___ from the night's files; delete
     the lines that do not apply, and this comment. Times in CET. The three stops of 2026-12-22 are written below from
     home's handover of 2026-12-23; check each against its folder's log before the record is committed. -->

Declaration: `prereg/detect_night_2026-12-22.md` (declared in 93df389c), form B. Run script: home's `run_detect.sh`
(`notes/drafts_2026-12-22/run_detect.sh` unchanged), NIGHT_MACHINE=home, OpenBLAS kernel Haswell (`versions.txt`).
Log: `run_log.txt`. Words: `detect/score.txt`, `detect/score.json` (the run's `score.txt` is the scorer's screen
output); the arms: `detect/arm_C/`, `detect/arm_P/` (each `scan/` and `readout/`); the readout job: `pre/readout.json`,
`score_pre.txt`; beside: `beside.txt`, `plan_vs_expected.txt`.

**Tries that stopped at the queue on 2026-12-22, as declared** (`stopped_2026-12-22/`, each with its log; the
folders were `detect_night_2026-12-22_stop2_queue78`, `_stop3_queue4`, `_stop4_queue4` at home):

- First try, 12:38 CET: the first fetch read **ibm_fez 0** pending, so the small readout job was built, checked and
  sent: **dcl62je3bgfs73dramlg**, charged about 5 s (___ s in its `raw_counts.json`). The second fetch read
  **ibm_fez 78** pending: the main job not sent, as declared (`stopped_2026-12-22/stop2_queue78`).
  **This readout job is kept as the record of a stopped try and is used for no score, no word and no beside line of
  this night**: the night's readout job is the one sent on the run below, before its own main job (form B).
- Second try, 14:54 CET: the first fetch read **ibm_fez 4** pending: no run, as declared; neither job sent
  (`stopped_2026-12-22/stop3_queue4`).
- Third try, 15:16 CET: the first fetch read **ibm_fez 4** pending: no run, as declared; neither job sent
  (`stopped_2026-12-22/stop4_queue4`).

<!-- If a try on the run's own day stopped at the queue, one line per try, as the echo night: -->
- First try, fetch ___ CET: pending **ibm_fez ___**, ibm_kingston ___, ibm_marrakesh ___; at most 3: no run, as
  declared; neither job sent (`stopped____/fetch1_stop_fez___`, with its log).
<!-- If the second fetch stopped after the readout job: -->
- Try ___: the small readout job ___ was sent and charged ___ s; the second fetch read ibm_fez ___ pending; the main
  job not sent, as declared (`stopped____/fetch2_stop_fez___`, with its log).
- The run's fetch ___ CET: pending **ibm_fez ___**, ibm_kingston ___ (`queue_pre.txt`; run).
- **Small readout job** ___ on ibm_fez, submitted ___ CET; 2 circuits x 4 000 shots, ___ working qubits (___ failed);
  charged ___ s (`pre/job/raw_counts.json`).
- Second fetch ___ CET: ibm_fez ___ pending (`queue_main.txt`). The main job built on the first fetch's record: 34
  circuits x 4 000 shots, check 34 of 34 PASS.
- **The sites against the declaration's section 3b** (`plan_vs_expected.txt`): ___ (SAME AS THE DECLARATION'S LISTS /
  DIFFERENT: ___; the night's draw holds, as declared).
- **Main job** ___ on ibm_fez, submitted ___ CET; charged ___ s (formula 40.0 s with the delays' term).
- Home's checks: `pre/readout.json`, `score_pre.txt`, `detect/score.json`, `detect/score.txt`, the arms' files,
  `beside.txt` and `plan_vs_expected.txt` rescored the same byte for byte (`notes/drafts_2026-12-22e/
  rescore_check_commands.md`); `reproduce.py` entries `detect-night-2026-12-22-pre`, `detect-night-2026-12-22` and the
  four arm entries: ___ of 6 SAME.

## The words (new flags only, planted arm against clean arm; SE over sites; 2 SE)

Beside every rate, doing nothing: detection 0, false alarm 0.

| kind | rule | detection (x of n) | false alarm (x of n) | location-hit | DN-1 | DN-2 | DN-3 |
|---|---|---|---|---|---|---|---|
| coupler | reasons a or b | ___ of ___ = ___ (SE ___) | ___ of ___ = ___ (SE ___) | ___ (SE ___) | ___ | ___ | ___ |
| rotation | rule e, P(0 \| \|0>) < 0.90 | ___ | ___ | ___ | ___ | ___ | ___ |
| delay | rule e, P(1 \| \|1>) < 0.90 | ___ | ___ | ___ | ___ | ___ | ___ |

The predictions (each a guess, 推測（測っていない）, as declared): DN-1 FLAGS PLANTED SITES for all three kinds: ___
(held / did not hold, per kind); DN-2 NO FALSE ALARM SEEN for the rotation and delay kinds: ___; no prediction for the
coupler kind's DN-2 or for DN-3.

The words hold for these plants, at these strengths, at these sites, on this device and night (the declaration's
limits). The faults are planted: finding them does not show that the rules find, as well, the faults that arise on the
device by themselves.

## Beside, no word

- The clean arm's own flags: coupler ___ (planted among them ___), rotation ___ (___), delay ___ (___).
- Coupler false alarms on edges next to a planted edge: ___.
- The coupler kind read by reason a alone (NEGATIVE AT K, no ranking): detection ___ of ___, false alarm ___ of ___,
  clean-arm flags ___, planted-arm flags ___.
- The abstention rate is 0 by construction (the rules flag a site or not).
- The planted sites' readout from the small readout job (`beside.txt`): ___.

## Second hand (home VS, ___)

`second_hand/` (the VS's own code, outputs, `SHA256SUMS`, `report_ja.md`). Computed with its own code, without the
notebook's tools; the record's scores opened only after. ___ (All agree: the PC folder and this record the same (___
files); the sites re-drawn from the device record by seed 20261221 ___ (the same as `plan.json` / as section 3b); the 34
circuits as declared; d, the reasons a and b, the readout shares, the flags, the rates, SEs and words ___; differences
at most ___ / or: what did not agree, as it is).

## Limits

As declared: one device, one night, one set of sites; these rules on these plants at these strengths. The rates say
nothing about faults of other kinds or sizes, and nothing about any other flow's sensitivity.
