# Is question 3's difference a one-way phase? Question 3's mirrors with an added rz(phi), declared 2026-12-11

Drafted by the workplace on 2026-12-10 (home's instruction of 2026-12-10, item 3; `prereg/drafts-2026-12-10/arrow_phase.md`,
kept) and put in declaration form on 2026-12-11 (home's instruction of 2026-12-11, item 3; `prereg/drafts-2026-12-11/arrow_phase.md`,
kept); declared by home on 2026-12-11 with the owner's choices (2026-12-10 01:21 CET: the shape and the prediction
AP-1; 2026-12-11 01:02 CET: declared after the size night's record, run on the next open night, before the repeat on
ibm_fez). Tool:
`gpu/arrow_phase.py`, built on question 3's circuits (`gpu/arrow_night.py`, declared 161f419c, imported read only, not
changed). psf-os 0.3.3 (e652257) and qiskit 2.5.2, as the group of nights under way (plan F, decided 2026-12-10
13:55 CET). Device: ibm_fez. It runs on the next open night after this declaration (owner, 2026-12-11 01:02 CET).

## Why

Question 3 (2026-12-09, `results/arrow-night-2026-12-09`) read BACKWARD FIRST RETURNS MORE at all six places and
depths. In home's model (`notes/arrow_night_2026-12-09/`), D = P_F(all 0) - P_B(all 0) stays 0 with relaxation alone
or with a one-way Z turn alone, and is different from 0 when both are there, its sign set by the turn's. If the night's
D is such a phase, an error-free turn added by hand should move it, and enough of it should cancel it or turn its sign.
If an added phase does not move D, the phase account does not cover it, and only then is a new idea worth weighing.

## Circuits

Question 3's two mirrors from |0...0> on a 12-qubit chain (F = U then U-dagger, B = U-dagger then U; U = s symmetric
Trotter steps of the transverse-field Ising chain, J = h = 0.25), with one change: **after every step, in both halves
and with the same sign, rz(phi) on every chain qubit.** rz is a change of frame on IBM's devices (no pulse, no time),
so the added turn carries no error of its own.

- phi = 0 is question 3's circuit: on the 2026-12-07 record its gate list is the same as `arrow_night.py`'s at s = 2,
  gate for gate, at both places (`notes/drafts_2026-12-10/try_build.txt`).
- Noise-free, P_F(all 0) = P_B(all 0) for every phi (every factor is a symmetric matrix and the rz layer is diagonal;
  state vector at build: largest difference 8.9e-16). The added turn alone lowers both returns alike: noise-free
  P(all 0) = 1.000, 0.980, 0.923, 0.731 at |phi| = 0, 0.05, 0.1, 0.2.
