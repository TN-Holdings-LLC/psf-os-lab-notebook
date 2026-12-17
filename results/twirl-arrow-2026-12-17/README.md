# Question 3's mirrors with and without twirling, alternating in one job, on ibm_fez, 2026-12-17

Declaration: `prereg/twirl_arrow_2026-12-17.md` (declared in e7c78eba), form B, run the same day. Run script: home's
`run_twirl_2026-12-17.sh` (`notes/drafts_2026-12-17/run_twirl_arrow.sh` unchanged); log: `run_log.txt`. Words:
`score.txt`, `twirl/score.json` (`twirl/score_exact.json` beside); the small readout job: `pre/readout.json`,
`score_pre.txt`; the places' readout shares are printed beside in `score.txt`.

- First fetch 12:26 CET: pending **ibm_fez 0**, ibm_kingston 0, ibm_marrakesh not visible (`queue_pre.txt`; at most 3:
  run). Calibration at submit 2026-12-17 11:57:06 CET (the same as the wall night's).
- **Small readout job** dchsdukf4m3s73cce6qg on ibm_fez, submitted 12:26:49 CET, DONE read 12:27:26 CET; 2 circuits x
  4 000 shots, 155 working qubits (72 failed); check 2 of 2 PASS (formula 4.8 s, psf-os model 5.2 s).
- Second fetch 12:27 CET: **ibm_fez 1** pending (`queue_main.txt`). The main job was built on the first fetch's record,
  as declared: places A and B as recorded on 2026-12-09; check 128 of 128 PASS; twirled circuits 72 dt shorter.
- **Main job** dchseukf4m3s73cce84g on ibm_fez, submitted 12:28:57 CET, DONE read 12:29:36 CET; 128 circuits x 500
  shots, K = 16, seed 20261217 (formula 19.8 s, psf-os model 24.9 s).
- psf-os 0.4.1 (e617126), psf-verify 0.1.0, qiskit 2.6.2, qiskit-ibm-runtime 0.49.0 (`versions.txt`). Dynamical
  decoupling off; the runtime's twirling off (the twirls are in the circuits). The charged seconds are not read here.
- Home reran both score lines on a copy: `pre/readout.json`, `twirl/score.json`, `twirl/score_exact.json` and
  `score.txt` the same byte for byte; `reproduce.py` entries `twirl-arrow-2026-12-17-pre` and `twirl-arrow-2026-12-17`:
  2 of 2 SAME. The `.qpy` files under `pre/runs/`, `twirl/runs/` and `twirl/job/circuits.qpy` are stored gzipped
  (`gzip -n`).

## The words (D = P_F(all 0) - P_B(all 0), mean over the 16 blocks, SE = spread / sqrt(16))

| place | D plain (SE) | D twirled (SE) | twirled - plain (SE) | TW-1 | TW-2 |
|---|---|---|---|---|---|
| A | -0.0876 (0.0086) | +0.0055 (0.0105) | +0.0931 (0.0136) | PLAIN D NEGATIVE | TWIRL SHRINKS D TO NEAR 0 |
| B | -0.2005 (0.0073) | -0.0347 (0.0123) | +0.1658 (0.0143) | PLAIN D NEGATIVE | TWIRL SHRINKS D, NOT TO 0 |

- Beside, no word: plain P_F / P_B 0.4158 / 0.5034 (A), 0.3427 / 0.5433 (B); twirled 0.4064 / 0.4009 (A),
  0.3990 / 0.4338 (B). The words differ between A and B in TW-2.

## Beside, not declared (read after the data)

- The plain D at s = 2 on 2026-12-09 was -0.099 (A) and -0.199 (B); tonight -0.088 and -0.200, on another day.
- The share of the plain D taken away by twirling: about 1.06 at A (the twirled D is +0.006) and 0.83 at B (-0.035 is
  left, about 2.8 of its SE). The CZ-wise computation in the declaration put the share at about 0.96 (turn 0.05) and
  0.92 (turn 0.1); its exact twirled D is -0.003 and -0.009.
- Twirling also lowered the mean return: P_B fell from 0.503 to 0.401 at A and from 0.543 to 0.434 at B, while P_F
  moved by -0.009 (A) and +0.056 (B).
- Readout shares (beside only): on A, qubit 55 P(1 | |1>) 0.835 (0.839 at the wall night an hour before); on B, none
  below 0.90 (qubit 113, marked by rule (e) on 2026-12-14, read 0.921 / 0.915).

## Second hand (home VS, 2026-12-17)

`second_hand/` (`report_ja.md`, `twirl_second_hand.py`, `compare_with_record.py`, their outputs, `SHA256SUMS`). Own
state vector and own reading of the raw counts, none of `gpu/twirl_arrow.py`, `gpu/arrow_night.py`,
`gpu/readout_pre.py`, `gpu/hyp_common.py`, `gpu/newq_common.py`, psf-os or psf-verify; the record's scores opened
only at the end, and no result seen before (the commit subject carried none). **All agree**: D, SE, the 16 block values
and the readout shares to 0, the SE of the difference to 2e-18, the words and the list below 0.9 the same. The 128
circuits as sent return P(all 0) = 1, carry 88 CZ each, act as their plain circuits from |0...0> and three random
product states, and carry the same Paulis in F and B; the PC folder and this record the same in their 302 common files.

## Limits

One evolution, one depth, one device, one day. The twirled circuits are 72 dt shorter. A word on the twirl says how D
moved with twirling on these circuits; it does not name the device's error, and TW-2 cannot say which coherent error
was removed or what is left at B.
