# The mirror at 12 steps: a look beside the count (home, 2026-12-27)

**Beside, not declared, no word.** Written while the declared count stands at 12 of 30 on ibm_fez and 9 of 30 on
ibm_kingston. It changes nothing in the declared count: the mirror line, the twin line, A, the 30 circuits and the four
cells stay as declared in `prereg/verdict_accuracy_2026-12-24.md` (with the addendum) and
`prereg/verdict_accuracy_kingston_2026-12-25.md`. It reads only the committed `vt/verdict_scores.json` of the seven
batch nights (no raw count reopened, no calibration number). Table: `mirror_vs_A_table.txt`.

## What was seen

- On ibm_fez the mirror said DOES NOT READ at 12 steps on all four nights. A said DOES NOT READ only on 2026-12-24
  (MSE / mean square 0.506, just over 0.5); on the other three nights A said READS (0.395 to 0.424), so the mirror threw
  away wrongly three times. At 4 and 8 steps the mirror agreed with A on all four nights.
- On ibm_kingston the mirror said READS at all depths on all three nights, as A did.
- **The mirror's shrink falls short of the user circuit's own shrink, more so the deeper the circuit, on both devices.**
  s / A.r (mean over nights): ibm_fez 0.84, 0.75, 0.64 at 4, 8, 12 steps; ibm_kingston 0.94, 0.78, 0.69. The twin
  stays near the user circuit at every depth (twin r / A.r between 0.91 and 1.12).
- So the 12-step pattern is not fez's alone: the mirror reads low on both devices. On ibm_kingston the user circuit's
  A.r at 12 steps is about 0.58 to 0.64, so even a mirror reading at about two thirds of it (0.40 to 0.45) stays over
  the line (0.293). On ibm_fez A.r at 12 steps is about 0.30 to 0.39, close to the line, and two thirds of it
  (0.20 to 0.26) falls under.

## A guess, not measured (推測（測っていない）)

- The mirror rule rests on the pure-shrink picture: the mirror passes the gates twice, so its <Z> is f g^2 and
  sqrt(floor x mirror) = f g. The table says the mirror loses more than g^2 relative to the user circuit, and the gap
  grows with depth. Errors that the user circuit's pattern does not show as a shrink (a bend, a phase that leaves the
  pattern's sign) but that the mirror's return to |0> does feel would do this; so would errors that grow faster than
  the CZ count when U and U-dagger are run back to back. The declaration's own caveat names this direction
  (`psf_verify.words.CAVEAT`; the mirror's docstring).
- If so, the mirror's verdict is cautious by construction where the user circuit sits near the line, and the place
  where that shows is a deep circuit on a device whose A.r at that depth is near 0.29.

## What this does not do

- No rule changes for the coming nights of these two declarations. Any new mirror rule (for example one with a depth
  term) would be a new declaration, fixed before its own nights' data, with these seven nights set beside as
  retrospective only, as the 2026-12-24 declaration did for the past records.
- The words come when the 30 circuits per device are pooled, as declared.
