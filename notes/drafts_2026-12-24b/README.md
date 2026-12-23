# Drafts 2026-12-24b: the second detection night (draft declaration), its pre-check on made-up numbers, tool diffs

Workplace Claude, 2026-12-24; author The Architect. Home's instruction of 2026-12-24b; the owner's decisions of the
same morning (couplers read per edge by the arms' difference over its SE, the line set by the drift check; the two
readout kinds at three strengths, rx(0.4), rx(0.8), rx(1.2) and 5 000, 10 000, 20 000 dt; tool order hyp_common ->
edge_scan and avoid_edges -> logical circuits; unrounded d in a new `score_raw.json`, `score.json` unchanged). The
first detection night's record and words are not changed; the readings here were formed after its data. Conditions
committed before the work.

## Pass conditions

A1. `prereg/drafts-2026-12-24/detect_night2.md` in the form of `prereg/detect_night_2026-12-22.md`: question, job,
    plants with strengths and sites per strength (one choice, with its reason), the site draw (seed and rule), the
    reading and words, predictions, the pre-check, a device procedure, seconds by the formula against one night's
    limit, limits; open choices marked [OWNER].
B0. The pre-check (`notes/drafts_2026-12-24b/precheck_detect2.py`) uses made-up numbers only (a statistical model with
    every parameter written in the file; no device number), three seeds, and these scenarios, fixed now: strength 0
    (no plant); global drift of the arms' coupler d by +0.005, +0.01, +0.02; a drift sloping across the chip from 0 to
    +0.02; and the planted strengths of the draft. Lines 2, 3 and 4 SE are all read.
B1. Strength 0: the coupler false-flag rate at each line is written; at 3 SE it is at most 1 % (mean of the seeds).
B2. Drift: the coupler false-alarm rate at 2, 3, 4 SE is written for each drift; the line recommended is the smallest
    of 2, 3, 4 SE whose false-alarm rate is at most 1 % in every drift scenario up to +0.01 (the larger drifts are
    written beside); if none, 4 SE and [OWNER].
B3. Detection rises with the made-up effect: for each readout kind, the mean detection rate is non-decreasing over
    its three strengths; for couplers over the made-up effects 0.01, 0.02, 0.04, 0.08.
C1. `notes/drafts_2026-12-24/tool_fixes_after_demon.md` rewritten for way (a), each fix with the command that checks
    the other outputs do not change by a byte.
