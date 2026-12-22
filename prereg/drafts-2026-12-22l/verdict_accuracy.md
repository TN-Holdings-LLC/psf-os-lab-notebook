# DRAFT (not declared): does the checks' verdict come true? A count over past records

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22l, item 1; the owner's direction of
the same afternoon: show in numbers whether the verdict "this result can be trusted", made from the check circuits,
comes true, measured against doing nothing (no comparison with Qiskit, decision B of 2026-12-18); no device time.
**Not declared.** [OWNER] marks the open choices. No record's main numbers (the user circuits' distance from their
exact answers) have been counted for this draft; the list of nights below was made from file names and declarations
only (`notes/drafts_2026-12-22l/README.md`, L1).

## Question

On past nights where a user circuit with an exact answer ran in the same job as its check circuits, did the verdict
made from the check circuits alone (before the user circuit is compared with its answer) say correctly whether the
user circuit was close to its answer?

## The verdict from the checks (psf-verify 0.1.1, unchanged; no new threshold)

psf-verify 0.1.1 holds one rule that turns check circuits into a "reads / does not read" verdict for a user circuit:
the twin line (`psf_verify.recount.twin_row`, `psf_verify.words.READ_LINE`). The Clifford twin of the user circuit
(every RZ rounded to a multiple of pi/2, the same CZ / SX / X in the same order) has an exact answer at any size;
`r_twin = sum z e / sum e^2` over the twin's qubits, and the verdict is **SAYS READS** when `r_twin >= 1 - 1/sqrt(2)`
(0.293) and **SAYS DOES NOT READ** otherwise. The floor and the mirror give flags on qubits (`psf_verify.recount.flags`),
not a verdict on the whole result, so they are not used as the verdict here (they can be set beside, below).

## Which nights (a rule on design only)

A night enters when, by its run records' file names and its declaration:
1. a user circuit `X` has `X_twin` in the same job's `runs/` (the twin was built with the user circuit), and
2. the night's results folder holds the user circuits' exact answers (`answers/`), sealed or released before the run
   as its declaration says.

On the notebook at 98ccd72d (a scan of `results/**/runs/*_mirror.json` and `*_twin.json` names, nothing else opened),
44 nights hold user circuits with mirrors (2 156 user circuits); **one night holds twins**:

| night | date | device | jobs | user circuits with a twin | answers |
|---|---|---|---|---|---|
| `results/twin-2026-11-13` (`prereg/twin_2026-11-13.md`) | 2026-11-13 | ibm_marrakesh | 2 (XX at 91 qubits, Hubbard at 40) | 6 (3 + 3) | released before the run (the declaration) |

**The count under this rule is 6 user circuits on one night and one device.** That night's own declaration already
asked whether the twin's share follows the user circuit's (its words are in its record); a count here would repeat it
on the same 6 circuits. The choices this leaves are the owner's ([OWNER] 2 below).

## The measure of "was the user circuit close to its answer" ([OWNER] 1: one of the two, fixed before any count)

- **Candidate A, READS:** psf-verify 0.1.1's `verdict(z, e)` on the user circuit against its exact answer: READS when
  the mean square error is at most half the mean square of the answer (the same line the twin's verdict stands for,
  so the verdict and the measure speak of the same thing). Defined for every user circuit with an answer.
- **Candidate B, the 2 SE closeness of the mean:** the card's `answered` block: `|M - M_exact| <= 2 SE` of M (M the
  mean <Z> over the answered qubits). A looser and different question (the mean can be right while the pattern is not).
- Not offered: each night's declared words (FOLLOWS, AGREES, ...). They differ from night to night in what they test,
  so one table over nights would mix questions.

## What is counted (after [OWNER] 1 and 2)

- The four cells: SAYS READS and is close (hit), SAYS READS and is not (miss: trusted wrongly), SAYS DOES NOT READ and
  is not close (hit), SAYS DOES NOT READ and is close (miss: thrown away wrongly).
- The hit rate (hits / all) and the two miss rates (trusted wrongly / all SAYS READS; thrown away wrongly / all SAYS
  DOES NOT READ). SEs: binomial with circuits as the unit, p = (x + 0.5) / (n + 1), SE = sqrt(p (1 - p) / n) (the
  detection night's form). With 6 circuits these SEs are wide; no word is given to a rate.
- Beside, no word: per night, per device, per job; the doing-nothing reference (the share of user circuits that are
  close at all: what trusting every result would get right).

## Predictions

None.

## [OWNER]

1. The measure: candidate A (READS) or B (2 SE of the mean).
2. The verdict and the nights. (a) Count the 6 circuits of 2026-11-13 as a pilot, said to be one night; (b) also
   count a verdict from the mirror (for example, the mirror's mean against a line), which psf-verify 0.1.1 does not
   hold, so it would be a new threshold, set and declared before any count; (c) leave the past records and add twins
   to coming nights (device time), declaring this count for them.
3. Whether the 2 156 user circuits with mirrors but no twin enter at all (only under (b)).

## Skeleton

`notes/drafts_2026-12-22l/verdict_accuracy_skel.py` (made-up cards only; never a result).
