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

## Results (run after the conditions above were committed)

| condition | result | file |
|---|---|---|
| C1 psf-os's tests | 0.4.1: 426 passed, 3 skipped; one skip was the notebook comparison, skipped because that run had no `PSF_OS_NOTEBOOK`; run again with it, it passes. 0.4.2: 455 passed, 2 skipped. In the same environment the 2 skips are the same at both (quimb not installed). 28 tests added. **PASS** | `c1_tests_2026-12-17.txt` |
| C2 re-scoring | 114 of 114 SAME; gate hash 4 of 4 GATES SAME. **PASS** | `c2_reproduce_2026-12-17.txt`, `c2_gate_hash_2026-12-17.txt` |
| C3a delays | 126 of 126 jobs the same as the prototype's "max". **PASS** | `c3_2026-12-17.txt` |
| C3b formula | 126 of 126 within 1e-9 s. **PASS** | `c3_2026-12-17.txt` |
| C3c refusals with margins.json | 120 s and 160 s: the same sets. **60 s: NOT PASS**, one job: `results/device-d5a-2026-10-28/job_A`, whose manifest names no device. 0.4.2 gives a device with no name the file's "no record" margin, 11 s (tested 65.25 s: refused); the prototype calls it "unnamed" and uses the file's own 1 s for that key (55.25 s: let through). For the owner: keep 11 s for a job without a device name (the stricter side, the owner's rule for a device with no record), or look up "unnamed". Every job built from now on carries the device's name, so no coming night is affected. | `c3_2026-12-17.txt` |
| C3d (beside) built-in margins | no difference from margins.json at 60, 120 and 160 s | `c3_2026-12-17.txt` |
| C4 try-builds | the readout job, wall, twirl, G and Q: the same gate hashes and circuit counts at 0.4.1 and 0.4.2. **PASS**. Manifest differences: `limit` (new in 0.4.2), `psf_os_build` version and `written` time only | `c4_2026-12-17.txt` |

Harness fix (reported as such): C4's first run looked for `circuits.qpy` in `OUT/<name>/` while the builders write
`OUT/<name>/job/`; it found nothing and printed FAIL for all four. The path was corrected and C4 run again; the
conditions were not changed.
