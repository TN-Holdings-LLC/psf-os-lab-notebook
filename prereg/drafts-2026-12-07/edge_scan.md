# DRAFT (not declared): a health check of every coupler of ibm_fez, made of the project's own circuits (Heron)

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 3-1 (the plan's E-6, a stress
sentinel, and E-1, the health series, in one). **Not declared**; the choices marked [OWNER] are open. Tool: the new
`gpu/edge_scan.py` (facts, build, check, score, fake); no declared tool is changed. psf-os 0.3.3 (e652257).

## Why

On the split night (`results/split-2026-12-04`), 16 CZ on one edge at a fixed length set 102-103 apart from its
neighbours: the mean <Z> of its two ends went from 0.9 at k = 0 to -0.26 at k = 16 (d = +1.163, SE 0.012), against
+0.090 on 101-102 and +0.028 on 103-104. The same circuit on every coupler, every night, finds such edges without
reading a calibration number: the project's own circuits are the instrument.

## Circuits

Per working coupler (both ends working; 173 of the 176 couplers on the 2026-12-04 fez record): both ends sx, k CZ with
barriers between them, sx-dagger (rz(pi) sx rz(pi)), measured; ideal |00> for every even k. A delay of (K - k) x the
edge's CZ length on both ends before the CZ keeps every circuit as long as its k = K one (the wait stays, only k
changes; split night's part B).

Many edges share one circuit, each on its own two qubits with no gate between edges. **The spacing rule [OWNER]:**

| rule | what it means | circuits per k on the fez record |
|---|---|---|
| spacing 1 (proposed) | edges in one circuit share no qubit, and no qubit of one is coupled to a qubit of the other (one qubit at least between them), so a CZ's neighbours in the same circuit are idle | 5 (46, 42, 42, 29, 14 edges) |
| spacing 0 | edges only share no qubit (a matching); neighbours may be driven at the same time | 3 (64, 61, 48 edges) |

The groups come from a greedy colouring of the edges' conflict graph in a fixed order, so one device record always
gives the same groups.

**k [OWNER]:** 0 and 16 (proposed), or 0, 4 and 16 (the shape of the fall, at 1.5 times the circuits).

**Shots [OWNER]:** 1 000 (proposed, "few"): the SE of d is about 0.02 (0.024 on the made-up dry run), enough for an
edge like 102-103 (+1.16) or 101-102 (+0.09) but not for one like 103-104 (+0.028, read at 4 000 shots with SE 0.006).
4 000 shots would read the small ones too.

## Pre-run check (`edge_scan.py check`, also at the end of build)

For every circuit: only cz, rz, sx, x, delay, measure, barrier; every operation on one edge's two qubits only (no gate
between edges); the planned CZ count on each edge (k; nothing removed a pair); every edge a working coupler and, with
spacing 1, no two edges of a circuit coupled; every delay on the device's time grid; without noise each edge gives
|00> with probability 1 (each edge's own two-qubit circuit, a state vector). Over the job: every working coupler
exactly once per k; every circuit as long as its group's k = K one.

On the 2026-12-04 fez record: 10 of 10 PASS (k = 0, 16) and 15 of 15 (k = 0, 4, 16); every working edge once per k.
Planted faults each FAIL: a CZ removed (count, ideal), a CZ between two edges (edges apart), a 1 dt delay (grid), an
extra x (ideal), an h (gates, ideal), two coupled edges in one circuit (placement).

## Job and seconds (rule 2: the delays' term included)

| k | circuits | shots | 2.6 + 0.000269 x circuits x shots | with the delays | psf-os model |
|---|---|---|---|---|---|
| 0, 16 | 10 | 1 000 | 5.3 s | 5.3 s | 6.1 s |
| 0, 4, 16 | 15 | 4 000 | 18.7 s | 18.8 s | 19.8 s |

## Predictions

[OWNER] One with a record behind it: **102-103 FALLS WITH CZ, and is NEGATIVE AT K at k = 16** (the split night,
2026-12-04: d +1.163, SE 0.012; the ends at k = 16 -0.40 and -0.13). It holds only if 102-103 is a working coupler on
the night's record. No prediction on the other edges.

## The reading (fixed before the data; 2 SE, binomial SEs, as the split night)

- Per edge: d = the mean over its two ends of <Z> at k = 0 minus at k = K; SE = the two ends' SEs in quadrature / 2
  (each end's SE the two circuits' binomial SEs in quadrature). **FALLS WITH CZ** when d > 2 SE; **NO FALL SEEN**
  otherwise.
- Beside, no word: **NEGATIVE AT K** when the ends' mean <Z> at k = K is below 0 by more than 2 of its SE (an error
  that adds up in one direction, as on 102-103); the edges ranked by d.
- The dry run of `score` on made-up counts (`edge_scan.py fake`: every edge keeps f^k with f a little below 1, one edge
  made to lose 8 % per CZ) finds the made-up edge first and alone NEGATIVE AT K. Made-up counts are never a result.

## What it is for (written in the plan only)

The table per edge is a nightly record (E-1's form, per coupler). psf-os may use it to avoid bad edges; that path is
written in the plan only. The boundary stays: psf-verify does not place circuits, psf-os does.

## Device procedure (draft; rule 6 not yet run)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/edge_scan.py build OUT/fetch_in/$DEV/dev OUT/edges --k 0,16 --spacing 1 --shots 1000
python gpu/edge_scan.py check OUT/edges OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/edges/job ; python -m psf_os collect --job OUT/edges/job --wait-min 20
python gpu/edge_scan.py score OUT/edges
```

Try-builds and the dry run of score: `notes/drafts_2026-12-07/edge_scan_try_build.txt`.

## Limits

- The CZ pairs are back to back on an idle background (spacing 1); in a user's circuit the neighbours are busy. The
  scan measures an edge's own CZ error, not its error in context (split night's B' is the start of that).
- With spacing 0, a fall may come from a neighbour driven at the same time (guess, not measured); spacing 1 is
  proposed for that reason.
- One shot count for all edges; the small falls need 4 000 shots.
- Measuring 28 to 128 qubits in one circuit: readout crosstalk between them is not separated here (guess, not
  measured, that it is small next to a fall like 102-103's).
