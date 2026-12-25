# Drafts 2026-12-25b: fez addendum, kingston declaration, the second detection night with delays in both readouts

Workplace Claude, 2026-12-25; author The Architect. Home's instruction of 2026-12-25b (the owner's decisions of the
morning: all four workplace [OWNER] points as home recommended). Declared files and records are not changed. These
conditions are committed before any of the work below.

## Pass conditions

A1. `prereg/drafts-2026-12-25b/verdict_accuracy_addendum.md` (a separate file; the fez declaration's text unchanged):
    a night of the readout job and the batch only may carry a batch, counted in the same 30; written after batch 1's
    numbers were seen, with the reason, and that the decision does not depend on them; the design unchanged; a device
    procedure block.
A2. A run script for such a night (`notes/drafts_2026-12-25b/run_vt_fez.sh`) from the demon night's script (the readout
    job and the third-job block, the queue rule at most 3 pending before each job).
A3. Rule 6 on the addendum with the 2026-12-24 record: no line FAIL; the run script's dry run on the same record
    stops before sending with both jobs built and checked; the night's seconds by the formula written.
B1. The kingston draft with its three [OWNER] marks replaced by "decided 2026-12-25" (N = 30, kingston-only nights,
    declared now); `same_as_fez.py` ALL SAME.
B2. A run script for a kingston night (`notes/drafts_2026-12-25b/run_vt_kingston.sh`), DEV=ibm_kingston, the same
    queue rule on kingston.
B3. Rule 6 on the kingston draft with the 2026-12-24 record: no line FAIL; the script's dry run stops before sending
    with both jobs built and checked; seconds written.
C1. `gpu/detect_night2.py` and the draft's section 3: readout0 carries the same per-qubit delays as readout1 (before
    the rx, idle in |0>), as on the first night; the [OWNER] mark of section 3b replaced by "decided 2026-12-25".
C2. D1 again: build and check on the 2026-12-24 record ALL PASS, the check now holding readout0's delays.
C3. D2 again on made-up counts: the same flags as this morning's (couplers 12 of 12, 0 false; rx(0.4) 0 of 8, rx(0.8)
    and rx(1.2) 8 of 8; delays 8 of 8 at each strength).
C4. Section 3b and `detect_night2_expected.json` remade (sites unchanged, new sha256), `compare_detect_plan.py` SAME;
    rule 6 on the draft with the 2026-12-24 record: no line FAIL; the seconds again.
C5. A run script for the second detection night (`notes/drafts_2026-12-25b/run_detect2.sh`, from the first night's
    with the tool's name and the expected file changed) and its dry run on the 2026-12-24 record stopping before
    sending; a README of what home does tonight, VPN ON and OFF apart.
