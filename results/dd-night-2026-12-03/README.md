# The DD night, 2026-12-03, ibm_fez: stopped by the queue rule, no run

Declaration: `prereg/ohm_ruler_dd_night_2026-12-03.md` (declared in f90cbed6). Run script: `run_dd_night_2026-12-03.sh`
(the workplace's draft with DECL and the folders filled in by home). Log: `run_log.txt`.

- Fetch at 2026-12-03 10:30:35 UTC (11:30 CET): pending jobs ibm_marrakesh 1, **ibm_fez 3**, ibm_kingston 14
  (`fetch_in/queue.json`).
- The declared queue rule (at most 2 pending on ibm_fez) read 3: **no run that night**, as declared
  (`queue.txt`). Nothing was built, checked or sent; no job, no seconds used.
- The pick rule was recorded only (`pick_rule.txt`); ibm_fez was fixed (`pick.txt`).
- `fetch_in/` is kept as fetched (the device records of ibm_fez and ibm_marrakesh, read by nothing).

No prediction of the declaration is read; none held or failed. The declaration is not edited (prereg rule: never after
the push). A later night needs its own dated declaration.