- s = 2 (the largest |D| at both places on 2026-12-09); phi = -0.2, -0.1, -0.05, 0, +0.05, +0.1, +0.2 rad (three
  steps of each sign); both places A and B (owner, 2026-12-10 01:21 CET). 28 circuits x 3 000 shots:
  2.6 + 2.69e-4 x 28 x 3 000 = 25.2 s (with the delays' term 25.2 s; psf-os model 26.7 s).

## Placement

The same rule as question 3's declaration: the edges avoided are NEGATIVE AT K and the top quarter by d of the edge
scan of 2026-12-07 (`--edges results/edge-scan-2026-12-07/edges/score.json --drop-top 0.25`); chains by
`newq_common.path_scan` (A from the bottom, B from the top, B sharing no qubit with A). On the 2026-12-07 record:
A = 50-51-52-53-54-55-59-75-74-73-79-93 and B = 155-139-135-134-133-119-113-114-115-99-95-94, the chains question 3
ran on. The night's own device record decides which qubits work.

## What the model says (before any data; home's model with phi added, not fitted to the night)

`notes/drafts_2026-12-10/arrow_phase_model.py` (6 qubits, density matrix; output `arrow_phase_model_out.txt`; with
phi = 0 it prints home's lines again). With relaxation g = 0.02 per step and a device turn eps per step:

- D(phi) is odd about phi = -eps: it is 0 where the added turn cancels the device's and has the other sign beyond it
  (eps = +0.1, s = 2: D = +0.002 at phi = 0, 0.000 at phi = -0.1, -0.002 at phi = -0.2).
- Near the crossing D moves in proportion to phi; far from it D turns over (s = 4, eps = 0: largest |D| near
  |phi| = 0.1, smaller at 0.2 and 0.3), so the straight line is read over |phi| <= 0.1 only.
- Noise-free D stays 0 for every phi.
- The model's D is far smaller than the night's (s = 2: thousandths against -0.10 and -0.20); its sizes show only the
  shape, not the size.
- In the model the added phi and the device's eps are the same operation, so D depends on eps + phi alone: that D is
  odd about phi = -eps, and crosses 0 there, holds by construction (the workplace VS, return 37). On the device a
  turn may differ from qubit to qubit or carry parts other than Z; then D may cross 0 at different phi at A and B, or
  not cross 0 in the range, and still be within the phase account (guess, not measured).

## The reading (fixed before the data; owner 2026-12-10 01:21 CET; binomial SEs, 2 SE)

- Per place, at each phi: D(phi) = P_F(all 0) - P_B(all 0) and its SE.
- Per place: the slope of D against phi over |phi| <= 0.1 (weighted least squares, weights 1 / SE^2) and its SE;
  **D MOVES WITH THE PHASE** when |slope| > 2 SE, **D DOES NOT MOVE WITH THE PHASE** otherwise.
- Per place: **THE SIGN TURNS** when some phi has D beyond 2 SE on the side opposite to D(0) (itself beyond 2 SE),
  **THE SIGN DOES NOT TURN** otherwise; **NO SIGN AT 0** when |D(0)| <= 2 SE.
- Beside, no word: where the straight line over |phi| <= 0.1 crosses 0.
- With 3 000 shots the slope's SE is about 0.08 per radian (dry runs below): a move of D by 0.016 over 0.1 rad is
  2 SE.

## The prediction (owner, 2026-12-10 01:21 CET)

**AP-1: D MOVES WITH THE PHASE at both places** (the phase account's side). It holds when both places read D MOVES
WITH THE PHASE; it fails otherwise. A failure is read as "no move seen at this sensitivity" (the slope's SE is about
0.08 per radian at 3 000 shots), not as evidence against the phase account by itself. No prediction on THE SIGN TURNS.

## What each side says

- **The phase account (standard physics).** D MOVES WITH THE PHASE at both places; if the device's one-way turn is
  within reach (|eps| up to about 0.2 per step, guess), THE SIGN TURNS at one end of the phi range, the same end at A
  and B when the turn has one sign over the device.
- **Something the phase account does not cover.** D DOES NOT MOVE WITH THE PHASE at both places while D(0) stays
  away from 0 as on 2026-12-09.
- Neither word alone says which mechanism; a turn larger than the range (|eps| well above 0.2) would move D too little
  to see here (guess, not measured). THE SIGN DOES NOT TURN, or a turn at different phi at A and B, is not by itself
  against the phase account (a turn that differs between qubits, or has parts other than Z; guess, not measured).
  D DOES NOT MOVE WITH THE PHASE is read as AP-1 says: no move seen at this sensitivity, not by itself evidence against
  the phase account.

## Checks, try-build, planted faults, dry runs

- `check` as question 3's (gates, CZ count, time grid, on the chain, avoided edges, F and B with the same gates and the
  same length) and two more: each circuit's noise-free P(all 0) equals the build's, phi = 0 returns to 1; F and B of a
  pair have the same noise-free P(all 0).
- On the latest ibm_fez record before this declaration (`results/return-night-2026-12-10/fetch_in`, 2026-12-10 13:18
  CET; `notes/drafts_2026-12-11/try_build_arrow_phase.txt`): try-build 28 of 28 PASS; places A =
  50-51-52-53-54-55-59-75-74-73-79-93 and B = 155-139-135-134-133-119-113-114-115-99-95-94, the chains question 3 and
  question 1 ran on; phi = 0 the same gate lists as `arrow_night.py` at s = 2 (1 154 operations each); noise-free
  |P_F - P_B| at most 8.9e-16; with qiskit 2.5.2 (the nights' version) also 28 of 28 PASS. The same on the 2026-12-07 record (`notes/drafts_2026-12-10/try_build.txt`).
- Planted faults (`--fault`, for this test only): rz only in F: 4 of 28 PASS, the pair check sees the gate counts and
  the noise-free returns differ; the added turn negated in B's second half: 4 of 28 PASS, the pair check sees the
  noise-free returns differ (0.731 against 0.931 at phi = -0.2). The 4 that pass are the phi = 0 pairs.
- score on made-up counts (never a result): D = -0.10 - 1.0 phi: D MOVES WITH THE PHASE and THE SIGN TURNS at both
  places, AP-1 HOLDS; D = -0.10 flat: D DOES NOT MOVE WITH THE PHASE, THE SIGN DOES NOT TURN, AP-1 DOES NOT HOLD;
  D = 0 flat: NO SIGN AT 0.
- Rule 6 (`tools/procedure_dry.py`) on the latest record: `notes/drafts_2026-12-11/procedure_dry_workplace.txt`.
- At home on the declaring day, on the latest ibm_fez record (`results/size-night-2026-12-11/fetch_in`, 2026-12-11
  12:01 CET; `notes/arrow_phase_decl_2026-12-11/`): try-build 28 of 28 PASS, the same places A and B, noise-free
  |P_F - P_B| at most 8.9e-16; rule 6 on this file: `procedure_dry_home.txt`. Qubit 90, which read about half 0 on the
  size night, is on neither chain.

## Device procedure

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/arrow_phase.py build OUT/fetch_in/$DEV/dev OUT/phase --edges results/edge-scan-2026-12-07/edges/score.json --drop-top 0.25 --shots 3000
python gpu/arrow_phase.py check OUT/phase OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/phase/job ; python -m psf_os collect --job OUT/phase/job --wait-min 20
python gpu/arrow_phase.py score OUT/phase
```

No run when ibm_fez shows 4 or more pending jobs at the fetch (at most 3: run).

## Limits

- One depth (s = 2), seven angles, one device, one night; the device's turn need not be the same on every qubit, so D
  need not cross 0 at one phi (guess, not measured).
- The model is a 6-qubit sketch; its D is far smaller than the device's, and its turn-over sets the fit range, not the
  device's.
- The added turn also lowers both returns (noise-free 0.731 at |phi| = 0.2), so at the ends of the range D is read on
  smaller returns.
