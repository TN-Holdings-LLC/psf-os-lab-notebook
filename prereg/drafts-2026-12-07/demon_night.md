# DRAFT (not declared): making order locally, a Maxwell's demon with feed-forward on ibm_fez (Heron)

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 6-2, on the feed-forward
nights of 2026-11-16 and 2026-11-17 (the form "a success the record's post-processing cannot reach"). **Not
declared**; [OWNER] marks the open choices. Tool: the new `gpu/demon_night.py` (with `gpu/hyp_common.py`). The record
is physics only: "with this circuit, this number".

## Circuits (8 on the defaults)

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
  present in the FF arm only, the time grid, only the three qubits and working couplers. 8 of 8 PASS. The check caught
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
- To settle before a declaration: how psf-os's collected counts join the two registers (`rec` and `fin`). The score
  reads them as Qiskit joins them ("C A" then a space then the record bit); check this against the feed-forward
  nights' raw counts (`gpu/ff_night.py`) first.

## Device procedure (draft; rule 6 not yet run)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/demon_night.py build OUT/fetch_in/$DEV/dev OUT/demon
python gpu/demon_night.py check OUT/demon OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/demon/job ; python -m psf_os collect --job OUT/demon/job --wait-min 20
python gpu/demon_night.py score OUT/demon
```

## Limits

Three qubits, one device, one night. A "beyond the ceiling" word says the conditional acted within the circuit; it is
no statement about thermodynamics beyond the counts.
