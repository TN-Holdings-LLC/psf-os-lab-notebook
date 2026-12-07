# DRAFT (not declared): does a chain return to its start more than the exact evolution says? (question 1)

Workplace Claude, 2026-12-07; author The Architect. Home's instruction g of 2026-12-07 (the owner's decision at
14:53). **Not declared**; the choices marked [OWNER] are open. Tool: the new `gpu/return_night.py` (build, check,
score, fake) with `gpu/newq_common.py`; no declared tool is changed. psf-os 0.3.3.

Only a question where the existing theory and the new idea give different numbers is asked. Both are written below as
numbers before any data. A miss still leaves "this circuit, this count".

## Circuits

A chain of 12 consecutive working qubits (`hyp_common.chain_of`; on the 2026-12-04 ibm_fez record 0..11). No mirror:
a start state, s symmetric Trotter steps of the transverse-field Ising chain (rx(0.25) on every qubit, rzz(0.5) on
every bond, rx(0.25) on every qubit; J = h = 0.25), then every qubit measured. The return is the share of shots that
read the start state again.

- Starts: |0101...> and |1010...> (half the qubits in |1>: relaxation toward |0> does not by itself push the count
  toward these starts), and |00...0> (a copy whose return relaxation can raise; 12-04 split night: |1> moved toward
  |0> with the wait).
- s = 1, 2, 4, 6, 8 [OWNER]; 2 s x 11 CZ per circuit (22 to 176).
- For each start, a readout circuit (the start prepared and measured at once) in the same job.
- 18 circuits x 4 000 shots [OWNER]: 2.6 + 0.000269 x 18 x 4 000 = 22.0 s (with the delays' term 22.0 s; psf-os model
  23.1 s). The same on the 2026-11-23 ibm_kingston record (chain 0..11).

The exact return is the same for all three starts at every s (the chain's symmetry; build stops otherwise), so a
difference between starts on the device comes from the device.

## What each side says, as numbers (written before the data)

Exact return P_exact and 1 / 2^12 = 0.000 24 (the reading uses only P_exact >= 10 / 2^12 = 0.0024; every s here):

| s | CZ | P_exact | existing theory: model P (low - high retention) | new idea (direction only) |
|---|---|---|---|---|
| 1 | 22 | 0.551 | 0.409 - 0.507 | ABOVE THE EXACT on an alternating start |
| 2 | 44 | 0.157 | 0.087 - 0.133 | the same |
| 4 | 88 | 0.052 | 0.016 - 0.037 | the same |
| 6 | 132 | 0.030 | 0.005 - 0.019 | the same |
| 8 | 176 | 0.026 | 0.003 - 0.014 | the same |

- **Existing theory.** Noise mixes the state toward 1 / 2^n, which is far below P_exact here: on the alternating
  starts the return is BELOW THE EXACT (or FOLLOWS at s = 1 if the retention is high). The model is
  `newq_common.model_p`: P = L P_exact + (1 - L) / 2^n, L = r^(2 x CZ), with r = 0.9932 to 0.9981, the per-CZ
  retention of one end's <Z> on the project's own split night (2026-12-04, edges 101-102 and 103-104). On |00...0>
  relaxation can lift the return above this model, possibly above the exact; the existing theory gives its direction,
  not its size here.
- **New idea ("what has spread returns").** On |0101...> or |1010...>, at one s or more, ABOVE THE EXACT.
- [OWNER] Which s, if any, the new idea names in advance; the draft names none.

## The reading (fixed before the data; binomial SEs, 2 SE)

- Per start and s with P_exact >= 10 / 2^n: **FOLLOWS THE EXACT** when |P - P_exact| <= 2 SE; **BELOW THE EXACT** /
  **ABOVE THE EXACT** otherwise.
- Beside, no word: D = P(alternating) - P(|00...0>) at the same s (exact D = 0): a return that agrees with relaxation
  shows on |00...0> alone; one that does not shows on the alternating starts. The readout return of each start; the
  model numbers.

## Pre-run check (`return_night.py check`, also at the end of build)

Gates cz, rz, sx, x, measure, barrier only; the planned CZ count; the time grid; only the chain's qubits and working
couplers; the noise-free return of each circuit as written in the sealed answers; the measured qubits in chain order.
On the 2026-12-04 fez record: 18 of 18 PASS. Planted faults each FAIL: a CZ removed (count, answers), an extra x
(answers), an h (gates).

## Dry run of score (made-up counts, never a result)

Counts made at the high retention's model, one circuit (`ret_alt01_s6`) lifted by +0.05: that circuit alone reads
ABOVE THE EXACT, every other BELOW (`notes/drafts_2026-12-07g/try_build.txt`).

## Device procedure (draft; rule 6 run on the 2026-12-04 fez record)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/return_night.py build OUT/fetch_in/$DEV/dev OUT/ret
python gpu/return_night.py check OUT/ret OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/ret/job ; python -m psf_os collect --job OUT/ret/job --wait-min 20
python gpu/return_night.py score OUT/ret
```

## Limits

- A Trotter chain of 12 qubits: the new idea is asked on this one evolution only.
- ABOVE THE EXACT on an alternating start would first be read as a device effect not in the model (for example an
  error that moves one start toward the other; guess, not measured); it would need a second night and a second device
  before it says anything more.
- The model is plain (one global mix); it gives the existing theory's side as a number, not a fit.
