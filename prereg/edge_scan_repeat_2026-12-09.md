# The edge scan again on ibm_fez, and a first scan of ibm_kingston, each device on its own first open night (declared 2026-12-09)

Drafted by the workplace (`prereg/drafts-2026-12-08b/edge_scan_repeat_per_device.md`, 2026-12-09, from
`edge_scan_repeat.md` of 2026-12-08) and declared by home on 2026-12-09 with the owner's choices: ER-1 case c and the
ER-2 threshold 0.5 (2026-12-08, 01:26 CET), ER-2 read as p >= 0.5 (01:43 CET), and this per-device form with
ibm_kingston freed from the order of nights (2026-12-09, 01:21 CET: if ibm_fez is busy on a night, the kingston part
may run that night; it carries no prediction). Tool: `gpu/edge_scan.py` unchanged (the build of the declaration
4d660f04: k = 0, 4, 16, spacing 1, 4 000 shots); `tools/edge_repeat.py score` (an earlier scan against a later one) and
`tools/avoid_edges.py` (the list, the rule of 2026-12-07 12:54 CET, ties by the edge's qubit numbers), as in this
commit. psf-os 0.3.3 (e652257). The three questions on ibm_kingston still need their own declaration (owner,
2026-12-07: after the three on ibm_fez); this declaration does not make it.

## Why

Do the bad edges of 2026-12-07 stay bad on another night, so that a nightly scan can be used to place circuits? And
ibm_kingston needs its own list before the three questions run there.

## Circuits and seconds (rule 2, the delays' term included)

| device | record of the try-build | edges | circuits x shots | 2.6 + 0.000269 x circuits x shots | with the delays | psf-os model |
|---|---|---|---|---|---|---|
| ibm_fez | 2026-12-07 fetch | 173 in 5 groups | 15 x 4 000 | 18.7 s | 18.8 s | 19.8 s |
| ibm_kingston | 2026-12-07 fetch | 167 in 5 groups | 15 x 4 000 | 18.7 s | 18.8 s | 19.8 s |

## Nights (the change from `edge_scan_repeat.md`)

Each device runs on its own first night with at most 3 pending jobs on that device (the queue rule, read per device),
as one job. The two parts are:

- **Part F, ibm_fez**: on the first night, at or after its place in the order (after the three questions: arrow,
  return, size; before "does avoiding pay"), on which ibm_fez has at most 3 pending. ER-1 and ER-2 are read on the fez
  night, against the 2026-12-07 scan, and on nothing else.
- **Part K, ibm_kingston**: on the first night, from the declaration on, on which ibm_kingston has at most 3 pending.
  It may be a night on which a fez night could not be sent (more than 3 pending on fez). Its place is free of the
  order of nights (owner, 2026-12-09 01:21 CET).

If both devices pass their queue lines on the same night and both parts are still to run, both run that night, as two
jobs (as in `edge_scan_repeat.md`). A part that has run is not run again. A night on which a device is over the limit
is not a result for that device; nothing of it is recorded but the queue line. Each night's `results/` folder holds
the part(s) that ran (`edges/` for fez, `edges_kingston/` for kingston, the same names as in `edge_scan_repeat.md`).

## Predictions for ibm_fez (numbers before the data; the owner's choices)

- **ER-1** (case c): 27-28, 63-64 and 102-103, NEGATIVE AT K on 2026-12-07, are all three in the new night's top
  quarter by d (among the edges scored on both nights). It holds only when all three are. 102-103 has two nights
  behind it (d +1.163 on 2026-12-04, +1.112 on 2026-12-07); 27-28 and 63-64 one.
- **ER-2** (threshold 0.5): T = the 43 edges of the 2026-12-07 top quarter by d (among edges scored on both nights;
  the same 43 if all 173 are scored again); p = the share of T in the new night's top quarter. By chance p would be
  about 0.25. The ranking uses d as score.json writes it (4 decimals), ties broken by the edge's qubit numbers, the
  same rule as `tools/avoid_edges.py` (the workplace VS, return 32: on a made-up night the 43rd and 44th edges were
  0.064 and 0.064 at 3 decimals). SE = sqrt(p (1 - p) / 43), binomial over the 43 edges; it treats them as independent, which they are not
  quite (they share qubits), so the SE is too small by an unknown amount (guess, not measured).
  **ER-2 holds when p >= 0.5** (the plain reading; the owner's decision of 2026-12-08, 01:43 CET: 0.5 is already
  twice chance, so 2 SE is not taken off again). Beside, no word: whether p - 2 SE is above chance (0.25), and the
  "with 2 SE" reading (p - 2 SE >= 0.5); `edge_repeat.py` prints both.
- Beside, no word: the words at the thresholds 0.4 and 0.6 and against chance; the qubits below 0.5 at k = 0 on each
  night (2026-12-07: 20, 49, 57, 82, 149) and those on both.

## ibm_kingston

A first scan: no prediction. After the scan its avoid list is made by the same rule as ibm_fez's
(`tools/avoid_edges.py`, the line in the procedure below), and kept in the night's `results/` folder as
`edges_kingston/avoid_edges.json`. Rule (c) on kingston is again "after the data, for placement only". The fez scan
(part F) also gets its list (`edges/avoid_edges.json`): "does avoiding pay" is placed from it.

## Dry runs (made-up counts, never a result; the workplace's `notes/drafts_2026-12-08c/try_build.txt`)

- `edge_scan.py fake` then `score` on a fez try-build, read by `edge_repeat.py score` against the 2026-12-07 scan: the
  made-up edges are random, so ER-1 FAILS (none of the three in the top quarter) and p = 13 of 43 = 0.302 (SE 0.070):
  ER-2 does not hold in either reading. The 2026-12-07 scan read against itself: ER-1 HOLDS, p = 43 of 43, ER-2 holds
  in both readings.
- kingston: `fake`, `score`, then `avoid_edges.py` on the made-up scan: the list is made.

## Device procedure (rule 6 at home on the 2026-12-07 record: `notes/edge_scan_repeat_2026-12-09/procedure_dry_home.txt`)

The lines from `DEV=ibm_fez` to the second `DEV=` are part F; the lines from `DEV=ibm_kingston` on are part K. A night
runs the part of each device that has not yet run, and only when that device's queue line passes; the other part is
then still run if it is due. The fetch line runs every night. With `tools/run_declared_night.sh` (one device, up to its score line, per
run), the `edge_repeat.py` and `avoid_edges.py` lines are run by hand after it (`docs/REPRODUCE.md`, section 4).

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/edge_scan.py build OUT/fetch_in/$DEV/dev OUT/edges --k 0,4,16 --spacing 1 --shots 4000
python gpu/edge_scan.py check OUT/edges OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/edges/job ; python -m psf_os collect --job OUT/edges/job --wait-min 20
python gpu/edge_scan.py score OUT/edges
python tools/edge_repeat.py score results/edge-scan-2026-12-07/edges OUT/edges --out OUT/edges/repeat.json
python tools/avoid_edges.py score OUT/edges OUT/edges/avoid_edges.json
DEV=ibm_kingston
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/edge_scan.py build OUT/fetch_in/$DEV/dev OUT/edges_kingston --k 0,4,16 --spacing 1 --shots 4000
python gpu/edge_scan.py check OUT/edges_kingston OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/edges_kingston/job ; python -m psf_os collect --job OUT/edges_kingston/job --wait-min 20
python gpu/edge_scan.py score OUT/edges_kingston
python tools/avoid_edges.py score OUT/edges_kingston OUT/edges_kingston/avoid_edges.json
```

## Limits

- Part F and part K on different nights read different days; the kingston list and the fez list are not compared as
  one night's.
- Two nights make a pair, not a series; "stays" over two nights says nothing yet about a week.
- The scan reads each edge's own CZ on an idle background; d mixes the two ends (82-83 on 2026-12-07).
