# Does avoiding only the qubits low over several nights keep as much as avoiding the listed edges? (G against Q), ibm_fez

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d, item 7; put in form B on
2026-12-17 by home's instruction of 2026-12-16e, item 3, after the owner's decision 6 (2026-12-16 03:27 CET: run it
after the twirl night; as in form B, the small readout job first). Declared by home on 2026-12-20 from `prereg/drafts-2026-12-17/qubit_first.md` (kept). Tool: `gpu/qubit_first.py` (new; `gpu/avoid_pays.py`
imported unchanged) and the list maker `proto/avoid-qubit-first/qubit_first.py`. psf-os 0.4.1, psf-verify 0.1.0,
qiskit 2.6.x (plan F). The record is physics only: "with these chains, these numbers".

Declared on 2026-12-20 in the notebook commit that adds this file.

## Why

On the avoid-pays night (2026-12-14) G KEEPS MORE held (D +0.041, SE 0.0012; the model's D +0.081 beside). Beside,
written after that result was seen: W's loss sat on qubits 49, 149 and 150, and W2, holding no low qubit, kept about as
much as G. If the loss follows a few qubits that stay low night after night, avoiding those qubits alone may keep as
much as avoiding a long list of edges, and leave far more of the device usable. This night asks that, in one job.

## The lists (made after data were seen: for placing circuits only, never a word)

- **G**: the avoid-pays G arm's rule and list: `avoid_pays.g_chains` avoiding the edges of
  `results/avoid-pays-2026-12-14/avoid_edges_e.json` as recorded (reasons a, b, c, e; 61 edges). Both lists are fixed
  before the night; neither is made from the night's own data.
- **Q**: the same rule avoiding only the edges touching a qubit low in at least 2 of the nightly sets (2026-12-07 c,
  2026-12-12 c, 2026-12-14 e; `proto/avoid-qubit-first/q_list_2026-12-16.json`): qubits 49, 82, 148, 149; 8 edges.
- **The small readout job (form B; beside only).** `gpu/readout_pre.py` (2 circuits on every working qubit) runs first;
  its shares are printed beside each chain's mirror and are used for no word, no chain and no circuit. No main job
  when the readout job did not run or was not collected; a second fetch reads the queue again before the main job,
  which is built on the first fetch's record.
- Three chains of 12 per arm; within an arm no qubit is shared; a qubit may be in a G chain and a Q chain.
- On the 2026-12-14 fez record: G = the avoid-pays G chains (50.., 64.., 97..); Q = 0..11, 12-13-14-15-19-35-34-33-
  39-53-52-51, 16-23-22-21-36-41-42-43-44-45-37-25. The Q chains run through 4, 5 and 6 bonds of G's list and hold no
  qubit low over several nights (Q2 holds 41 and 25, each low on one night only).

## Circuits

The avoid-pays circuits: size_night's mirror (s = 2 symmetric Trotter steps of the transverse-field Ising chain, then
the same steps backwards; noise free every qubit returns to |0>) on each chain, and each chain's readout pair. The
readout job: 2 circuits x 4 000 shots, 2.6 + 0.000269 x 2 x 4 000 = 4.8 s (psf-os model 5.2 s). The main job: 18
circuits x 4 000 shots, 2.6 + 0.000269 x 18 x 4 000 = 22.0 s (psf-os model 23.1 s). Together 26.8 s; with ibm_fez's
margin of 2 s per job (the owner's decision 1 of 2026-12-16 04:19 CET; `proto/delays-time/margins.json`) 6.8 s and
24.0 s.

## Check

The avoid-pays checks (gates, CZ count, chain's qubits and working couplers, time grid, ideal return), no CZ of an
arm's mirror on that arm's listed edges, and no Q chain holding a qubit low over several nights. Try-build on the
2026-12-14 fez record: 18 of 18 PASS (`notes/drafts_2026-12-17/try_build_qubit_first.txt`); a planted fault (a qubit
named low without its edges listed) fails it (`planted_fault_qubit_first.txt`).

## What each side says, as numbers (written before the data)

- **Edges (the existing model).** Each interior qubit's <Z> after the mirror is 1 - sum over its two bonds of (CZ on
  the bond) x d_e / 16, d_e from the 2026-12-12 scan (the avoid-pays model). On the 2026-12-14 record: m(G) 0.985,
  m(Q) 0.886, D = m(Q) - m(G) = -0.099: G KEEPS MORE. Beside: on the avoid-pays night this model gave twice the D
  that was measured (+0.081 against +0.041).
- **Qubits first.** The loss follows the qubits low over several nights; with those out, the listed edges cost little:
  D near 0, NO DIFFERENCE SEEN (guess, not measured).

## The reading (fixed before the data; binomial SEs, 2 SE)

- m(chain) = the mean over the chain's interior qubits of P(the qubit reads 0) on its mirror; m(arm) = the mean of its
  chains' m. D = m(Q) - m(G), SE the chains' SEs in quadrature. **QG-1**: **Q KEEPS MORE** when D > 2 SE; **G KEEPS
  MORE** when D < -2 SE; **NO DIFFERENCE SEEN** otherwise.
- Beside, no word: P(all read 0) per chain; the readout pair's interior mean per chain; the G-listed bonds each Q
  chain runs through; the model's D.
- Made-up counts (never a result) reach every word: `notes/drafts_2026-12-17/fake_scores_qubit_first.txt`.

## Device procedure

The lines up to the small readout job's score are part 1; the second fetch reads the queue again before the main job
(part 2). The main job is built on the first fetch's device record, the one the readout job ran on.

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
python gpu/qubit_first.py build OUT/fetch_in/$DEV/dev OUT/qf --list results/avoid-pays-2026-12-14/avoid_edges_e.json --q-list proto/avoid-qubit-first/q_list_2026-12-16.json
python gpu/qubit_first.py check OUT/qf OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/qf/job ; python -m psf_os collect --job OUT/qf/job --wait-min 20
python gpu/qubit_first.py score OUT/qf --readout OUT/pre/readout.json
```

No run of either job when ibm_fez shows 4 or more pending jobs at its fetch (at most 3: run). No main job when the small
readout job did not run or was not collected. Run script: `notes/drafts_2026-12-20/run_qubit_first.sh` (the 2026-12-17 draft with
the Haswell kernel and machine lines of the owner's decision 1 of 2026-12-18). Rule 6:
`notes/drafts_2026-12-17/procedure_dry_qubit_first.txt`. Score also writes `score_exact.json` (the owner's decision 3).

## Limits

- Three chains per arm, one device, one night; the Q list holds four qubits from three nights.
- G and Q chains sit in different parts of the device; a D may follow the part of the device as well as the rule
  (guess, not measured).
