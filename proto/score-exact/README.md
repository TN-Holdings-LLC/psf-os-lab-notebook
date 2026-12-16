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

## Result (run after the conditions above were committed)

- **X1, X2, X3 PASS** on the three nights (`compare_nights_2026-12-16.txt`): every rounded field, word and the order
  equal the recorded `score.json`; no edge on these three nights sits so near the 2 SE line that the word given
  again from the rounded d and SE differs (the gap is real, X5, but no recorded word falls into it); ranked by `d_exact`, 12, 2 and 2 rows move, every move
  between rows with equal rounded d; the top quarter (43, 42 and 43 edges) does not change on any night.
- **X4 PASS**: `reproduce.py` 114 of 114 SAME (`reproduce_2026-12-16.txt`, 8 minutes here).
- **X5 PASS**: 4 tests (`tests_2026-12-16.txt`): the edge at the 2 SE line gives FALLS WITH CZ again from
  `score_exact.json` and NO FALL SEEN from the rounded values; a folder missing one circuit's counts stops
  ("edge (0, 1): no counts for edges_g00_k00"); `score.json` is never written over and `score_exact.json` is not
  written twice. The first run of the missing-counts test failed in the test itself (it looked for the counts under
  the wrong key; the file keeps them under "rows"); the test was corrected, the condition was not.

## 3. Other scorers that write rounded values (read, not changed)

`gpu/du_score.py` (per-h rows to 4 places), `gpu/hub_score.py` (z and exact to 4 places). Their words were not
checked here. The prototype's form (a `*_exact.json` beside, never over) would carry over; the owner decides whether
to go further.

## Decision for the owner

Whether a later notebook tool writes `score_exact.json` beside every score (and which scorers), keeping `score.json`
as it is (decision 4 of 2026-12-14).

## 4. Going forward (2026-12-17; the owner's decision 3 of 2026-12-16)

`score_exact.json` (the score's numbers unrounded, with the word's rule) is now written beside `score.json` by the
tools of the coming nights that are not yet declared: `gpu/wall_night.py` (the wall's answers are unchanged: sha256
754ec3432b96480f... on the 2026-12-14 record), `gpu/twirl_arrow.py`, `gpu/qubit_first.py`. Not changed, listed only:
`gpu/readout_pre.py` (declared with the avoid-pays night, `prereg/avoid_pays_2026-12-14.md`); its `readout.json`
already holds the shares unrounded, so nothing is lost there. Past records are not written again.
