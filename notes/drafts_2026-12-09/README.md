# Drafts of 2026-12-09 (workplace)

- `procedure_dry_workplace.txt`: rule 6 (`tools/procedure_dry.py`) on `prereg/drafts-2026-12-08b/edge_scan_repeat_per_device.md`
  with the recorded fetch_in of the edge scan of 2026-12-07: 16 lines, PASS 8, FAIL 0, SKIPPED 8 (the same lines as the
  original draft, `notes/drafts_2026-12-08c/procedure_dry_workplace.txt`).
- The template `tools/run_declared_night.sh` was tried on a clone of this notebook at 4d660f04 with that fetch_in
  (dry run, qiskit 2.5.2): queue.txt, build.txt and check.txt byte-equal to the night's; the 15 circuits byte-equal.
  With psf-os at the tag v0.3.3 (a45c54a) in place of e652257: the same.
