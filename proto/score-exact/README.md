# Prototype: scores that give their words again from the score file alone (no device)

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d, item 3 (the workplace's point 3
of 2026-12-16). **Prototype, not adopted.** No record and no declared tool changes; `gpu/edge_scan.py` is read, not
changed. The owner's decision 4 of 2026-12-14 (rounding and keys as now) stands: the prototype only adds a file.

The gap: `gpu/edge_scan.py score` decides each edge's word with the unrounded d and SE (FALLS WITH CZ when d > 2 SE)
but writes d and SE rounded to 4 places into `score.json`, and ranks the rows by the rounded d. Near the 2 SE line the
word cannot be given again from `score.json` alone. Other scorers that write rounded values are listed in section 3.

`edge_scan_exact.py` reads a scored edge-scan folder (its runs and counts) and writes `score_exact.json` beside
`score.json` (never over it): per edge the same rounded fields as `score.json`, and `d_exact`, `se_exact`,
`two_se_exact`, `word` and `word_rule`. `check` compares it with the recorded `score.json`.

## Pass conditions (fixed before the comparison)

On the three edge-scan nights in `reproduce.py` (`results/edge-scan-2026-12-07/edges`,
`results/edge-repeat-K-2026-12-09/edges_kingston`, `results/edge-repeat-F-2026-12-12/edges`), read in a scratch copy:

- **X1** every edge's rounded d, SE, mean <Z> at K, NEGATIVE AT K and word equal the recorded `score.json`, and the
  rows come in the recorded order (ranked by the rounded d, as `edge_scan.py`).
- **X2** the word given again from `d_exact` and `se_exact` equals the recorded word on every edge. Listed, no
  condition: the edges where the word given again from the rounded d and SE differs.
- **X3** listed: every pair of rows whose order changes when ranked by `d_exact` instead of the rounded d, and whether
  the top quarter by d (43 edges on the 2026-12-07 scan, the avoided list's reason b) changes. Each change must come
  from equal rounded d; one that does not stops the item.
- **X4** `reproduce.py` gives all 114 entries SAME (the prototype changes no tool, so this checks that nothing else
  moved).
- **X5** tests: a made-up edge at the 2 SE line (d 0.02004, SE 0.01001: FALLS WITH CZ by the unrounded values, NO FALL
  SEEN from the rounded 0.0200 and 0.0100) gives its word again from `score_exact.json`; a folder missing one edge's
  counts stops with an error.
If X1, X2, X4 or X5 fails, or X3 finds an unexplained change, the item stops and that is reported.
