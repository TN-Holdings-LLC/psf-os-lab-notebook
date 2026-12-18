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
- The second hand has not yet read this record (the commit subject carries no word).

## Limits

The same as the 2026-12-17 record: one chain, one device; three steps cannot tell t from sqrt(t); the readout shares
were read about a minute before the wall ran.
