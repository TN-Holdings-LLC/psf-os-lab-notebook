# DRAFT (not declared): the t = 3 lean with every wait made at least twice as long, ibm_fez (Heron)

Workplace Claude, 2026-12-04; author The Architect. Home's instruction 2026-12-04b, draft 2. **Not declared**; the
choices marked [OWNER] are open. Tool: the new `gpu/wait2x.py` (build, check); no declared tool is changed. psf-os
0.3.3 (e652257); everything not said to differ is the DD night's second declaration
(`prereg/ohm_ruler_dd_night_2026-12-03b.md`).

## Why

On the DD night, DQ1 read NO CHANGE SEEN: DD moved the t = 3 lean by -0.003 ± 0.016 (2 paired SE) in (de) and by
-0.002 ± 0.011 in the raw W excess. That points away from the kind of wait DD removes. Making the waits longer asks the
other side: if the lean grows with the waits, it lives in them in a form DD does not reach (relaxation, for
example); if it does not move, the waits are not where it lives.

## Circuits (350 = 175 + 175, interleaved)

- Arm "original": build5's 175 circuits, as on the DD night (`--pairs-t 1:7 3:7 4:9`, the sealed 9-pair answers).
- Arm "wait 2x": every circuit stretched so that each idle window that the DD tool finds lasts at least twice as long;
  the gates are unchanged. `wait2x.py build` writes each copy as `<name>_l2` (so that psf-os's name order puts every
  copy right after its original) [OWNER: the rule below].

**How the waits are stretched, and what it does.** A delay as long as the window only fills it: on the first
try-build the schedule did not move and the idle time stayed 514 216 dt. A wait ends when the operation that closes
it starts, so lengthening it moves that operation and every qubit it touches. The copy is built on a new schedule:
each operation starts as early as it can, in the original's order, with the gap between two consecutive operations
of a qubit at least twice the original window there. On every qubit, from its first operation other than a barrier to
its last, the gap before each operation is written as a delay. On the try-build (the DD night's record):

| | original | wait 2x |
|---|---|---|
| idle dt in the DD tool's windows (12 644 windows) | 514 216 | 1 046 256 (2.03 times; every window at least 2) |
| idle dt in windows the copy newly makes (17 761) | - | 488 818 |
| idle dt in all | 514 216 | 1 535 074 (2.76 to 3.69 times per circuit, median 2.86) |
| circuit length, summed over the 175 | 159 437 dt | 227 309 dt |

The new windows come from partners: an operation that waits longer makes its partners wait. The question is then
"longer waits", not "exactly doubled waits"; the ratios are written beside [OWNER: accept this, or ask for a rule that
stretches only the original windows (it cannot hold every window at exactly twice, because a two-qubit gate ends the
waits of both its qubits at one time)].

**Pre-run check** (`wait2x.py check`, also at the end of build), every copy against its original: only cz, rz, sx, x,
delay, measure, barrier; only delays added (the same count of every other operation, and the same multi-qubit
operations, measurements and barriers in the same order per qubit with the same one-qubit products between them,
gpu/ohm_ruler_dd.py's same_unitary); the same qubits; every delay on the time grid and at least min_length; scheduled
as late as possible again, every original window at least twice as long. On the try-build: 172 of 172 pairs PASS
(350 circuits). Planted faults each FAIL: half the delays removed (38 windows under twice), an extra x (operations),
a 1 dt delay (grid), a delay on an idle qubit (qubits).

## Job and seconds (rule 2: the delays' term included)

| circuits | shots | 2.6 + 0.000269 x circuits x shots | with shots x the circuits' delays | psf-os model |
|---|---|---|---|---|
| 350 | 1 000 | 96.7 s | 97.3 s | 110.7 s |

The longest delay sum on one qubit of one circuit is 10.4 µs (under psf-os's 100 µs limit).

## Predictions

On the original arm, the DD night's ODD-1 and ODD-2 again, word for word [OWNER]. None on the stretched arm or on the
difference.

## Beside question (read by the rule written here; never a verdict)

**LQ1, the t = 3 lean with longer waits:** per ruler of (de) and the raw W excess (the DD night's DQ1 rulers; (d)
beside), R2 = the mean over A0, A1, A2 of d with the waits stretched minus d in the original, **read by the paired
SE** (home's instruction: from the start in the paired form): per pair the difference of the two arms' per-pair
values, its scatter over the pairs, with each arm's extra shot-noise term in quadrature, as
`notes/dd_night_2026-12-03/paired_beside.py`. Words: LEAN LARGER WITH LONGER WAITS / LEAN SMALLER WITH LONGER WAITS
beyond the width, NO CHANGE SEEN within it. The direction is not predicted. Width: R2 pools 21 pairs (7 per arm), 2 SE;
R1 beside per cell (7 pairs) with rule 4's t quantile 2.447 [OWNER].

Beside, no word: the t = 4 |0> mirror per qubit (101 to 104 included), every ruler's difference, the ratios above.

## Still to write before a declaration

- The score step: the arms split as `ohm_ruler_dd.py score` does (with the suffix `_l2`), score5 on each, unchanged,
  and the paired reading above with its words (a new tool; the DD night's `paired_beside.py` read only).
- Rule 6 on the procedure.
- Dry runs: without noise the copy is the identity on every state (same_unitary above); a noisy simulator holds no
  idle noise unless written as a delay, which the copy does write, so its difference is for reference only.

## Device procedure (draft; rule 6 not yet run)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/ohm_ruler_night5.py build5 OUT/fetch_in/$DEV/dev OUT/base ANSWERS_SEALED OUT/base_answers --pairs-t 1:7 3:7 4:9
python gpu/ohm_ruler_night5.py check5 OUT/base OUT/base_answers
python gpu/wait2x.py build OUT/base OUT/fetch_in/$DEV/dev OUT/l2
python gpu/wait2x.py check OUT/l2 OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/l2/job ; python -m psf_os collect --job OUT/l2/job --wait-min 20
```

Try-build: the DD night's build5 folder, unzipped (`results/dd-night-2026-12-03b/base`), and its device record:
`notes/drafts_2026-12-04/wait2x_try_build.txt`.

## Limits

- Longer waits also move the gates relative to each other in time: anything that drifts within a circuit's length
  changes too; the arms share the night, not the timing inside a circuit.
- The stretched arm's waits are written as delays; how the device schedules around them is not known from here
  (guess, not measured: as written, since every qubit's operations are chained by delays from its first to its last).
- One night, one device.
