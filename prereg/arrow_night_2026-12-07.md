# Does "forward, then back" return as well as "back, then forward"? (question 3), declared 2026-12-07

Drafted by the workplace on 2026-12-07 (home's instruction g; `prereg/drafts-2026-12-07g/arrow_night.md`) and declared by home on 2026-12-07 with the
owner's choices (2026-12-07 13:01 CET: the four points; 13:04 CET: chains may bend, the same avoided edges for the
three questions). The owner named no bet for this question; both sides' numbers below stand as written. Tool: `gpu/arrow_night.py` with `gpu/newq_common.py` (path_scan, avoided_check and bad_edges_from's
record of the dropped edges added at declaration; the draft's chain_scan kept). psf-os 0.3.3 (e652257). Device:
ibm_fez; ibm_kingston only by a second declaration, after the three questions have run on ibm_fez (owner 13:01 CET).
Planned order of the nights: question 3 (arrow), question 1 (return), question 2 (size), one per night.

## Circuits

Two mirrors from |0...0> on the same 12-qubit chain: **F** = U then U-dagger, **B** = U-dagger then U, with U = s
symmetric Trotter steps of the transverse-field Ising chain (J = h = 0.25) and U-dagger written out as the reversed
sequence with negated angles (not Qiskit's inverse()).

- **The middle states hold the same amount of |1>.** H is real and the step a palindrome, so U-dagger = conj(U):
  U|0...0> and U-dagger|0...0> give the same probability to every outcome (state vector at build: largest difference
  3.8e-17 at s = 1, 2, 4; home's own code on 2026-12-07: 0). A step with an rz layer and unequal rx angles breaks it
  (2.3e-4 to 2.6e-4), so the equality is the step's, not the check's.
- **The two circuits are the same shape on the device.** check: the same CZ count, the same count of every other gate,
  the same length in dt (`psf_os.compiled.schedule` on the record's instruction lengths).
- s = 1, 2, 4; each pair on two places, A and B (below), so that a difference can be seen to follow the circuit (same
  sign at both places) or the place.
- 12 circuits x 4 000 shots: 2.6 + 0.000269 x 12 x 4 000 = 15.5 s (with the delays' term 15.5 s; psf-os model 16.4 s).

**Placement (the owner's decisions of 2026-12-07, 13:01 and 13:04 CET).** The edges avoided are those of the edge scan
of 2026-12-07 (`results/edge-scan-2026-12-07/edges/score.json`): NEGATIVE AT K (27-28, 63-64, 102-103) and the top
quarter by d (`--drop-top 0.25`; 43 edges in all, the three NEGATIVE AT K among them). A chain may bend: it is a simple
path of working qubits on working couplers that avoids those edges (`newq_common.path_scan`, a depth-first search in
a fixed order: A from the bottom of the qubit numbers, B from the top, B sharing no qubit with A). The same device
record and the same score always give the same path; the night's own device record decides which qubits work. The
qubits seen beside the edge scan's words (57, 82, 20, 49, 149 below 0.5 at k = 0; 83 on 82-83) are not a rule here:
the run script prints which of them, if any, are on a chain, and the owner reads the chains before the job is sent
(no data is seen then). `check` adds one item: no CZ on an avoided edge. On the 2026-12-07 record: A = 50-51-52-53-54-55-59-75-74-73-79-93, B =
155-139-135-134-133-119-113-114-115-99-95-94; none of the qubits seen beside.

## What each side says, as numbers (written before the data)

- **Existing theory.** SAME BOTH WAYS at every s and place: the same gates, the same length, the same middle
  populations. The model gives both mirrors the same return: P(all 0) = 0.551 to 0.848 (s = 1), 0.303 to 0.719
  (s = 2), 0.092 to 0.517 (s = 4) (`newq_common.model_p`, r = 0.9932 to 0.9981 from the split night), so D = 0. A
  coherent error that depends on the sign of an angle can give D different from 0; it belongs to the qubits it sits on,
  so it need not keep its sign from A to B (guess, not measured).
- **New idea ("time has its own direction").** D different from 0 with the same sign at both places, at every s (and,
  later, on both devices).

## The reading (fixed before the data; binomial SEs, 2 SE)

- Per place and s: D = P_F(all 0) - P_B(all 0); **SAME BOTH WAYS** when |D| <= 2 SE; **FORWARD FIRST RETURNS MORE**
  when D > 2 SE; **BACKWARD FIRST RETURNS MORE** when D < -2 SE.
- Beside, no word: whether D has the same sign at A and B for each s; each qubit's own return in F and B.

## Device procedure

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/arrow_night.py build OUT/fetch_in/$DEV/dev OUT/arrow --edges results/edge-scan-2026-12-07/edges/score.json --drop-top 0.25 --shots 4000
python gpu/arrow_night.py check OUT/arrow OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/arrow/job ; python -m psf_os collect --job OUT/arrow/job --wait-min 20
python gpu/arrow_night.py score OUT/arrow
```

No run when ibm_fez shows 4 or more pending jobs at the fetch (at most 3: run), as on the split night. Try-builds,
planted faults, dry runs of score on made-up counts and rule 6: `notes/newq_decl_2026-12-07/`.

## Limits

- One evolution (a 12-qubit Trotter chain) and three depths.
- A device-wide coherent error with a fixed sign (for example in every sx) would also give the same sign at both
  places; the second device is the control for that (guess, not measured).
- The length check uses the record's instruction lengths; how the device schedules the circuit may differ.
