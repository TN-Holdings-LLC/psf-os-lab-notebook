# psf-os 0.4.2 (branch, not released) against the notebook (workplace, 2026-12-17)

Home's instruction of 2026-12-17, item 1; the order of checks is `notes/psfos_0.4.2_plan/README.md`, "The order of
checks on the records". psf-os 0.4.2 is the branch `work-0.4.2` of psf-os (from e617126 = 0.4.1); it is **not
released** and nothing declared names it. The nights wall (form B), twirl, G and Q, echo and demon run on 0.4.1
(plan F). No record, declaration or declared tool is changed; this folder only reads.

The pass conditions below were written and committed **before** any check was run. They are not moved afterwards; a
harness fix, if one is needed, is reported here as such.

## Pass conditions

- **C1, psf-os's own tests.** The whole suite at 0.4.1 (e617126) and at the 0.4.2 branch passes (skips allowed when
  they are the same at both). The 0.4.2 branch adds 28 tests (delays in control flow 11, limit 4, R5 by MPS 5,
  keys / cost 4, readout 4) and changes the expected message of one (`test_m6_sentinel.py`: the refusal at 60 s now
  names the formula and the margin).
- **C2, the records re-score.** `reproduce.py --psf-os <0.4.2>`: all 114 entries SAME; `--gate-hash` on its 4 rebuilt
  results: 4 of 4 GATES SAME.
- **C3, the prototypes' lists.** Over every recorded job that `proto/delays-time/compare_records.py` reads:
  - C3a: 0.4.2's `psf_os.job.delay_record` equals the prototype's `delays_cf.delay_record(..., "max")` on every job
    (no recorded job holds a delay inside a control-flow block, so it also equals 0.4.1's);
  - C3b: 0.4.2's `psf_os.cost.seconds_formula` equals `time_model.seconds(..., "formula")` within 1e-9 s on every job;
  - C3c: with the notebook's `proto/delays-time/margins.json`, for limits 60, 120 and 160 s the jobs that 0.4.2's
    `limit_seconds` refuses (tested > limit) are the jobs the prototype refuses (`margin_device.py`: formula +
    margin(device) > limit) -- the same sets;
  - C3d (beside, not a condition): the same with psf-os's built-in margins (no file). These differ from the file only
    for a job whose manifest names no device ("unnamed": 1 s in the file, 11 s built in, the owner's rule for a device
    with no record); every difference is listed.
- **C4, the next nights' try-builds.** Each build below is run twice on the same device record, once with psf-os
  0.4.1 (e617126) first on the path and once with the 0.4.2 branch: the readout job of form B
  (`gpu/readout_pre.py build`), the wall (`gpu/wall_night.py build`, as in `notes/drafts_2026-12-16/run_wall_B.sh`),
  the twirl night (`gpu/twirl_arrow.py build`, as in `notes/drafts_2026-12-17/run_twirl_arrow.sh`) and the G and Q
  night (`gpu/qubit_first.py build`, as in `notes/drafts_2026-12-17/run_qubit_first.sh`). Pass: every build runs at
  both, and for each the gate hash of `circuits.qpy` (`psf_verify.assent.circuits_hash`, the same function at both)
  and the circuit count are equal. Differences in the manifests are listed (expected: 0.4.2's `limit` key and
  `psf_os` version; anything else is listed as found).

## Files

| file | what |
|---|---|
| `check_042.py` | C3 and C4 (C1 and C2 are psf-os's pytest and `reproduce.py`, run as they are) |
