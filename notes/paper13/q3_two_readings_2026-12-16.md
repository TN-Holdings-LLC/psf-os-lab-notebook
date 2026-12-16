# Question 3's reading: where the step-wise conclusion is written, and a proposal to set the CZ-wise one beside it

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d ("paper 13: no change, report
only"). **A report and a proposal; no text is changed here.** The owner decides.

## The sentences that state the step-wise conclusion

"An irreversible process and a one-way phase are both needed" comes from the step-wise model only (a Z turn per
Trotter step). These are the places that state it, as of notebook commit e60a4cd0:

1. `notes/paper13/outline.md`, section 6, the bullet "Beside, a model check at home", lines 106 to 112: "relaxation and
   a fixed Z turn together give D different from 0, its sign set by the turn's ..." and "Read so: the device's noise
   breaks the circuits' time-reversal symmetry, an irreversible process together with a phase that turns one way
   (guess, not measured)."
2. `results/arrow-night-2026-12-09/README.md` (a record; never changed), the model bullets, lines 41 to 50, ending "So
   the night's words are read here as: on ibm_fez the device carries an irreversible process together with a phase
   that turns one way (guess, not measured) ...".
3. `prereg/arrow_phase_2026-12-11.md` and `results/arrow-phase-2026-12-11/README.md` (a declaration and a record; never
   changed): their title "Is question 3's difference a one-way phase?" asks the step-wise question; no sentence there
   states the conclusion as fact.

## What the CZ-wise computation adds (reproduced in the notebook, `notes/coherent_cz_2026-12-17/`)

With a fixed Z turn on both qubits right after every CZ, and no relaxation at all, question 3's own circuits give D below
0 at s = 1, 2, 4, largest at s = 2, the same for either sign of the turn (0.05: -0.021, -0.077, -0.019; 0.1: -0.056,
-0.113, -0.001). So under that error "both are needed" does not hold: the turn alone gives D. The two models differ in
where the turn sits (per step, symmetric in the step; per CZ, inside the compiled step), not in what kind of error it is.
s = 4's size does not fit the device (-0.085 and -0.148). Twirling the turn takes D at 0.05, s = 2 from -0.0775 to
-0.0050 (SE 0.0015).

## Proposal (for the paper's text, not the records)

- In section 6, keep the step-wise bullet as it stands and add, beside it, the CZ-wise computation as a second
  explanation, with neither chosen: "(i) per step: needs relaxation and a one-way turn together; (ii) per CZ: a turn
  alone, of either sign, gives D < 0, largest at s = 2; s = 4's size does not fit." One sentence: the test that tells
  them apart (the same circuits with and without twirling, in one job) is left to the next paper.
- Replace "Read so: ... an irreversible process together with a phase that turns one way" by a sentence that names
  both: "Either explanation breaks the circuits' symmetry under time reversal; which one, if either, acts on the device
  is not settled here (guess, not measured)."
- The records' sentences (items 2 and 3) stay as they are; the paper cites the notebook's reproduction for (ii).

`notes/paper13/outline.md` now carries (ii) beside the original bullet (marked "added 2026-12-16"), with the original
sentence left as it was; the draft (`draft.md`) is written in the proposed form, so the owner can compare.

## Applied 2026-12-17 (the owner's decision 9 of 2026-12-16)

The outline's "Read so" sentence now names both explanations (the earlier wording is quoted in place as the step-wise
model's); (i) and (ii) are labelled side by side; the draft already had that form. The records' READMEs (items 2 and 3
above) are not changed.
