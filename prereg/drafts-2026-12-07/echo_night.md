# DRAFT (not declared): where running backwards stops returning, a Loschmidt echo on a chain of ibm_fez (Heron)

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 6-1. **Not declared**; [OWNER]
marks the open choices. Tool: the new `gpu/echo_night.py` (with `gpu/hyp_common.py`); no declared tool is changed.
The record is physics only: "with this circuit, this number". No other reading is written here or in a paper.

## Circuits (34 on the defaults)

- Chain: the first run of 12 consecutive working qubits on working couplers in the night's record (on the 2026-12-04
  fez record: physical 0 to 11). [OWNER: the length; up to 20 keeps the answers exact by a state vector.]
- U(t): t layers of rx(a_i) and rz(b_i) on every qubit (fixed angles, seed 20261207), CZ on the even bonds, CZ on the
  odd bonds. Circuit: U(t), barrier, R(eps) on one qubit j, barrier, U(t)-dagger, every chain qubit measured. Written
  in the device's gates by Qiskit's BasisTranslator alone (no optimisation pass, so U and U-dagger never cancel; the
  check counts the CZ: 2 t (n - 1)).
- Steps [OWNER]: depths t = 1, 3; eps = 0, pi/32, pi/16, pi/8, pi/4; axes rz and rx; places the chain's end and middle.
  eps = 0 once per depth (the plain mirror). 2 x (1 + 4 x 2 x 2) = 34 circuits.
- The exact returns at depth 3 fall only to 0.85 to 0.89 at eps = pi/4 (0.96 to 0.97 at pi/8): at 2 000 shots the SE of
  R is about 0.04 (on the made-up dry run), so the small steps may not separate from eps = 0. Larger steps (pi/2, pi)
  would show the fall more clearly [OWNER].

## Answers, check, seconds

- Exact P(all 0) and <Z> per qubit per circuit (state vector on the chain), written at build to `answers.json` with
  its sha256 (to be sealed as the declaration says).
- Check (every circuit): the gate set; the CZ count 2 t (n - 1); the time grid; only chain qubits and working
  couplers; the noise-free circuit gives the answers' P(all 0) (to 1e-9). On the 2026-12-04 record: 34 of 34 PASS.
  Planted faults each FAIL: a CZ removed, an h, a CZ on an uncoupled pair, a qubit off the chain.
- 34 circuits x 2 000 shots [OWNER]: 20.9 s by 2.6 + 0.000269 x circuits x shots (no delay; psf-os model 22.6 s).

## Predictions

None: no earlier record holds these circuits [OWNER: add one only with a record behind it].

## The reading (fixed before the data; binomial SEs, 2 SE)

- Per (depth, axis, place, eps > 0): R = P(all 0) / P(all 0) of the same depth's eps = 0 circuit (device), against
  R_exact. **FOLLOWS THE EXACT** when |R - R_exact| <= 2 SE (SE of R by the delta method); **BELOW THE EXACT** or
  **ABOVE THE EXACT** otherwise.
- Beside, no word: per qubit, <Z>(eps) - <Z>(0), device and exact, inside the insertion's light cone at depth t
  (|i - j| <= 2 t) and outside it (where the exact change is 0).
- Score on made-up counts (exact <Z> x 0.85^depth, qubits independent) runs end to end; made-up counts are never a result.

## Device procedure (draft; rule 6 not yet run)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/echo_night.py build OUT/fetch_in/$DEV/dev OUT/echo
python gpu/echo_night.py check OUT/echo OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/echo/job ; python -m psf_os collect --job OUT/echo/job --wait-min 20
python gpu/echo_night.py score OUT/echo
```

Try-build and the dry run of score: `notes/drafts_2026-12-07/hypotheses_try_build.txt`.

## Limits

One chain, one device, one night; the light-cone count (2 t) is the brickwork's own bound, not the device's.
