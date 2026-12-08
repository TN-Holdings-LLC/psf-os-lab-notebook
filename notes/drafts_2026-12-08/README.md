# The wall, echo and demon drafts re-placed after the 12-07 edge scan (workplace, 2026-12-08)

Home's instruction of 2026-12-08, item 2. The owner's decisions of 2026-12-07 are kept (echo adds pi/2 and pi; the
demon uses one classical register, rightmost character c[0]; the wall goes to depth 3). Placement uses
`results/edge-scan-2026-12-07/avoid_edges.json` (`tools/avoid_edges.py`; reasons a, b and c, where c was added after
the data, for placement only).

- `try_build.txt`: the list made again (same bytes), build and check of each draft on the 2026-12-07 fez record,
  dry runs of score on each tool's made-up counts (never a result), planted faults.
- `plant_faults.py`: the planted faults (a CZ removed, an extra x, a CZ pair on an avoided edge).
- `procedure_dry_workplace.txt`: rule 6 on each draft's device procedure.

| draft | placement (2026-12-07 fez record) | circuits x shots | seconds by the formula (with the delays' term) |
|---|---|---|---|
| wall | chain 83..94 | 6 x 4 000 | 9.1 (9.1) |
| echo | chain 83..94 | 50 x 2 000 | 29.5 (29.5) |
| demon | B, A, C = 1, 2, 3 | 8 x 4 000 | 11.2 (11.2; the mid-circuit measurement's time not in the formula) |

Run order proposed by home: wall, then echo, then demon (guess, not measured: from the most established to the newest).
