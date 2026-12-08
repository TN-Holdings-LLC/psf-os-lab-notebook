# DRAFT (not declared): does avoiding the listed edges pay, on the next night?

Workplace Claude, 2026-12-08; author The Architect. Home's instructions b and c of 2026-12-08, item C; the owner's
decisions of 2026-12-08 01:26 CET are written in. **Not declared.** Tool: the new `gpu/avoid_pays.py` (with
`gpu/newq_common.py` and `gpu/hyp_common.py`); no declared tool is changed. psf-os 0.3.3.

## Why

A user who scans the couplers one night and avoids the bad ones the next is using the list as intended. This asks
whether that pays on the device, with one circuit placed both ways in one job. Both placements are by formula
(path_scan and consecutive chains); it is not a comparison with search.

## Circuits

The mirror of the size question (2 symmetric Trotter steps of the transverse-field Ising chain, J = h = 0.25, then the
same steps backwards; noise-free every qubit returns to |0>), on 12-qubit chains, with each chain's readout pair
(|0...0>, |1...1>) in the same job.

- **The list** is the one `tools/avoid_edges.py` makes from the fez scan of the repeat night (draft
  `edge_scan_repeat.md`; `edges/avoid_edges.json` in that night's `results/` folder). The declaration writes this rule
  for finding the list, not the chains; the chains follow from the list by the rules below. So this night runs after
  the repeat night, and not at all if the repeat night's fez scan did not run.
- **G (3 chains):** `newq_common.path_scan` (a simple path that may bend, depth-first in a fixed order from the
  lowest qubit), avoiding the listed edges with reasons a, b and c; each next G chain also avoids the qubits of the
  earlier ones.
- **W (3 chains):** chains of consecutive qubit numbers on working couplers, ranked by how many of their bonds are
  listed (reasons a, b and c; most first, then the lowest start); taken in that order, skipping one that shares a qubit
  with a W chain already taken, and only with at least 2 listed bonds.
- A qubit may sit in a G chain and in a W chain (separate circuits); within an arm no qubit is shared.
- **Try-build only (not the night's chains):** on the 2026-12-07 fez record and list, reasons a, b, c:
  | chain | starts at | listed bonds | low qubits (reason c) | model m |
  |---|---|---|---|---|
  | G0 | 50 | 0 | none | 0.990 |
  | G1 | 64 | 0 | none | 0.986 |
  | G2 | 94 | 0 | none | 0.981 |
  | W0 | 40 (40..51) | 6 | 49 | 0.899 |
  | W1 | 60 (60..71) | 5 | none | 0.868 |
  | W2 | 144 (144..155) | 5 | 149 | 0.936 |
- 18 circuits x 4 000 shots: 2.6 + 0.000269 x 18 x 4 000 = 22.0 s (with the delays' term 22.0 s; psf-os model 23.1 s).

## Prediction (written before the data)

- **AP-1: G KEEPS MORE.** No size is attached (the owner's decision).
- Beside, the model's D (the existing view as a number): each interior qubit's <Z> after the mirror is 1 minus, over
  its two bonds, the bond's CZ count (16) times the list's scan's d / 16 (a straight line through k = 0 and k = 16,
  floored at -1). It ignores single-qubit errors and readout, which G and W share in kind. On the try-build (the
  2026-12-07 list) D = +0.084; the night's D is computed at build from the repeat night's scan and recorded before the
  job is sent. The expected SE of D is about 0.001 (the dry run).
- What would go against it: the bad edges of one night not being the bad edges of the next (the repeat night's ER-2),
  giving NO DIFFERENCE SEEN.

## The reading (fixed before the data; binomial SEs, 2 SE)

- m(chain) = the mean over its interior qubits of P(reads 0) on the mirror; m(arm) = the mean of its three chains;
  D = m(G) - m(W); SE = the chains' SEs in quadrature (different qubits, not paired). **G KEEPS MORE** when D > 2 SE;
  **W KEEPS MORE** when D < -2 SE; **NO DIFFERENCE SEEN** otherwise.
- Beside, no word: P(all read 0) per chain; the listed bonds of each W chain; the list's low qubits (reason c) each
  chain holds, so that a loss from edges and from a qubit already low at k = 0 can be read apart (the workplace VS's
  suggestion); the readout pair's interior mean per chain (W's qubits may also read out worse); the model's D.

## Pre-run check, dry runs (`notes/drafts_2026-12-08c/try_build.txt`)

- check: gates, CZ count, time grid, only the chain's qubits and working couplers, the noise-free ideal outcome with
  probability 1; no CZ of a G mirror on a listed edge; every W mirror with at least 2 listed bonds. 18 of 18 PASS on
  the 2026-12-07 fez record and list, and on the kingston record with a made-up kingston list.
- Planted faults each FAIL: a CZ pair on a listed edge in G0 (count, qubits, listed), a CZ removed in W1 (count,
  ideal), an extra x in a readout (ideal).
- Made-up counts: the same return everywhere gives NO DIFFERENCE SEEN; W lowered by 0.03 gives G KEEPS MORE.

## Device procedure (draft; rule 6 run on the 2026-12-07 record with LIST set to its list)

LIST is set at the declaration to the repeat night's `results/<that night>/edges/avoid_edges.json`.

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
LIST=results/edge-scan-2026-12-07/avoid_edges.json
python gpu/avoid_pays.py build OUT/fetch_in/$DEV/dev OUT/pays --list $LIST
python gpu/avoid_pays.py check OUT/pays OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/pays/job ; python -m psf_os collect --job OUT/pays/job --wait-min 20
python gpu/avoid_pays.py score OUT/pays
```

## Limits

- Three chains per arm; a W chain runs through several listed edges at once, so the test says whether the list as a
  whole pays, not which edge does.
- The interior SE ignores correlations between qubits (P(all 0) is shown beside for that reason).
- The model is a straight line through two points of one earlier night; it is a number before the data, not a fit.
