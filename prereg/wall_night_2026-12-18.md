# When resistance appears: a domain wall on a free and an interacting chain of ibm_fez (form B, with a small readout job first), declared 2026-12-18 (the night of 2026-12-17 again, on another day)

Drafted by the workplace on 2026-12-07 (home's handover of 2026-12-07, item 6-3; `prereg/drafts-2026-12-07/wall_night.md`,
kept), put in declaration form on 2026-12-15 (`prereg/drafts-2026-12-15/wall_night.md`, kept) and written out on
2026-12-16 as **form B, with a small readout job before the wall** (home's instruction of 2026-12-16, item 1; form
A, without one, is `wall_night_A.md` beside the draft; the owner chose B on 2026-12-16 01:32 CET). The owner moved the nights to psf-os 0.4.1 on 2026-12-15
08:08 CET. Declared by home on 2026-12-17 from `prereg/drafts-2026-12-16/wall_night_B.md` (kept) as `prereg/wall_night_2026-12-17b.md`
(ada96825), and again by home on 2026-12-18 in the notebook commit that adds this file from `prereg/drafts-2026-12-18/wall_repeat.md`. The owner's decisions written in:
2026-12-07 (depth 3 first), 2026-12-08 (the chain is 84..95), 2026-12-10 13:55 CET (plan F: the first group of new
declarations moves to psf-os 0.4.1 and qiskit 2.6.x). Tool: `gpu/wall_night.py` (with `gpu/hyp_common.py`),
unchanged since 2026-12-08 but for one addition on 2026-12-17: score also writes `score_exact.json` beside `score.json`
(the owner's decision 3 of 2026-12-16; the circuits, answers and words are unchanged). **Versions: psf-os 0.4.1 (e617126; the release 5343b0f differs only in .zenodo.json,
CHANGELOG and CITATION), psf-verify 0.1.0, qiskit 2.6.x.** The small readout job is `gpu/readout_pre.py`, the tool
of avoid-pays (declared 12c7e902), unchanged. Device: ibm_fez. Declared in the commit that adds this file. The record is
physics only: "with this circuit, this number".


