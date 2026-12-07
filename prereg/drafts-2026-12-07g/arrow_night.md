# DRAFT (not declared): does "forward, then back" return as well as "back, then forward"? (question 3)

Workplace Claude, 2026-12-07; author The Architect. Home's instruction g of 2026-12-07 (the owner's decision at
14:53). **Not declared**; the choices marked [OWNER] are open. Tool: the new `gpu/arrow_night.py` with
`gpu/newq_common.py`; no declared tool is changed. psf-os 0.3.3.

## Circuits

Two mirrors from |0...0> on the same 12-qubit chain: **F** = U then U-dagger, **B** = U-dagger then U, with U = s
symmetric Trotter steps of the transverse-field Ising chain (J = h = 0.25) and U-dagger written out as the reversed
sequence with negated angles (not Qiskit's inverse()).

- **The middle states hold the same amount of |1>.** H is real and the Trotter step a palindrome, so U^T = U and
  U-dagger = conj(U): U|0...0> and U-dagger|0...0> give the same probability to every outcome. Checked on a state
  vector at build (largest difference 3.8e-17 at s = 1, 2, 4). Relaxation acts on both middles alike. (From a
  computational start the equality also held for other orders of rx, ry and rzz layers; a step with an rz layer and
  unequal rx angles, rx(0.25) rzz(0.5) rz(0.4) rx(0.3), breaks it: 2.3e-4 to 2.6e-4. Checked on a state vector.)
- **The two circuits are the same shape on the device.** check: the same CZ count, the same count of every other gate
  (rz, sx), and the same length in dt (`psf_os.compiled.schedule` on the record's instruction lengths). On the fez
  record: s = 1: 44 CZ, 342 rz, 184 sx, 1 619 dt in both; s = 2: 88, 684, 368, 1 875 dt in both.
- s = 1, 2, 4 [OWNER]; each pair on two places, the chain scanned from the bottom (A; fez 0..11) and from the top (B;
  fez 144..155; no qubit shared with A), so that a difference can be seen to follow the circuit (same sign at both
  places) or the place. `--edges` takes tonight's edge-scan score as in question 2.
- 12 circuits x 4 000 shots [OWNER]: 2.6 + 0.000269 x 12 x 4 000 = 15.5 s (with the delays' term 15.5 s; psf-os model
  16.4 s). The same on the 2026-11-23 ibm_kingston record (A 0.., B 100..). The kingston records of 2026-11-16 to
  11-21 carry no instruction lengths: the length check FAILs on them, as it should.

## What each side says, as numbers (written before the data)

- **Existing theory.** SAME BOTH WAYS at every s and place: the same gates, the same length, the same middle
  populations. The model gives both mirrors the same return: P(all 0) = 0.551 to 0.848 (s = 1), 0.303 to 0.719
  (s = 2), 0.092 to 0.517 (s = 4) (`newq_common.model_p`, r from the split night), so D = 0. A coherent error that
  depends on the sign of an angle (an over-rotation) can give D different from 0; it belongs to the qubits it sits on,
  so it need not keep its sign from place A to place B (guess, not measured).
- **New idea ("time has its own direction").** D different from 0 with the same sign at both places, at every s, and
  on both devices.

## The reading (fixed before the data; binomial SEs, 2 SE)

- Per place and s: D = P_F(all 0) - P_B(all 0); **SAME BOTH WAYS** when |D| <= 2 SE; **FORWARD FIRST RETURNS MORE**
  when D > 2 SE; **BACKWARD FIRST RETURNS MORE** when D < -2 SE.
- Beside, no word: whether D has the same sign at A and B for each s; each qubit's own return in F and B.

## Pre-run check, dry runs (`notes/drafts_2026-12-07g/try_build.txt`)

The shared checks plus the pair checks: 12 of 12 PASS on the fez record and on the 11-23 kingston record. Planted faults
each FAIL: a CZ removed from B (count, ideal, pair gates), an extra x in F (ideal, pair gates), two x added to F (the
same unitary; pair gates and pair length FAIL). Made-up counts without tilt: SAME BOTH WAYS everywhere; with every B
mirror lowered by about 0.08: FORWARD FIRST RETURNS MORE everywhere, the same sign at both places.

## Device procedure (draft; rule 6 run on the 2026-12-04 fez record)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/arrow_night.py build OUT/fetch_in/$DEV/dev OUT/arrow
python gpu/arrow_night.py check OUT/arrow OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/arrow/job ; python -m psf_os collect --job OUT/arrow/job --wait-min 20
python gpu/arrow_night.py score OUT/arrow
```

## Limits

- One evolution (a 12-qubit Trotter chain) and three depths.
- A device-wide coherent error with a fixed sign (for example in every sx) would also give the same sign at both
  places; the second device is the control for that (guess, not measured, that two devices share no such sign).
- The length check uses the record's instruction lengths; how the device schedules the circuit may differ.
