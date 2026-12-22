# Drafts 2026-12-22l: does the check's verdict come true, and what do the checks cost (drafts, no record data)

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22l, on the owner's direction of the
same afternoon (show in numbers whether the verdict "can this result be trusted" comes true, and what checking costs;
the comparison is against doing nothing, not against Qiskit; no device time). **No record's main numbers are read
today**: the nights were listed from run-record file names and declarations only, and both skeletons are tried on
made-up numbers only. Committed before the skeletons are written.

## Pass conditions (for today's work only)

L1. The night list for item 1 is made by a rule stated in `prereg/drafts-2026-12-22l/verdict_accuracy.md` from file
    names (`runs/*_twin.json`, `*_mirror.json`, the answers folder) and declarations alone; no `raw_counts.json`,
    `score*`, `twin_scores.json` or README result section is opened for it.
L2. `verdict_accuracy_skel.py` on made-up cards (never a result) gives the four cells, the hit rate and the two miss
    rates with their SEs, and the numbers can be checked by hand on a 10-row case.
L3. `check_cost_skel.py` on a made-up manifest and raw counts (never a result) gives the check circuits' share of
    circuits and of seconds, and the added seconds per job by the formula, and the readout job counted whole; the
    numbers can be checked by hand.
