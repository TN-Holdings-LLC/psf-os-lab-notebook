# Does a chain return to its start more than the exact evolution says? (question 1), declared 2026-12-07

Drafted by the workplace on 2026-12-07 (home's instruction g; `prereg/drafts-2026-12-07g/return_night.md`) and declared by home on 2026-12-07 with the
owner's choices (2026-12-07 13:01 CET: the four points; 13:04 CET: chains may bend, the same avoided edges for the
three questions). The new idea names s = 2 (owner 13:01 CET). Tool: `gpu/return_night.py` with `gpu/newq_common.py` (path_scan, avoided_check and bad_edges_from's
record of the dropped edges added at declaration; the draft's chain_scan kept). psf-os 0.3.3 (e652257). Device:
ibm_fez; ibm_kingston only by a second declaration, after the three questions have run on ibm_fez (owner 13:01 CET).
Planned order of the nights: question 3 (arrow), question 1 (return), question 2 (size), one per night.

## Circuits

A 12-qubit chain (place A below). No mirror: a start state, s symmetric Trotter steps of the transverse-field Ising
chain (rx(0.25) on every qubit, rzz(0.5) on every bond, rx(0.25) on every qubit; J = h = 0.25), then every qubit
measured. The return is the share of shots that read the start state again.

- Starts: |0101...> and |1010...> along the chain (half the qubits in |1>: relaxation toward |0> does not by itself
  push the count toward these starts), and |00...0> (a copy whose return relaxation can raise).
- s = 1, 2, 4, 6, 8; 2 s x 11 CZ per circuit (22 to 176). For each start, a readout circuit in the same job.
- 18 circuits x 4 000 shots: 2.6 + 0.000269 x 18 x 4 000 = 22.0 s (with the delays' term 22.0 s; psf-os model
  23.1 s).
- The exact return is the same for all three starts at every s (build stops otherwise); it depends on the chain's
  length only, not on where it sits. Answers sealed at build (`answers.json` and its sha256).

**Placement (the owner's decisions of 2026-12-07, 13:01 and 13:04 CET).** The edges avoided are those of the edge scan
of 2026-12-07 (`results/edge-scan-2026-12-07/edges/score.json`): NEGATIVE AT K (27-28, 63-64, 102-103) and the top
quarter by d (`--drop-top 0.25`; 43 edges in all, the three NEGATIVE AT K among them). A chain may bend: it is a simple
path of working qubits on working couplers that avoids those edges (`newq_common.path_scan`, a depth-first search in
a fixed order: A from the bottom of the qubit numbers, B from the top, B sharing no qubit with A; this
question uses A only). The same device
record and the same score always give the same path; the night's own device record decides which qubits work. The
qubits seen beside the edge scan's words (57, 82, 20, 49, 149 below 0.5 at k = 0; 83 on 82-83) are not a rule here:
the run script prints which of them, if any, are on a chain, and the owner reads the chains before the job is sent
(no data is seen then). `check` adds one item: no CZ on an avoided edge. On the 2026-12-07 record: A = 50-51-52-53-54-55-59-75-74-73-79-93; none of the qubits
seen beside. (The draft's chain 0..11 ran over 0-1 and 6-7, d 0.75 and 0.89 on 2026-12-07.)

## What each side says, as numbers (written before the data)

Exact return P_exact and 1 / 2^12 = 0.000 24 (the reading uses only P_exact >= 10 / 2^12 = 0.0024; every s here):

| s | CZ | P_exact | existing theory: model P (low - high retention) |
|---|---|---|---|
| 1 | 22 | 0.551 | 0.409 - 0.507 |
| 2 | 44 | 0.157 | 0.087 - 0.133 |
| 4 | 88 | 0.052 | 0.016 - 0.037 |
| 6 | 132 | 0.030 | 0.005 - 0.019 |
| 8 | 176 | 0.026 | 0.003 - 0.014 |

(Home's own state-vector code gave the same P_exact for the three starts: `notes/drafts_2026-12-07g/home_check.txt`.)

- **Existing theory.** Noise mixes the state toward 1 / 2^n, far below P_exact here: on the alternating starts the
  return is BELOW THE EXACT (or FOLLOWS at s = 1 if the retention is high). The model is `newq_common.model_p`:
  P = L P_exact + (1 - L) / 2^n, L = r^(2 x CZ), r = 0.9932 to 0.9981 (the split night, edges 101-102 and 103-104).
  On |00...0> relaxation can lift the return above this model; the existing theory gives its direction, not its size.
- **New idea ("what has spread returns").** On an alternating start, ABOVE THE EXACT, named at s = 2.

## Predictions

**R-1: at s = 2, |0101...> or |1010...> (one of them or both) reads ABOVE THE EXACT** (the new idea's named s; the
existing theory's model gives 0.087 to 0.133 against P_exact 0.157). It holds when at least one alternating start
reads ABOVE THE EXACT at s = 2; it fails otherwise. No prediction at the other s or on |00...0>.

## The reading (fixed before the data; binomial SEs, 2 SE)

- Per start and s with P_exact >= 10 / 2^n: **FOLLOWS THE EXACT** when |P - P_exact| <= 2 SE; **BELOW THE EXACT** /
  **ABOVE THE EXACT** otherwise.
- Beside, no word: D = P(alternating) - P(|00...0>) at the same s (exact D = 0); the readout return of each start;
  the model numbers.

## Device procedure

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/return_night.py build OUT/fetch_in/$DEV/dev OUT/ret --edges results/edge-scan-2026-12-07/edges/score.json --drop-top 0.25 --shots 4000
python gpu/return_night.py check OUT/ret OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/ret/job ; python -m psf_os collect --job OUT/ret/job --wait-min 20
python gpu/return_night.py score OUT/ret
```

No run when ibm_fez shows 4 or more pending jobs at the fetch (at most 3: run), as on the split night. Try-builds,
planted faults, dry runs of score on made-up counts and rule 6: `notes/newq_decl_2026-12-07/`.

## Limits

- One Trotter chain of 12 qubits: the new idea is asked on this one evolution only.
- ABOVE THE EXACT on an alternating start would first be read as a device effect not in the model (for example an
  error that moves one start toward the other; guess, not measured); it would need a second night and a second device
  before it says anything more.
- The model is plain (one global mix); it gives the existing theory's side as a number, not a fit.
