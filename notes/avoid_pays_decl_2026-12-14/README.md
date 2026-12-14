# Declaring avoid-pays, home, 2026-12-14

- `prereg/avoid_pays_2026-12-14.md` is the workplace draft `prereg/drafts-2026-12-14/avoid_pays.md` (kept) with the
  date, the owner's 2026-12-14 01:03 CET decision (W counted by a, b, c; run tonight) and the rule 6 line written in.
- Rule 6 (`tools/procedure_dry.py`) learned the second fetch: the recorded device folder is copied under the folder
  each daily_fetch line names (OUT/fetch_in, OUT/fetch_in_main), and `--put REL=FILE` places a stand-in for what a
  skipped score line writes. With one fetch line and no --put it runs as before (its tests pass).
- `standin_avoid_edges_e.json`: the list with rule (e) from the 2026-12-11 size night's readout pairs (32 qubits
  judged; only 90 low). A stand-in for the small readout job, used only by rule 6 and the try-build; never a result.
- `procedure_dry_home.txt`: rule 6 with the stand-in: PASS 7, FAIL 0, SKIPPED 7. `procedure_dry_home_no_standin.txt`:
  without it the build line stops (the list a skipped score line would write is missing), as expected.
- `try_build_home.txt`: the main job on the 2026-12-12 record, qiskit 2.5.2: the same chains and model D (+0.083) as
  the workplace's try-build; 18 of 18 PASS.
