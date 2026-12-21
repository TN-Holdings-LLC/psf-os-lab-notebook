# Where running backwards stops returning: a Loschmidt echo on chain 84..95 of ibm_fez, 2026-12-21

Declaration: `prereg/echo_night_2026-12-21.md` (declared in 5418eae5), form B. Run script: home's `run_echo.sh`
(`notes/drafts_2026-12-21c/run_echo.sh` unchanged), NIGHT_MACHINE=home, OpenBLAS kernel Haswell (`versions.txt`).
Log: `run_log.txt`. Words: `echo/score.txt`, `echo/score.json` (the run's `score.txt` holds only the first 10 lines the
scorer prints); the readout job: `pre/readout.json`, `score_pre.txt`; beside: `beside.txt`.

- First try, fetch 12:25 CET: pending **ibm_fez 5**, ibm_kingston 0, ibm_marrakesh not visible; at most 3: no run, as
  declared; neither job sent (`stopped_2026-12-21/fetch1_stop_fez5`, with its log).
- Second try, fetch 12:46 CET: pending **ibm_fez 0**, ibm_kingston 10 (`queue_pre.txt`; run).
- **Small readout job** dckh394f4m3s73cg6ntg on ibm_fez, submitted 12:46:43 CET; 2 circuits x 4 000 shots, 155 working
  qubits (72 failed); charged 5 s (`pre/job/raw_counts.json`).
- Second fetch 12:47 CET: ibm_fez 1 pending (`queue_main.txt`). The main job built on the first fetch's record: chain
  84..95, 50 circuits x 2 000 shots, check 50 of 50 PASS; `answers.sha256` 07d71e5c..., the same as at the declaration.
- **Main job** dckh3pm3bgfs73dqd6i0 on ibm_fez, submitted 12:47:50 CET; charged 29 s (formula 29.5 s).
- Home's checks: `pre/readout.json`, `pre/score.txt`, `echo/score.json`, `echo/score.txt` and `beside.txt` rescored the
  same byte for byte; `reproduce.py` entries `echo-night-2026-12-21-pre` and `echo-night-2026-12-21`: 2 of 2 SAME. The
  `.qpy` files under `pre/runs/` and `echo/runs/` are stored gzipped (`gzip -n`).

## The words (R against R_exact, 2 SE)

48 readings (2 depths x 2 axes x 2 places x 6 steps): **FOLLOWS THE EXACT 41, ABOVE THE EXACT 7, BELOW THE EXACT 0.**
All 24 readings with the insertion at the chain's end: FOLLOWS THE EXACT. The 7 ABOVE THE EXACT, all with the insertion
in the middle:

| depth | axis | eps / pi | R (SE) | R_exact |
|---|---|---|---|---|
| 1 | rx | 1 | 0.1046 (0.0079) | 0.0859 |
| 1 | rz | 1 | 0.0127 (0.0028) | 0.0050 |
| 1 | rz | 1/16 | 1.0311 (0.0163) | 0.9904 |
| 1 | rz | 1/2 | 0.5403 (0.0154) | 0.5025 |
| 1 | rz | 1/4 | 0.8935 (0.0166) | 0.8543 |
| 3 | rx | 1 | 0.0521 (0.0061) | 0.0364 |
| 3 | rz | 1 | 0.0139 (0.0032) | 0.0014 |

The words hold for chain 84..95 on this night only (the declaration's limit).

## Beside, no word

- The chain's readout from the small readout job (`beside.txt`): every chain qubit's smaller share at or above 0.90;
  the lowest qubit 87, P(1 | |1>) 0.905 (0.856 on the 2026-12-20 record).
- The per-qubit <Z> changes inside and outside the light cone are in `echo/score.json` (`dz_inside`, `dz_outside`).

## Second hand (home VS, 2026-12-21)

`second_hand/` (`night_echo.py` with the shared code, outputs, `SHA256SUMS`, `report_ja.md`). Computed with its own
code; the record's answers and scores opened only after. **All agree**: the PC folder and this record the same (148
files; the stopped try's 8); the 50 circuits as declared (CZ 22 at t = 1, 66 at t = 3); the exact P(all 0) of the 50
circuits and the 600 <Z> (differences at most 2.1e-15); R of the 48 readings (difference 0) and their SEs (at most
3.5e-18); the 48 words (FOLLOWS 41, ABOVE 7, BELOW 0); the light-cone <Z> changes (at most 1.1e-15); the readout of 155
qubits (difference 0; below 0.9: 1, 65, 83, 102, 113, 148). The middle insertion is on qubit 90.

The second hand's two notes for reading the words (beside, not declared): the 24 readings of one depth share one eps = 0
circuit as their denominator, so the 7 ABOVE are not independent (the 24 end readings share the same denominators and
all read FOLLOWS); and, a guess not measured, at eps = pi, where the exact P(all 0) is near 0, readout errors reading 1
as 0 alone raise the device's P(all 0), which may weigh on the 4 ABOVE at eps = pi.

## Limits

As declared: one chain, one device, one night; the light-cone count (2 t) is the brickwork's own bound, not the device's.
