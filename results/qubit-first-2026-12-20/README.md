# Does avoiding only the qubits low over several nights keep as much as avoiding the listed edges? ibm_fez, 2026-12-20

Declaration: `prereg/qubit_first_2026-12-20.md` (declared in 6e2a8220), form B. Run script: home's
`run_qubit_first_2026-12-20.sh` (`notes/drafts_2026-12-20/run_qubit_first.sh` unchanged), NIGHT_MACHINE=home,
OpenBLAS kernel Haswell (`versions.txt`). Log: `run_log.txt`. Words: `score.txt`, `qf/score.json`
(`qf/score_exact.json` beside); the readout job: `pre/readout.json`, `score_pre.txt`.

- First fetch 11:01 CET: pending **ibm_fez 1**, ibm_kingston 0, ibm_marrakesh not visible (`queue_pre.txt`).
- **Small readout job** dcjqfd9kg2os73elefo0 on ibm_fez, submitted 11:02 CET; 2 circuits x 4 000 shots, 155 working
  qubits (72 failed); charged 5 s (`pre/job/raw_counts.json`).
- Second fetch 11:03 CET: ibm_fez 1 pending (`queue_main.txt`). The main job built on the first fetch's record: G
  chains 50.., 64.., 97.., Q chains 0.., 12.., 16.. as in the declaration; check 18 of 18 PASS.
- **Main job** dcjqg0cs3rfc73bbe3vg on ibm_fez, submitted 11:03:45 CET; 18 circuits x 4 000 shots; charged 21 s.
- Home's checks: `pre/readout.json`, `qf/score.json`, `qf/score_exact.json` and `score.txt` rescored the same byte for
  byte; `reproduce.py` entries `qubit-first-2026-12-20-pre` and `qubit-first-2026-12-20`: 2 of 2 SAME. The `.qpy`
  files under `pre/runs/` and `qf/runs/` are stored gzipped (`gzip -n`).
- The second hand has not yet read this record (the commit subject carries no word).

## Limits

As declared: three chains per arm, one device, one night; the Q list holds four qubits from three nights; G and Q
chains sit in different parts of the device.
