# When resistance appears: a domain wall on a free and an interacting chain of ibm_fez, declared [DATE]

Drafted by the workplace on 2026-12-07 (home's handover of 2026-12-07, item 6-3; `prereg/drafts-2026-12-07/wall_night.md`,
kept) and put in declaration form on 2026-12-15 (home's instruction of 2026-12-15, item 2; this file). **Not
declared:** the date and the commit are left blank ([DATE], [COMMIT]) for home. The owner's decisions written in:
2026-12-07 (depth 3 first), 2026-12-08 (the chain is 84..95), 2026-12-10 13:55 CET (plan F: the first group of new
declarations moves to psf-os 0.4.1 and qiskit 2.6.x). Tool: `gpu/wall_night.py` (with `gpu/hyp_common.py`),
unchanged since 2026-12-08. **Versions: psf-os 0.4.1 (e617126; the release 5343b0f differs only in .zenodo.json,
CHANGELOG and CITATION), psf-verify 0.1.0, qiskit 2.6.x.** Device: ibm_fez. Declared at [COMMIT]. The record is
physics only: "with this circuit, this number".

## Why

The Ohm records (`results/ohm-2026-11-12` and the Ohm ruler nights) asked where Ohm's law appears. This asks the
step before it: at which depth a chain with collisions (XXZ) first carries a domain wall differently from a chain
without them (XX). Without collisions the wall spreads in proportion to t; with them, the spread can slow toward
sqrt(t) (the regime of Ohm's law). At readable depths only the start may show.

## Circuits (6)

- **Chain:** 12 consecutive working qubits by `hyp_common.chain_avoiding` with no bond on an edge of
  `results/edge-scan-2026-12-07/avoid_edges.json` (reasons a, b, c), the scan beginning at qubit 84
  (`--start-at 84`, the owner's decision of 2026-12-08). On the latest ibm_fez record (below): **84..95**. (c) was
  written after data were seen: for placement only.
- **Start:** the left half |0>, the right half |1> (a domain wall).
- **Steps:** t Trotter steps of a brickwork (even bonds, then odd bonds), per bond exp(-i J dt (XX + YY) / 2) (XX
  chain, free) or with exp(-i Delta J dt ZZ / 2) added (XXZ chain, interacting). t = 1, 2, 3; J dt = pi/4; Delta = 1.
  Every qubit is measured. M(t) = the number of 1s in the left half.
- CZ per circuit: 44 t (XX), 66 t (XXZ); at most 198 at t = 3 on 12 qubits; one qubit carries at most 36 CZ.
- The exact difference of M between the chains: 0 at t = 1 (the ZZ phases do not move the wall in the first
  step), then +0.25 and +0.42 at t = 2 and 3.
- 6 circuits x 4 000 shots: 2.6 + 2.69e-4 x 6 x 4 000 = **9.1 s** by the formula (with the delays' term 9.1 s;
  psf-os model 9.7 s).

## Answers

The exact <Z> per qubit and M per circuit (state vector on the chain) are written at build in `OUT/wall/answers.json`
with its sha256 in `answers.sha256`. On the try-build below the sha256 begins 754ec3432b96480f; the night's own build
writes its own and records it before the job is sent.

## Prediction

None [OWNER: the Ohm records may ground one on readability at these depths; the draft of 2026-12-07 left it open].

## The reading (fixed before the data; SE from the shot-by-shot spread of M, 2 SE)

- **WQ-1** per step t: M(XX) - M(XXZ) on the device: **CHAINS DIFFER** beyond 2 SE (with its sign), **NO
  DIFFERENCE SEEN** otherwise; the exact difference beside it.
- Beside, no word: per circuit, whether the <Z> pattern reads against the exact one (mean square error at most half
  the exact pattern's mean square, psf-verify's READS line), and M(t) of each chain, device and exact.

## Checks, try-build, planted fault, dry run (`notes/drafts_2026-12-15/`)

- `check`: the gate set, the planned CZ count, the time grid, only chain qubits and working couplers, no CZ on an
  avoided edge, the noise-free circuit equal to the answers' <Z> (to 1e-9).
- Try-build on the latest ibm_fez record (`results/avoid-pays-2026-12-14/fetch_in`, 2026-12-14), psf-os 0.4.1 and
  qiskit 2.6.2: chain 84..95, **6 of 6 PASS**; the same gates as a build with psf-os 0.3.3 (gate hash 7f58615b24a51417
  both); `psf-os cost`: 660 CZ in all on 11 edges, length 695..1579 dt, edge layers PASS 6, also with the 2026-12-12
  and 2026-12-14 avoid lists as the avoided set.
- Planted fault: one CZ removed from the t = 2 XXZ circuit: 5 of 6 PASS, the count check FAILs.
- Made-up counts (exact <Z> x 0.9^steps; never a result): NO DIFFERENCE SEEN at t = 1, CHAINS DIFFER at t = 2 and 3.
- Rule 6 (`tools/procedure_dry.py`) on this file: `notes/drafts_2026-12-15/procedure_dry_workplace.txt`.

## Device procedure

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/wall_night.py build OUT/fetch_in/$DEV/dev OUT/wall --avoid results/edge-scan-2026-12-07/avoid_edges.json --start-at 84
python gpu/wall_night.py check OUT/wall OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/wall/job ; python -m psf_os collect --job OUT/wall/job --wait-min 20
python gpu/wall_night.py score OUT/wall
```

No run when ibm_fez shows 4 or more pending jobs at the fetch (at most 3: run). The run script checks psf-os 0.4.1 and
qiskit 2.6.x before the fetch.

## [OWNER] points (written only; the form above is not changed)

- **The chain against the later lists.** 84..95 has no bond on any edge of the 2026-12-07 list (the declaration's),
  of the 2026-12-12 list (51 edges) or of the 2026-12-14 list with rule (e) (61 edges); no qubit of the chain is low
  by (c) on any of them, and none of the 2026-12-14 readout-low qubits (25, 81, 83, 102, 113, 148) is on the chain.
  Qubit 83, low by (e) on 2026-12-14, is the chain's neighbour (coupled to 84): it takes no gate here, so it touches
  the circuits only as a spectator (guess, not measured, whether that matters). Whether the declaration should name
  the 2026-12-12 list instead of the 2026-12-07 one is the owner's choice; on the latest record both give 84..95.
- **A small readout job first, as avoid-pays had.** If added: the lines of avoid-pays' part 1 before the build
  (`readout_pre.py build`, `check`, submit and collect, `score`), then a second fetch and the queue line, then the wall
  as above. It would add 2 circuits x 4 000 shots = 4.8 s (psf-os model 5.2 s), 13.9 s in all by the formula, and a
  second job. With the chain fixed by the owner, its use would be beside (the chain qubits' readout shares on the
  night, so that a low M can be read apart from a low readout), not a choice of chain.

## Limits

Three steps cannot tell t from sqrt(t); the question is only where the chains begin to differ. One chain, one device,
one night.
