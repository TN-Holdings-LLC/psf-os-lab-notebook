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

## Outcome (added after the runs)

- L1 PASS: the night list was made from run-record file names (`runs/*_mirror.json`, `runs/*_twin.json`), the
  answers folders and the declarations (`prereg/twin_2026-11-13.md`, `prereg/xxsize_2026-11-14.md`) only. 44 nights
  hold user circuits with mirrors (2 156 user circuits); one night holds twins (2026-11-13, ibm_marrakesh, 6 user
  circuits). psf-verify 0.1.1's only verdict from checks is the twin line, so the count under the drafted rule is 6
  circuits on one night (the draft's [OWNER] 2). No raw counts, scores, `twin_scores.json` or README result sections
  were opened.
- L2 PASS: on 10 made-up rows (`verdict_accuracy_skel_fake.txt`) the cells 4 / 5 / 1 / 0, the hit rate 5 / 10 (SE
  0.158), trusted wrongly 5 / 9 (SE 0.166), thrown away wrongly 0 / 1 (SE 0.433), checked by hand.
- L3 PASS: on a made-up job (`check_cost_skel_fake.txt`; 10 circuits, 3 user, 4 000 shots, 9 s charged, readout job
  5 s): checks 7 per 3 user circuits, 0.7 of all; 6.3 s allocated; the formula 13.36 s for the job and 7.532 s added by
  the checks; 12.532 s per job with the readout job, checked by hand.
