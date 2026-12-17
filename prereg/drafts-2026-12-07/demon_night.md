# DRAFT (not declared): making order locally, a Maxwell's demon with feed-forward on ibm_fez (Heron)

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 6-2, on the feed-forward
nights of 2026-11-16 and 2026-11-17 (the form "a success the record's post-processing cannot reach"). **Not
declared**; [OWNER] marks the open choices. Tool: the new `gpu/demon_night.py` (with `gpu/hyp_common.py`). The record
is physics only: "with this circuit, this number".

## Circuits (8 on the defaults)

- **Placement re-chosen 2026-12-08** (home's instruction of 2026-12-08, item 2): `--avoid results/edge-scan-2026-12-07/avoid_edges.json` (reasons a, b, c
  of the 2026-12-07 edge scan; (c) added after the data, for placement only). On the 2026-12-07 fez record B, A, C =
  1, 2, 3 (0-1 is in the top quarter by d). 1-2 has d +0.109, SE 0.007: the 44th edge by d, just outside the top
  quarter (43 edges). **The owner's decision (2026-12-08): the demon stays on 1, 2, 3.**

Three qubits of a chain, B - A - C (A in the middle, coupled to both; on the 2026-12-04 fez record B, A, C = 0, 1, 2):

1. A disordered on purpose: rx(theta) on A.
2. B reads A: a CNOT A -> B, then B measured mid-circuit (the record).
3. Arm FF: if B read 1, x on A (an if_else on the record). Arm record-only: nothing.
4. A used: a controlled ry(phi) from A on C, so C stays |0> only if A really is |0>. A and C measured.

Noise-free, C is |0> on every shot in the FF arm; in the record-only arm it reads 1 with probability
P(B = 1) sin^2(phi / 2), and processing the records afterwards cannot restore those shots (it can only drop them). The
ceiling without dropping shots is 1 - P(B = 1) sin^2(phi / 2). Steps [OWNER]: theta = pi/4, pi/2, 3 pi/4, pi; phi = pi;
two arms each: 8 circuits. A noise-free Aer run of theta = pi/2 gave P(C = 0) 1.000 (FF) and 0.492 at 20 000 shots
(record-only; exact 0.500).

## Answers, check, seconds

- Exact values per circuit (P(B = 1), P(A = 0) before and after, P(C = 0), the ceiling) in `answers.json` with sha256.
- Check: the gate set (if_else allowed), 3 CZ per circuit (1 for the CNOT, 2 for the controlled ry), the feed-forward
  present in the FF arm only, the time grid, only the three qubits and working couplers, and the order of the bits
  (below). 8 of 8 PASS. The check caught
  the first role order (A at the chain's end, not coupled to C) before it was fixed.
- 8 circuits x 4 000 shots [OWNER]: 11.2 s by the formula (psf-os model 11.9 s), without the time of the mid-circuit
  measurement and the conditional, which the formula does not hold (guess, not measured: small next to 4 000 shots).

## Predictions

[OWNER] The feed-forward nights of 2026-11-16 and 2026-11-17 hold related records; a prediction can be written only
after reading them for this form. None in this draft.

## The reading (fixed before the data; binomial SEs, 2 SE)

- **DQ-1** per theta: P(C = 0) in the FF arm against the record-only arm's ceiling 1 - P(B = 1) sin^2(phi / 2)
  (P(B = 1) from that arm's own record): **BEYOND THE CEILING** above it by more than 2 SE, **NOT BEYOND** otherwise.
- Beside, no word: A's order before (exact) and after (FF arm), the record's entropy h(P(B = 1)) in bits.
- Score on made-up counts (the exact model with 5 % C flips and 3 % A flips) runs end to end; never a result.
- **The order of the classical bits (checked 2026-12-07, the owner's condition before a declaration).** The
  feed-forward nights' circuits (`results/feedforward-2026-11-16`, `results/ff-night-2026-11-17/*`,
  `results/ff-night2-2026-11-17/*`) all use **one** classical register: no circuit there has two. psf-os's collect
  writes `join_data().get_counts()`, and those records' keys have the register's length and no space (for example
  `early`, pub 0: register `c` of 3 bits, mid-circuit measurements into c[0] and c[1], keys "000", "001", "111").
  The draft now uses one register the same way (c[0] = B mid-circuit, c[1] = A, c[2] = C), so a key reads "C A B"
  with the rightmost character c[0], the convention the feed-forward nights were scored with (`gpu/ff_night.py`
  reads the leftmost character as the last clbit). `check` fixes the order: known keys parse as written, and
  noise-free Aer runs of the theta = pi/2 pair read through the score's parser give the exact values (FF arm
  P(C = 0) 1.000, P(B = 1) 0.498; record-only arm 0.494 and 0.506; exact 1, 0.5 and 0.5, 0.5); a reversed reading
  would give the FF arm P(C = 0) near 0.5 and fail.
- **The same check on the device's path (home's instruction f of 2026-12-07).** `check` also runs the theta = pi/2
  pair through `qiskit_aer.primitives.SamplerV2` and reads `result[0].join_data().get_counts()`, the form psf-os's
  collect writes, through the same parser: FF arm P(C = 0) 1.000, P(B = 1) 0.498 (keys "000" 2 008, "001" 1 992);
  record-only arm 0.494 and 0.506 (keys "111" 2 024, "000" 1 976). Read backwards on that path, the FF arm gives
  P(C = 0) 0.502 and `check` requires it to fail; the record-only arm cannot tell the order (its keys are "000" and
  "111"), so its backward reading is recorded only. A parser made to read backwards fails `check` on the FF arm on
  both paths. The workplace VS read the same rows from the same circuits by hand (return 26).

## Device procedure (form B, the owner's decision E of 2026-12-17 03:25 CET; rule 6 run 2026-12-17 on the 2026-12-14 fez record, `notes/drafts_2026-12-17f/`)

The small readout job runs first (`gpu/readout_pre.py`, as in the wall, twirl and G and Q drafts): it is built and
checked on the first fetch, sent, collected and scored; a second fetch reads the queue again before the main job,
which is built on the first fetch's device record. The readout job is used for no word and no placement: the readout
shares of the night's own qubits (from `OUT/pre/readout.json`) are only set beside the night's numbers. No main job
when the readout job did not run or was not collected. The draft's earlier procedure (one job) is kept below it for
the record.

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
python gpu/demon_night.py build OUT/fetch_in/$DEV/dev OUT/demon --avoid results/edge-scan-2026-12-07/avoid_edges.json
python gpu/demon_night.py check OUT/demon OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/demon/job ; python -m psf_os collect --job OUT/demon/job --wait-min 20
python gpu/demon_night.py score OUT/demon
```

The earlier procedure, one job (rule 6 run 2026-12-08 on the 2026-12-07 fez record, `notes/drafts_2026-12-08c/`):

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/demon_night.py build OUT/fetch_in/$DEV/dev OUT/demon --avoid results/edge-scan-2026-12-07/avoid_edges.json
python gpu/demon_night.py check OUT/demon OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/demon/job ; python -m psf_os collect --job OUT/demon/job --wait-min 20
python gpu/demon_night.py score OUT/demon
```

## Limits

Three qubits, one device, one night. A "beyond the ceiling" word says the conditional acted within the circuit; it is
no statement about thermodynamics beyond the counts.
