# Detection night draft tried on the echo night's record (2026-12-22)

Workplace Claude, 2026-12-22; author The Architect. Home's handover of 2026-12-22, item 2-3. The draft
(`prereg/drafts-2026-12-21/detect_night.md`, as of c38bf347), the tool and the run script are not changed.

## Run (OPENBLAS_CORETYPE=Haswell, psf-os 0.4.1 at e617126, qiskit 2.6.2)

- Rule 6 on `results/echo-night-2026-12-21/fetch_in` (the first fetch): 13 lines, PASS 7, FAIL 0, SKIPPED 6, NOT
  REACHED 0 (`procedure_dry_detect_echo-record.txt`).
- Try-build: `detect_night check` 34 of 34 PASS; every working edge once per k and arm; no delay off the grid;
  39.2 s by the formula, 40.0 s with the delays' term, 42.0 s with fez's margin.
- The run script's dry run on the same record (`notes/drafts_2026-12-21c/run_detect.sh`): kernel Haswell; readout job
  and main job checks ALL PASS; stopped before sending; the notebook back on its branch.

## The plan against the 2026-12-20 record

- The plan is the same: the 12 coupler edges, the 12 rotation qubits and the 12 delay qubits are identical to
  `notes/drafts_2026-12-21/sim/build_default_plan.json`.
- So are the 34 circuits: every circuit's sha256 equals that of the 2026-12-21c build on the 2026-12-20 record.
- Why: between the two records the device's couplers, failed qubits ([72]), failed couplers ([32, 33], [71, 72],
  [72, 73]) and CZ lengths did not change, and the sites depend only on these and the seed.

## Points for the owner before declaring [OWNER]

1. The sites are drawn on the night from the night's device record. If a failed qubit or coupler changes on that
   night, the sites change too (the seed stays). Should the declaration fix the sites now (the plan above, written
   into the declaration), with a stated rule for a site that is failed on the night (for example: drop it, no
   replacement)? Then the answer key is in the declaration itself, not only in the night's plan.json.
2. Nothing else found to fix.
