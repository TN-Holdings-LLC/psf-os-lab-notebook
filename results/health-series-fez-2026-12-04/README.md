# Health series of ibm_fez's qubits, 2026-11-24 to 2026-12-03 (workplace Claude, 2026-12-04; author The Architect)

Home's instruction 2026-12-04i, item E-1 of the plan's "Hints from history"
(`notes/psfos_0.4_plan/next_0.4.1_and_verify0.2.md`). Read only, no part of any verdict. Only values from the
project's own circuits are read: the t = 4 |0> mirror of the arms A0, A1, A2 and, where readout circuits were sent,
the readout ruler e_q. No calibration number is read.

- Tool: `tools/health_series.py` (the commit that adds this folder), which takes the per-qubit rows from
  `tools/qubits_across.py` (read only). `run.txt` is its output line.
- Nights (`inputs.txt`): the ibm_fez nights of the Ohm rulers and the DD night, all at copy drow 4: 2026-11-24 and
  2026-11-25 (rows rebuilt from the raw counts by `tools/independent_recount.py`), 2026-11-26 and 2026-12-01 (their
  qubits.csv), 2026-12-03 (the DD night's no-DD arm, `dd/arms/nodd/qubits.csv`).
- `series.csv`: per physical qubit and night, the lowest and mean |0> mirror over the three arms, how many arms are
  below tau = 0.3, and the lowest e_q (the first two nights sent no readout circuits).
- `runs.csv`: per physical qubit, nights seen and low (any arm below tau), the longest run of consecutive low nights,
  the low runs that came back to tau or above, and those that came back within 7 days.

## What the table says (numbers only)

- 22 physical qubits at t = 4, each seen on all 5 nights.
- **101, 102 and 104 were low on all 5 nights** (11-24 to 12-03, 9 days). **103 was low on the last 4** (11-25 to
  12-03; its lowest arm read 0.450 on 11-24). None of the four came back within the records.
- The other 18 were never low; their lowest values over the nights lie between 0.346 (113 on 11-25) and 0.782.
- No qubit was low on one night only: on these records a low qubit stayed low, and no other qubit was low for a night.
- The readout ruler e_q of the four, where measured (11-26, 12-01, 12-03): 101 0.871 to 0.920, 102 0.820 to 0.847,
  103 0.974 to 0.987, 104 0.985 to 0.989. Their mirrors sit far below these (largest three-arm mean 0.217), so
  readout alone does not account for them (draft 1 of 2026-12-04 reads the same from one night; here on three).
- **The 7-day reading of psf-os's expiry rule:** no low run came back, so a list entry made on a qubit's first low
  night would have expired after 7 days while the qubit was still low (101, 102 and 104 were low 9 days on). Whether
  that matters depends on whether the scan lists the path again at once (after two jobs); this table does not test
  the scan itself.

## Limits

- Five nights, one device, one placement (copy drow 4); the nights are not daily (gaps of 1 to 5 days).
- "Low" here is any arm below tau; the declared nights' fields (OR4-2, OR5-2) have their own rules.
- The 7-day column reads a rule written for scanned paths on single qubits; it is a reading, not a test of the rule.
