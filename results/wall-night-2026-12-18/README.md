# When resistance appears: the domain wall again, ibm_fez, 2026-12-18

Declaration: `prereg/wall_night_2026-12-18.md` (declared in 85807815; the 2026-12-17 declaration on another day), form
B. Run script: home's `run_wall_2026-12-18.sh` (`notes/drafts_2026-12-18/run_wall_repeat.sh` unchanged), with
NIGHT_MACHINE=home; OpenBLAS kernel Haswell (`versions.txt`). Log: `run_log.txt`. Words: `score.txt`,
`wall/score.json` (`wall/score_exact.json` beside); the readout job: `pre/readout.json`, `score_pre.txt`; beside:
`beside_readout.txt`, `beside.txt`.

- First fetch 11:23 CET: pending **ibm_fez 1**, ibm_kingston 2, ibm_marrakesh not visible (`queue_pre.txt`).
- **Small readout job** dcigj7sf4m3s73cddojg on ibm_fez, submitted 11:23:29 CET, DONE read 11:24:04 CET; 2 circuits x
  4 000 shots, 155 working qubits (72 failed); charged 5 s.
- Second fetch 11:24 CET: ibm_fez 1 pending (`queue_main.txt`). The wall built on the first fetch's record: chain
  84..95, CZ 44 / 66 / 88 / 132 / 132 / 198; check 6 of 6 PASS.
- **Answers** sha256 4b3bdf1de4232f50... (`answers_sha256.txt`), the value written in the declaration for the Haswell
  kernel, written before the wall was sent.
- **Wall job** dcigjnss3rfc73b9jqn0 on ibm_fez, submitted 11:24:31 CET, DONE read 11:25:09 CET; 6 circuits x 4 000
  shots; charged 9 s.
- Home's checks: `pre/readout.json`, `wall/score.json`, `wall/score_exact.json` and `score.txt` rescored the same byte
  for byte; `reproduce.py` entries `wall-night-2026-12-18-pre` and `wall-night-2026-12-18`: SAME. The `.qpy` files
  under `pre/runs/` and `wall/runs/` are stored gzipped (`gzip -n`).

## The words (WQ-1: M(XX) - M(XXZ) per step, 2 SE)

| t | d (SE) | exact | word | 2026-12-17 |
|---|---|---|---|---|
| 1 | +0.024 (0.015) | 0.000 | NO DIFFERENCE SEEN | +0.023, NO DIFFERENCE SEEN |
| 2 | +0.232 (0.017) | +0.250 | CHAINS DIFFER (+) | +0.214, CHAINS DIFFER (+) |
| 3 | +0.345 (0.020) | +0.422 | CHAINS DIFFER (+) | +0.353, CHAINS DIFFER (+) |

- Every circuit READS. The same words as on 2026-12-17.
- Beside, no word: the device d over the exact d 0.93 (t = 2) and 0.82 (t = 3); on 2026-12-17 0.86 and 0.84. Qubit 90
  of the chain read P(1 | |1>) 0.847 (0.894 on 2026-12-17).

## Second hand (home VS, 2026-12-18)

`second_hand/` (the shared code `second_hand_common.py`, `night_wall.py`, `night_avoid_repeat.py`, their outputs,
`SHA256SUMS`, `report_ja.md`; its `avoid/` part is the avoid-pays night's). Computed before the record's scores were
opened and without the chat's numbers. **All agree**: the exact values, M, d, SE, the 12 words and READS, the
readout shares (differences at most 2e-15); the answers' sha256 4b3bdf1d...; the PC folders and the records the same
(35 and 63 files). For avoid-pays: the six readout qubits below 0.9, the list of 59 edges with the same reasons, and
the declared search finds 2 of the 3 G chains, the record's stop; the same search on the 2026-12-14 record gives that
night's six chains.

## Limits

The same as the 2026-12-17 record: one chain, one device; three steps cannot tell t from sqrt(t); the readout shares
were read about a minute before the wall ran.
