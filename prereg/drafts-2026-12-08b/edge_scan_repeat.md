# DRAFT (not declared): the edge scan again on ibm_fez, and a first scan of ibm_kingston

Workplace Claude, 2026-12-08; author The Architect. Home's instruction b of 2026-12-08, item B. **Not declared**; the
choices marked [OWNER] are open. Tool: `gpu/edge_scan.py` unchanged (the build of the declaration 4d660f04:
k = 0, 4, 16, spacing 1, 4 000 shots). New, for the reading only: `tools/edge_repeat.py` (an earlier scan against a
later one). psf-os 0.3.3.

## Why

Do the bad edges of 2026-12-07 stay bad on another night, so that a nightly scan can be used to place circuits? And
ibm_kingston needs its own list before the three questions run there.

## Circuits and seconds (rule 2, the delays' term included)

| device | record of the try-build | edges | circuits x shots | 2.6 + 0.000269 x circuits x shots | with the delays | psf-os model |
|---|---|---|---|---|---|---|
| ibm_fez | 2026-12-07 fetch | 173 in 5 groups | 15 x 4 000 | 18.7 s | 18.8 s | 19.8 s |
| ibm_kingston | 2026-12-07 fetch | 167 in 5 groups | 15 x 4 000 | 18.7 s | 18.8 s | 19.8 s |

One device per night, or both on one night as two jobs (the queue rule per device, at most 3 pending) [OWNER].

## Predictions for ibm_fez (numbers before the data) [OWNER: which to declare]

- **ER-1** (with a record behind it: 2026-12-04 and 2026-12-07). Three ways to say it, from weak to strong:
  - ER-1a: 27-28, 63-64 and 102-103 FALL WITH CZ again. Weak: 134 of 173 edges (77 %) fell on 2026-12-07.
  - ER-1b: the same three are NEGATIVE AT K again.
  - ER-1c: the same three are in the top quarter by d again.
  102-103 alone has two nights behind it (d +1.163 on 2026-12-04, +1.112 on 2026-12-07); the other two have one.
- **ER-2.** T = the 43 edges of the 2026-12-07 top quarter by d (among edges scored on both nights; the same 43 if
  all 173 are scored again). p = the share of T in the new night's top quarter. By chance p would be about 0.25.
  SE = sqrt(p (1 - p) / 43), binomial over the 43 edges; it treats them as independent, which they are not quite (they
  share qubits), so the SE is too small by an unknown amount (guess, not measured).
  The threshold t is chosen before the data [OWNER]:
  | t | "STAYS" needs (p - t > 2 SE) at, for example, p = 0.7 (SE 0.070) | meaning |
  |---|---|---|
  | 0.4 | yes | the top quarter is mostly made again |
  | 0.5 | yes | half of it stays (home's example) |
  | 0.6 | no (0.70 - 0.60 < 0.14) | most of it stays |
  Words: STAYS when p - t > 2 SE; DOES NOT STAY when t - p > 2 SE; NOT DECIDED otherwise. Beside, the same against
  chance (0.25).
- Beside, no word: the qubits below 0.5 at k = 0 on each night (2026-12-07: 20, 49, 57, 82, 149) and those on both.

## ibm_kingston

A first scan: no prediction. After the scan, its avoid list is made by the same rule as ibm_fez's:
`python tools/avoid_edges.py OUT/edges_kingston OUT/edges_kingston/avoid_edges.json` (copied into the night's
`results/` folder as `avoid_edges.json`). Rule (c) on kingston is again "after the data, for placement only".

## Dry runs (made-up counts, never a result; `notes/drafts_2026-12-08b/try_build.txt`)

- `edge_scan.py fake` then `score` on a fez try-build, read by `edge_repeat.py` against the 2026-12-07 scan: the
  made-up edges are random, so p came out 13 of 43 = 0.302 (SE 0.070), near chance: NOT DECIDED at t = 0.4, DOES NOT
  STAY at 0.5 and 0.6. The 2026-12-07 scan read against itself: 43 of 43, STAYS at every t.
- kingston: `fake`, `score`, then `avoid_edges.py` on the made-up scan: the list is made (42 edges on the made-up
  counts).

## Device procedure (draft; rule 6 run on the 2026-12-07 record, `notes/drafts_2026-12-08b/procedure_dry_workplace.txt`)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/edge_scan.py build OUT/fetch_in/$DEV/dev OUT/edges --k 0,4,16 --spacing 1 --shots 4000
python gpu/edge_scan.py check OUT/edges OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/edges/job ; python -m psf_os collect --job OUT/edges/job --wait-min 20
python gpu/edge_scan.py score OUT/edges
python tools/edge_repeat.py score results/edge-scan-2026-12-07/edges OUT/edges --out OUT/edges/repeat.json
```
For kingston the same lines with `DEV=ibm_kingston` and `OUT/edges_kingston`, the last line replaced by the
`avoid_edges.py` line above.

## Limits

- Two nights make a pair, not a series; "stays" over two nights says nothing yet about a week.
- The scan reads each edge's own CZ on an idle background; d mixes the two ends (82-83 on 2026-12-07).
