# When resistance appears: a domain wall on a free (XX) and an interacting (XXZ) chain of ibm_fez, 2026-12-17

Declaration: `prereg/wall_night_2026-12-17b.md` (declared in ada96825), form B, run the same night. Run script: home's
`run_wall_2026-12-17.sh` (`notes/drafts_2026-12-16/run_wall_B.sh` unchanged); log: `run_log.txt`. Words:
`score.txt`, `wall/score.json` (`wall/score_exact.json` beside); the small readout job: `pre/readout.json`,
`score_pre.txt`; the chain's readout shares beside: `beside_readout.txt`.

- **The first try (declaration e922e274) sent nothing**: about 12:01 CET it stopped at `gpu/daily_fetch.py`, because
  the account's only instance (open-instance, plan open) no longer lists ibm_marrakesh (it lists ibm_fez and
  ibm_kingston; it read ibm_marrakesh on 2026-12-14). Log: `run_log_first_e922e274.txt`. Declaration b fixed the fetch
  only (`notes/wall_night_decl_2026-12-17/`).
- First fetch 12:05 CET: pending **ibm_fez 2**, ibm_kingston 2, ibm_marrakesh not visible (`queue_pre.txt`; at most 3:
  run). Calibration at submit 2026-12-17 11:57:06 CET.
- **Small readout job** dchs47pkg2os73eikl00 on ibm_fez, submitted 12:06:08 CET, DONE read 12:06:43 CET; 2 circuits x
  4 000 shots, 155 working qubits (72 failed); check 2 of 2 PASS (formula 4.8 s, psf-os model 5.2 s).
- Second fetch 12:06 CET: **ibm_fez 0** pending (`queue_main.txt`). The wall was built on the first fetch's record, as
  declared: chain 84..95, CZ 44 / 66 / 88 / 132 / 132 / 198; check 6 of 6 PASS.
- **Answers** sha256 4b3bdf1de4232f50... (`answers_sha256.txt`), written before the wall was sent; the same as home's
  dry build written in the declaration.
- **Wall job** dchs4okf4m3s73ccdmeg on ibm_fez, submitted 12:07:15 CET, DONE read 12:07:50 CET; 6 circuits x 4 000
  shots (formula 9.1 s, psf-os model 9.7 s).
- psf-os 0.4.1 (e617126), psf-verify 0.1.0, qiskit 2.6.2, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.49.0, numpy 2.5.5,
  Python 3.12.13 (`versions.txt`). Dynamical decoupling and twirling off. The charged seconds are not read here.
- Home reran both score lines on a copy (cloud workspace, the same versions): `pre/readout.json`, `wall/score.json`,
  `wall/score_exact.json` and `score.txt` the same byte for byte; `reproduce.py` entries `wall-night-2026-12-17-pre`
  and `wall-night-2026-12-17`: 2 of 2 SAME. The `.qpy` files under `pre/runs/` and `wall/runs/` are stored gzipped
  (`gzip -n`).

## The words (WQ-1: M(XX) - M(XXZ) per step, 2 SE)

| t | M(XX) device / exact | M(XXZ) device / exact | difference (SE) | exact | word |
|---|---|---|---|---|---|
| 1 | 0.636 / 0.500 | 0.613 / 0.500 | +0.023 (0.015) | 0.000 | NO DIFFERENCE SEEN |
| 2 | 1.076 / 1.000 | 0.862 / 0.750 | +0.214 (0.017) | +0.250 | CHAINS DIFFER (+) |
| 3 | 1.528 / 1.500 | 1.175 / 1.078 | +0.353 (0.020) | +0.422 | CHAINS DIFFER (+) |

- Beside, no word: every circuit READS (mean square error at most half the exact pattern's mean square: 0.008 / 0.833,
  0.013 / 0.833, 0.016 / 0.729, 0.019 / 0.687, 0.023 / 0.551, 0.028 / 0.577).
- Beside, no word: the made-up counts of the draft (exact x 0.9^steps) gave the same three words.

## Beside, not declared (read after the data)

- The device difference is 0.86 (t = 2) and 0.84 (t = 3) of the exact one, at up to 198 CZ on 12 qubits.
- Each device M lies above the exact M (by 0.03 to 0.14), the direction of noise toward the mixed value 3.
- The chain's readout shares (`beside_readout.txt`): at least 0.947 but for qubit 90, P(1 | |1>) 0.894 (P(0 | |0>)
  1.000). Qubit 90 read half 0 on 2026-12-11 (0.529) and 0.996 / 0.978 on 2026-12-14.
- Device-wide, 11 qubits below 0.9 tonight (3, 25, 55, 63, 81, 83, 90, 102, 148, 149, 153); on 2026-12-14 rule (e)
  marked 6 (25, 81, 83, 102, 113, 148). Five are on both; readout lows move from night to night.

## Second hand (home VS, 2026-12-17)

`second_hand/` (`report_ja.md`, `wall_second_hand.py`, `compare_with_record.py`, their outputs, the `daily_fetch.py`
diff, `SHA256SUMS`). Own state vector and own reading of the raw counts, none of `gpu/wall_night.py`,
`gpu/readout_pre.py`, `gpu/hyp_common.py`, psf-os or psf-verify (qiskit only to read the QPY files); the record's
answers and scores opened only at the end. **All agree**: the exact values to 2e-15, the device M, d, SE and the readout
shares to 0, the 12 words and the list below 0.9 the same; the circuits as sent, run on its state vector, give the exact
<Z> to 2.4e-14; the PC folder and this record the same in their 62 common files. Note from the second hand: the
subject line of d1895a02 (the words and d) was on screen when the bundle was taken in, before the calculation; the
calculation and the words follow the declaration's formulas.

## Limits

One chain, one device, one night; three steps cannot tell t from sqrt(t). The readout shares were read about a minute
before the wall ran, not during it.
