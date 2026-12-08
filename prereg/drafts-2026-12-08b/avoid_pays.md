# DRAFT (not declared): does avoiding the listed edges pay, on the next night?

Workplace Claude, 2026-12-08; author The Architect. Home's instruction b of 2026-12-08, item C. **Not declared**; the
choices marked [OWNER] are open. Tool: the new `gpu/avoid_pays.py` (with `gpu/newq_common.py` and
`gpu/hyp_common.py`); no declared tool is changed. psf-os 0.3.3.

## Why

A user who scans the couplers one night and avoids the bad ones the next is using the list as intended. This asks
whether that pays on the device, with one circuit placed both ways in one job. Both placements are by formula
(path_scan and consecutive chains); it is not a comparison with search.

## Circuits

The mirror of the size question (2 symmetric Trotter steps of the transverse-field Ising chain, J = h = 0.25, then the
same steps backwards; noise-free every qubit returns to |0>), on 12-qubit chains, with each chain's readout pair
(|0...0>, |1...1>) in the same job.

- **The list** comes from an earlier night: `results/edge-scan-2026-12-07/avoid_edges.json`, or the repeated scan
  of draft B if it runs first [OWNER: which; the declaration names it]. The same job's own scan cannot place it.
- **G (3 chains):** `newq_common.path_scan` (a simple path that may bend, depth-first in a fixed order from the
  lowest qubit), avoiding the listed edges with reasons a and b (home's instruction); each next G chain also avoids
  the qubits of the earlier ones.
- **W (3 chains):** chains of consecutive qubit numbers on working couplers, ranked by how many of their bonds are
  listed (most first, then the lowest start); taken in that order, skipping one that shares a qubit with a W chain
  already taken, and only with at least 2 listed bonds [OWNER: the minimum].
- A qubit may sit in a G chain and in a W chain (separate circuits); within an arm no qubit is shared [OWNER].
- On the 2026-12-07 fez record and list (reasons a, b):
  | chain | qubits | listed bonds | model m |
  |---|---|---|---|
  | G0 | 50 51 52 53 54 55 59 75 74 73 79 93 | 0 | 0.990 |
  | G1 | 60 61 76 81 82 83 84 85 86 87 88 89 | 0 | 0.991 |
  | G2 | 90 91 98 111 110 109 108 107 106 105 117 125 | 0 | 0.984 |
  | W0 | 40..51 | 6 (40-41, 41-42, 43-44, 44-45, 48-49, 49-50) | 0.899 |
  | W1 | 60..71 | 5 (63-64, 66-67, 67-68, 68-69, 69-70) | 0.868 |
  | W2 | 3..14 | 4 (6-7, 11-12, 12-13, 13-14) | 0.851 |
  **To decide [OWNER]:** G1 runs through 81-82 and 82-83 and holds qubit 82, which read low at k = 0 on 2026-12-07
  (reason c). With reasons a, b and c for both arms the chains are G 50.., 64.., 94.. and W 40.., 60.., 144.. (6, 5, 5
  listed bonds), model D +0.084.
- 18 circuits x 4 000 shots: 2.6 + 0.000269 x 18 x 4 000 = 22.0 s (with the delays' term 22.0 s; psf-os model 23.1 s).

## What each side says, as numbers (written before the data)

- **The model (the existing view):** each interior qubit's <Z> after the mirror is 1 minus, over its two bonds, the
  bond's CZ count (16) times the earlier scan's d / 16 (a straight line through k = 0 and k = 16, floored at -1).
  It ignores single-qubit errors and readout, which G and W share in kind. On the 2026-12-07 list: m(G) 0.990, 0.991,
  0.984; m(W) 0.899, 0.868, 0.851; **D +0.116** (G KEEPS MORE by far more than the expected SE, about 0.001).
- **The other way:** the bad edges of one night are not the bad edges of the next (draft B's question), and D is near 0
  (NO DIFFERENCE SEEN).
- [OWNER] The direction to declare: G KEEPS MORE (the model's), with or without a size (for example "D above 0.02").

## The reading (fixed before the data; binomial SEs, 2 SE)

- m(chain) = the mean over its interior qubits of P(reads 0) on the mirror; m(arm) = the mean of its three chains;
  D = m(G) - m(W); SE = the chains' SEs in quadrature (different qubits, not paired). **G KEEPS MORE** when D > 2 SE;
  **W KEEPS MORE** when D < -2 SE; **NO DIFFERENCE SEEN** otherwise.
- Beside, no word: P(all read 0) per chain; the listed bonds of each W chain; the readout pair's interior mean per
  chain (W's qubits may also read out worse; this shows how much); the model's D.

## Pre-run check, dry runs (`notes/drafts_2026-12-08b/try_build.txt`)

- check: gates, CZ count, time grid, only the chain's qubits and working couplers, the noise-free ideal outcome with
  probability 1; no CZ of a G mirror on a listed edge; every W mirror with at least the minimum of listed bonds.
  18 of 18 PASS on the fez record (also with reasons a, b, c), and on the kingston record with a made-up kingston list.
- Planted faults each FAIL: a CZ pair on a listed edge in G0 (count, qubits, listed), a CZ removed in W1 (count,
  ideal), an extra x in a readout (ideal).
- Made-up counts: the same return everywhere gives NO DIFFERENCE SEEN (D -0.001, SE 0.001); W lowered by 0.03 gives
  G KEEPS MORE (D +0.029).

## Device procedure (draft; rule 6 run on the 2026-12-07 record)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/avoid_pays.py build OUT/fetch_in/$DEV/dev OUT/pays --list results/edge-scan-2026-12-07/avoid_edges.json
python gpu/avoid_pays.py check OUT/pays OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/pays/job ; python -m psf_os collect --job OUT/pays/job --wait-min 20
python gpu/avoid_pays.py score OUT/pays
```

## Limits

- Three chains per arm; a W chain runs through several listed edges at once, so the test says whether the list as a
  whole pays, not which edge does.
- The interior SE ignores correlations between qubits (P(all 0) is shown beside for that reason).
- The model is a straight line through two points of one earlier night; it is a number before the data, not a fit.
