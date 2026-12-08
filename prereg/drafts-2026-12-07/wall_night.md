# DRAFT (not declared): when resistance appears, a domain wall on a free and an interacting chain of ibm_fez (Heron)

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 6-3, after the Ohm records
(`results/ohm-2026-11-12`, the Ohm ruler nights). **Not declared**; [OWNER] marks the open choices. Tool: the new
`gpu/wall_night.py` (with `gpu/hyp_common.py`). The record is physics only: "with this circuit, this number".

## Circuits (6 on the defaults)

- **Placement re-chosen 2026-12-08** (home's instruction of 2026-12-08, item 2): `--avoid results/edge-scan-2026-12-07/avoid_edges.json`, the edges of the
  2026-12-07 edge scan with reason (a) NEGATIVE AT K, (b) the top quarter by d or (c) touching a qubit whose <Z> at
  k = 0 was below 0.5 (20, 49, 57, 82, 149). (c) is a rule added after the data were seen, for placement only, never a
  word of this draft. chain_of's rule with no bond on a listed edge: on the 2026-12-07 fez record, physical 83 to 94
  from qubit 0.
  Qubit 83 is the one whose own <Z> fell on 82-83 (0.71 to -0.32, home's note); 82-83 is avoided (c), and 83-84 read
  NO FALL SEEN (d +0.017, SE 0.009). **The owner's decision (2026-12-08): the chain is 84..95** (`--start-at 84`: the same rule, the scan
  beginning at qubit 84). 83 read about +0.70 already at k = 0 (the workplace VS, return 30).

- Chain: 12 consecutive working qubits (on the 2026-12-04 fez record: physical 0 to 11) [OWNER].
- Start: the left half |0>, the right half |1> (a domain wall). Then t Trotter steps of a brickwork (even bonds, then
  odd bonds), per bond exp(-i J dt (XX + YY) / 2) (XX chain, free) or with exp(-i Delta J dt ZZ / 2) added (XXZ chain,
  interacting). Every qubit measured. M(t) = the number of 1s in the left half.
- Steps (the owner, 2026-12-07: depth 3 first): t = 1, 2, 3; J dt = pi/4 and Delta = 1 [OWNER]; both chains: 6
  circuits. CZ per circuit: 44 t (XX) and 66 t (XXZ), up to 198 at t = 3 on 12 qubits (the Ohm night of 2026-11-12
  did not read at 234 CZ on 40 qubits; this is narrower, but the readable depth is not known yet).
- The exact difference of M between the chains is 0 at t = 1 (the ZZ phases do not move the wall in the first step),
  then +0.25 and +0.42 at t = 2 and 3.

## Answers, check, seconds

- Exact <Z> per qubit and M per circuit (state vector on the chain) in `answers.json` with sha256.
- Check: the gate set, the planned CZ count, the time grid, only chain qubits and working couplers, the noise-free
  circuit equal to the answers' <Z> (to 1e-9). 6 of 6 PASS. A CZ removed FAILs.
- 6 circuits x 4 000 shots [OWNER]: 9.1 s by the formula (psf-os model 9.7 s).

## Predictions

None in this draft [OWNER: the Ohm records may ground one on readability at these depths].

## The reading (fixed before the data; SE from the shot-by-shot spread of M, 2 SE)

- **WQ-1** per step t: M(XX) - M(XXZ) on the device: **CHAINS DIFFER** beyond 2 SE (with its sign), **NO DIFFERENCE
  SEEN** otherwise; the exact difference beside it.
- Beside, no word: per circuit, whether the <Z> pattern reads against the exact one (mean square error at most half the
  exact pattern's mean square, psf-verify's READS line), and M(t) of each chain, device and exact.
- Score on made-up counts (exact <Z> x 0.9^steps, qubits independent) runs end to end; never a result.

## Device procedure (draft; rule 6 run 2026-12-08 on the 2026-12-07 fez record, `notes/drafts_2026-12-08c/`)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/wall_night.py build OUT/fetch_in/$DEV/dev OUT/wall --avoid results/edge-scan-2026-12-07/avoid_edges.json --start-at 84
python gpu/wall_night.py check OUT/wall OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/wall/job ; python -m psf_os collect --job OUT/wall/job --wait-min 20
python gpu/wall_night.py score OUT/wall
```

## Limits

Three steps cannot tell t from sqrt(t); the question is only where the chains begin to differ. One chain, one device.