**Why a repeat.** The same declaration as `prereg/wall_night_2026-12-17b.md` (ada96825; the night's record
`results/wall-night-2026-12-17/`), word for word, on another day (the owner, 2026-12-17: the repeat nights keep the
declarations' form). Only the title's date, the declaring line above and this paragraph change; the device, the
circuits, shots, answers, reading and device procedure are unchanged, and there is no prediction, as on 2026-12-17.
`gpu/daily_fetch.py` is the one fixed on 2026-12-17 (a device the account does not see is written as `not_visible`).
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

## The small readout job (before the wall; beside only)

- As avoid-pays' part 1: on every working qubit of ibm_fez, |0...0> and |1...1>, each prepared and measured at once
  (`gpu/readout_pre.py build`; 2 circuits x 4 000 shots = **4.8 s** by the formula, psf-os model 5.2 s). Per qubit,
  P(0 | |0>) and P(1 | |1>).
- **It is used for no word and changes nothing of the wall:** not the chain (the chain follows from the 2026-12-07 list
  and `--start-at 84` as in form A), not the circuits, not the reading. The night's README lists, beside the score,
  P(0 | |0>) and P(1 | |1>) of the chain's 12 qubits from `OUT/pre/readout.json`, so that a low M can be read apart
  from a low readout.
- Two jobs in all: 6 + 2 = 8 circuits, **13.9 s** by the formula (psf-os model 14.9 s), each job with its own queue
  check.
- No wall job if the readout job did not run or was not collected (as avoid-pays).

## Answers

The exact <Z> per qubit and M per circuit (state vector on the chain) are written at build in `OUT/wall/answers.json`
with its sha256 in `answers.sha256`. The night runs with OpenBLAS's Haswell kernel (`OPENBLAS_CORETYPE=Haswell`,
set by the run script before any line; the owner's decision of 2026-12-18): with it the sha256 begins
**4b3bdf1de4232f50**, at home and at the workplace alike (`notes/home_desk_diff_2026-12-18/`). Beside: with the
SkylakeX kernel (the workplace's CPU when the variable is not set) it began 754ec3432b96480f; the circuits are the
same either way. The night's own build writes its own and records it before the job is sent.

## Prediction

None (the draft of 2026-12-07 left it open; none was added before declaring). WQ-1 below is a reading, not a
prediction.

## The reading (fixed before the data; SE from the shot-by-shot spread of M, 2 SE)

- **WQ-1** per step t: M(XX) - M(XXZ) on the device: **CHAINS DIFFER** beyond 2 SE (with its sign), **NO
  DIFFERENCE SEEN** otherwise; the exact difference beside it.
- Beside, no word: per circuit, whether the <Z> pattern reads against the exact one (mean square error at most half
  the exact pattern's mean square, psf-verify's READS line), and M(t) of each chain, device and exact; and the chain
  qubits' P(0 | |0>) and P(1 | |1>) from the small readout job.

## Checks, try-build, planted fault, dry run (`notes/drafts_2026-12-15/`)

- `check`: the gate set, the planned CZ count, the time grid, only chain qubits and working couplers, no CZ on an
  avoided edge, the noise-free circuit equal to the answers' <Z> (to 1e-9).
- Try-build on the latest ibm_fez record (`results/avoid-pays-2026-12-14/fetch_in`, 2026-12-14), psf-os 0.4.1 and
  qiskit 2.6.2 (`notes/drafts_2026-12-15/try_build_wall.txt`; again on 2026-12-16, `notes/drafts_2026-12-16/`): chain 84..95, **6 of 6 PASS**; the same gates as a build with psf-os 0.3.3 (gate hash 7f58615b24a51417
  both); `psf-os cost`: 660 CZ in all on 11 edges, length 695..1579 dt, edge layers PASS 6, also with the 2026-12-12
  and 2026-12-14 avoid lists as the avoided set.
- Planted fault: one CZ removed from the t = 2 XXZ circuit: 5 of 6 PASS, the count check FAILs.
- The small readout job on the same record: 2 of 2 PASS (155 working qubits; 72 failed). Beside, from the 2026-12-14
  night's own readout job (`results/avoid-pays-2026-12-14/pre/readout.json`) as an example of the beside list: the
  chain's smaller share was 0.964 at the lowest (qubit 87) and at least 0.973 elsewhere.
- Made-up counts (exact <Z> x 0.9^steps; never a result): NO DIFFERENCE SEEN at t = 1, CHAINS DIFFER at t = 2 and 3.
- Rule 6 (`tools/procedure_dry.py`) on this file: `notes/drafts_2026-12-16/procedure_dry_B.txt`.

## Device procedure

The lines up to the small readout job's score are part 1; the second fetch reads the queue again before the wall
(part 2). The wall is built on the first fetch's device record, the one the readout job ran on.

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/readout_pre.py build OUT/fetch_in/$DEV/dev OUT/pre
python gpu/readout_pre.py check OUT/pre OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/pre/job ; python -m psf_os collect --job OUT/pre/job --wait-min 20
python gpu/readout_pre.py score OUT/pre
python gpu/daily_fetch.py OUT/fetch_in_main
python gpu/ohm_ruler_dd.py queue OUT/fetch_in_main/queue.json $DEV --max-pending 3
python gpu/wall_night.py build OUT/fetch_in/$DEV/dev OUT/wall --avoid results/edge-scan-2026-12-07/avoid_edges.json --start-at 84
python gpu/wall_night.py check OUT/wall OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/wall/job ; python -m psf_os collect --job OUT/wall/job --wait-min 20
python gpu/wall_night.py score OUT/wall
```

No run of either job when ibm_fez shows 4 or more pending jobs at its fetch (at most 3: run). No wall job when the
small readout job did not run or was not collected. The run script checks psf-os 0.4.1 and
qiskit 2.6.x before the fetch.

## The chain against the later lists (beside, no word; written before declaring)

- **The chain against the later lists.** 84..95 has no bond on any edge of the 2026-12-07 list (the declaration's),
  of the 2026-12-12 list (51 edges) or of the 2026-12-14 list with rule (e) (61 edges); no qubit of the chain is low
  by (c) on any of them, and none of the 2026-12-14 readout-low qubits (25, 81, 83, 102, 113, 148) is on the chain.
  Qubit 83, low by (e) on 2026-12-14, is the chain's neighbour (coupled to 84): it takes no gate here, so it touches
  the circuits only as a spectator (guess, not measured, whether that matters).
  The declaration keeps the 2026-12-07 list, as drafted; on the latest record the later lists give 84..95 too.

## Limits

Three steps cannot tell t from sqrt(t); the question is only where the chains begin to differ. One chain, one device,
one night. The readout shares are read about a minute before the wall runs, not during it.
