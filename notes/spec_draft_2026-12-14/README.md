# Spec draft of the check rules, 2026-12-14 (workplace)

Home's instruction of 2026-12-14 b; the owner's plan line of 2026-12-14 01:19 CET ("the check rules as a
specification, no hardware"). A draft in the notebook only: not in docs/, not published, no one approached.

## What is here

- `spec.md`: the rules R1 (time grid and delay limit), R2 (CZ count and cost), R3 (edge layers), R4 (edge words,
  avoid rules a, b, c and the readout rule e), R5 (waiting in |0>), each with inputs, outputs, rule, ties, refusals,
  reference implementation and tests; a size section counted from records; where it goes in; "Does it pay" (waits for
  AV-1); the test set as a table of which test checks which rule.
- `vectors.py`, `vectors_out.txt`: 31 small hand-made cases (R1 7, R2 6, R3 8, R4 7, R5 3), each worked by hand and
  checked against the reference implementation (psf-os 0.4.1 at e617126, qiskit 2.6.2, the notebook's tools):
  **31 of 31 agree.** Two of my first expected answers were wrong (my arithmetic: 80 is a multiple of 16; and I left
  out where the measurements go in the layer form); the cases were corrected, the code was not touched.

No new rule is written. No psf-os code, declared file, record or declared tool is changed.

## What was found (not fixed; the code is not taken to be right)

1. **Delays inside conditionals escape R1's limit and pricing.** `delay_record` (the 100 us limit and the seconds)
   and `cost._delay_dt` read top-level delays only; `delays_to_dt` converts top-level delays only. Seen: a 30 000 dt
   (120 us at dt 4e-9 s) delay inside a conditional gives no delay record, so neither limit nor price; a 1 us delay
   inside a conditional keeps its unit, and the grid check, which does enter conditionals, then skips it (it reads
   delays in dt only). The grid check alone enters the blocks.
2. **Two time models.** `psf-os cost` uses 2.6 + 2.69e-4 x circuits x shots (+ delays). `assemble` refuses an
   over-long job and records `qpu_seconds_model` by 3 + 0.036 x circuits + 2.7e-4 x circuits x shots (+ delays). On the
   avoid-pays try-build: 22.0 s and 23.1 s. The spec writes both; which one is the rule is home's choice.
3. **One avoid set per job in R3, two in the notebook.** `psf-os cost --avoid` treats every listed edge as avoided,
   whatever its reason. avoid-pays places G by a, b, c, e and runs W through the list on purpose, so on the
   2026-12-14 try-build `psf-os cost --avoid` gives FAIL 3 (the three W mirrors) and exit code 1. The notebook's own
   check reads the list per arm.
4. **The word and the ranking use different precision.** The edge word compares the unrounded d with 2 SE; (b) ranks
   by d rounded to 4 decimals (as written in score.json, on purpose since return 32). score.json holds only the
   rounded d and SE, so at the 2 SE boundary a reader of score.json alone cannot always get the word back.
5. **(b)'s count rounds halves to even** (Python's round): 0.25 x 170 = 42.5 gives 42; 0.25 x 2 = 0.5 gives 0. Written
   into the spec; another language's round may give 43 and 1.
6. **Two readers of a count key.** `split1014._z` reads the key as it is; `avoid_edges_v2.z_of` strips spaces first.
   They agree with one classical register (every record so far) and part when a key holds spaces (two or more
   registers).
7. **"Working coupler" includes couplers that touch a failed qubit** (on the 2026-12-12 fez record 71-72 and 72-73;
   only 32-33 is marked failed itself). R3 still fails a CZ there through the failed-qubit test, and the edge scan
   leaves such edges out; the spec defines the two separately.
8. **R5 is not light.** Its decision needs a noiseless branching simulation (at most 14 active qubits, 2^20 amplitudes
   held at once); above that the circuit is left unparked. R1 to R4 are look-ups, integer tests, counters and one
   sort. Any "light" sentence should say which rules it covers.
9. **R5's bound and its refusal are told apart by the error's text** (`feedforward._park_item` and
   `_park_likely_item` look for "changed the noiseless distribution" in the message). A specification has to name
   the two cases by condition.
10. **R3 reads past a conditional as if it were not there.** `from_circuit` skips the block and keeps placing the
    operations after it; the result is "outside the form" anyway, but the CZ after a conditional are checked at
    positions that ignore it.
11. **(e) with one share.** A qubit measured in only one of the two readout circuits is judged on that one share.
    Written into the spec as the code does it.

## For home (the gate before publication)

To make the spec usable without psf-os, two things would be needed that the code does not have; they are named here
and not written into the spec:

- **A circuit format not tied to Qiskit.** Every rule reads circuits as Qiskit objects or QPY files. A reader in
  another language needs a stated input format (OpenQASM 3 is an existing standard; psf-os does not read it today).
- **Other gate sets.** R2, R3 and R4 assume CZ as the only two-qubit gate and IBM's dt and timing constraints. For a
  device with another two-qubit gate or no dt, the rules would need a general form, which is a new idea, not a
  transcription.

## Decisions for home

1. Delays inside conditionals (found 1): leave as they are and say so in the spec, or treat them in a later psf-os.
2. Which time model is the rule (found 2).
3. Whether `psf-os cost` should take a per-circuit avoid set, or the spec should say "one avoid set per job" (found 3).
4. Whether the spec states round half to even for (b) (found 5) and one reader of count keys (found 6).
5. Whether R5 stays in the spec beside R1 to R4, marked as the part that needs a simulation (found 8).

## Checks

- `vectors.py`: 31 of 31 agree (psf-os 0.4.1 at e617126, qiskit 2.6.2, Python 3.13).
- Size numbers: counted from `results/edge-repeat-F-2026-12-12/` (fetch_in, edges/score.json, edges/avoid_edges.json,
  edges/job), `notes/drafts_2026-12-14/try_build.txt`, and `psf-os cost` on the 2026-12-14 try-build jobs (rebuilt in
  a scratch folder by the commands in that file). No speed was measured.

## Decisions (owner, 2026-12-14 01:33 CET; to be written into spec.md on its next revision)

1. Delays inside conditional blocks: the specification states the current behaviour (not counted against the 100 us
   limit or the cost, not checked against the dt grid) as a known gap; a later small psf-os version counts them. Fixing
   this is not a new idea and may be published.
2. Time: the rule is the charge formula, 2.6 + 0.000269 x circuits x shots (charged 18, 24, 29 s against 18.7, 25.2,
   30.6 s on the nights of 2026-12-11 and -12). `qpu_seconds_model` stays as a beside estimate.
3. `psf-os cost --avoid`: the specification says one avoid list per job; a per-circuit list later.
4. The count of rule (b) rounds half to even, and count keys are read with spaces removed, as the implementation does
   now, so that every past record re-scores the same.
5. R5 stays beside R1 to R4, marked as the part that needs a noiseless simulation.

Held back until the AV-1 result (new ideas, behind the gate before publication): a circuit format not tied to Qiskit,
and a generalisation beyond CZ and beyond devices with a dt.
