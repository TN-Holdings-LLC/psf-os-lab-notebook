# DRAFT (not declared): The deep wall: the domain wall of 2026-12-17 from t = 0 to t = 5 on ibm_fez (form B, with a small readout job first), declared [DATE]

Drafted by the workplace on 2026-12-18 (home's instruction of 2026-12-18, item 2 (c)) from the wall declaration of
2026-12-17 (`prereg/wall_night_2026-12-17b.md`, ada96825; the night's record `results/wall-night-2026-12-17/`). For
after the demon night (the order of nights, the owner, 2026-12-17: ... -> demon -> deep wall -> twirl 2). **Not
declared.** The owner's decision of 2026-12-18 (01:31 CET) written in: the prediction below. Declared by home on [DATE]
at notebook commit [COMMIT]. Tool:
`gpu/wall_night.py` (with `gpu/hyp_common.py`), **unchanged**: the steps are its `--steps` option. The small readout
job is `gpu/readout_pre.py`, unchanged. Beside lines: `tools/night_beside.py` (undeclared, reads only). **Versions:
psf-os 0.4.1 (e617126), psf-verify 0.1.0, qiskit 2.6.x.** Device: ibm_fez. The record is physics only: "with this
circuit, this number".

## Why

The 2026-12-17 night read NO DIFFERENCE SEEN at t = 1 and CHAINS DIFFER (+) at t = 2 and 3, with the device's d below
the exact d (+0.214 against +0.250, +0.353 against +0.422). This asks the same question two steps further, where the
exact chains part more (t = 4, 5), and adds t = 0 (the wall measured as soon as it is made), whose M carries only
preparation and readout.

## Circuits (12)

- **Chain:** as on 2026-12-17: 12 consecutive working qubits by `hyp_common.chain_avoiding` with no bond on an edge
  of `results/edge-scan-2026-12-07/avoid_edges.json` (reasons a, b, c), the scan beginning at qubit 84
  (`--start-at 84`). On the 2026-12-17 ibm_fez record: **84..95**. (c) was written after data were seen: for placement
  only.
- **Start:** the left half |0>, the right half |1> (a domain wall).
- **Steps:** t Trotter steps of a brickwork (even bonds, then odd bonds), per bond exp(-i J dt (XX + YY) / 2) (XX
  chain, free) or with exp(-i Delta J dt ZZ / 2) added (XXZ chain, interacting). **t = 0, 1, 2, 3, 4, 5**; J dt =
  pi/4; Delta = 1. At t = 0 the XX and XXZ circuits are the same circuit (the wall alone), run twice. Every qubit is
  measured. M(t) = the number of 1s in the left half.
- CZ per circuit: 44 t (XX), 66 t (XXZ); **330 at t = 5 XXZ**; one qubit carries at most 60 CZ (t = 5 XXZ).
- The exact M (XX, XXZ) and their difference d, from the build's answers (state vector on the chain):

  | t | M (XX) | M (XXZ) | d |
  |---|---|---|---|
  | 0 | 0.0000 | 0.0000 | 0 |
  | 1 | 0.5000 | 0.5000 | 0 |
  | 2 | 1.0000 | 0.7500 | +0.2500 |
  | 3 | 1.5000 | 1.0781 | +0.4219 |
  | 4 | 2.0000 | 1.2236 | +0.7764 |
  | 5 | 2.5000 | 1.4837 | +1.0163 |

- 12 circuits x 4 000 shots: 2.6 + 2.69e-4 x 12 x 4 000 = **15.5 s** by the formula (with the delays' term 15.5 s;
  psf-os model 16.4 s); with ibm_fez's margin (2 s), 17.5 s against max_seconds 120.

## The small readout job (before the wall; beside only)

- As on 2026-12-17: on every working qubit of ibm_fez, |0...0> and |1...1> (`gpu/readout_pre.py build`; 2 circuits x
  4 000 shots = **4.8 s** by the formula, 6.8 s with the margin, max_seconds 30).
- **It is used for no word and changes nothing of the wall.** Beside: the chain's 12 qubits' P(0 | |0>) and
  P(1 | |1>), the chain qubits below 0.9, and the left half's sum of 1 - P(0 | |0>) beside M at t = 0 (on the
  2026-12-17 readout job that sum is 0.054).
- Two jobs in all: 12 + 2 = 14 circuits, 20.3 s by the formula. No wall job if the readout job did not run or was
  not collected.

## Answers

The exact <Z> per qubit and M per circuit are written at build in `OUT/wall/answers.json` with its sha256 in
`answers.sha256`. The night runs with OpenBLAS's Haswell kernel (`OPENBLAS_CORETYPE=Haswell`, set by the run script;
the owner's decision of 2026-12-18), with which home and the workplace write the same bytes: on the try-build below the
sha256 begins 18938eb3187e3646 (beside, with the SkylakeX kernel: 412e1fb34af16a57). The night's own build writes its own and records it before the job is
sent.

## Prediction (written before the data; the owner, 2026-12-18 01:31 CET)

- **DW-1: at t = 4 and at t = 5, WQ-1 reads CHAINS DIFFER (+).** It holds when both steps read CHAINS DIFFER with the
  plus sign; it does not hold otherwise.
- The ground: on 2026-12-17 the device's d was 0.86 (t = 2) and 0.84 (t = 3) of the exact d, hardly lower from one step
  to the next, while the exact d grows to +0.7764 and +1.0163 at t = 4 and 5.

## The reading (fixed before the data; SE from the shot-by-shot spread of M, 2 SE)

- **WQ-1** per step t, as on 2026-12-17: M(XX) - M(XXZ) on the device: **CHAINS DIFFER** beyond 2 SE (with its sign),
  **NO DIFFERENCE SEEN** otherwise; the exact difference beside it.
- Beside, no word: per circuit, whether the <Z> pattern reads against the exact one (psf-verify's READS line), and
  M(t) of each chain, device and exact; per t, the device's d over the exact d (not defined at t = 0 and 1, where the
  exact d is 0); at t = 0, M of each copy beside the readout job's left-half sum of 1 - P(0 | |0>); the chain
  qubits' readout shares and those below 0.9.

## Checks, try-build, dry run (`notes/drafts_2026-12-18b/`)

- `check`: the gate set, the planned CZ count, the time grid, only chain qubits and working couplers, no CZ on an
  avoided edge, the noise-free circuit equal to the answers' <Z> (to 1e-9).
- Try-build on the 2026-12-17 ibm_fez record (`results/wall-night-2026-12-17/fetch_in`), psf-os 0.4.1 and qiskit
  2.6.2, the Haswell kernel: chain 84..95, **12 of 12 PASS**; the readout job 2 of 2 PASS
  (`notes/drafts_2026-12-18c/try_build_2026-12-18c.txt`; before, with the SkylakeX kernel,
  `notes/drafts_2026-12-18b/try_build_deep_wall_2026-12-18.txt`).
- Made-up counts (exact <Z> x 0.9^steps; never a result): NO DIFFERENCE SEEN at t = 0 and 1, CHAINS DIFFER at t = 2 to
  5; the beside lines print (d over the exact d 0.79, 0.73, 0.62, 0.58 at t = 2 to 5 for these made-up counts).
- Rule 6 (`tools/procedure_dry.py`) on this file: `notes/drafts_2026-12-18c/procedure_dry_2026-12-18c.txt`. Run script
  draft: `notes/drafts_2026-12-18c/run_deep_wall.sh`.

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
python gpu/wall_night.py build OUT/fetch_in/$DEV/dev OUT/wall --avoid results/edge-scan-2026-12-07/avoid_edges.json --start-at 84 --steps 0,1,2,3,4,5
python gpu/wall_night.py check OUT/wall OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/wall/job ; python -m psf_os collect --job OUT/wall/job --wait-min 20
python gpu/wall_night.py score OUT/wall
```

No run of either job when ibm_fez shows 4 or more pending jobs at its fetch (at most 3: run). No wall job when the
small readout job did not run or was not collected.

## Limits

Six steps still cannot tell t from sqrt(t) with confidence; the question is how the chains' difference grows on the
device against the exact one. At t = 5 a qubit carries 60 CZ, so the device's d may fall well below the exact d
(guess, not measured). One chain, one device, one night. The readout shares are read about a minute before the wall
runs, not during it.
