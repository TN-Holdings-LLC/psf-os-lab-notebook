# Drafts 2026-12-24d: the verdict-accuracy count on a second device (ibm_kingston), draft declaration

Workplace Claude, 2026-12-24; author The Architect. Home's instruction of 2026-12-24d (the owner's decision of the
afternoon): a draft that counts the verdicts of `prereg/verdict_accuracy_2026-12-24.md` on ibm_kingston (Heron r2),
with the design unchanged and only the device changed, counted apart from fez's N = 30. The declared files and the
records are not changed. These conditions are committed before any run or build.

## Pass conditions

K1. `prereg/drafts-2026-12-24d/verdict_accuracy_kingston.md` exists and holds: the device ibm_kingston only; the
    batch, measure A, the twin line, the mirror line, answers written at build and no early stop, as declared for fez;
    the queue rule (4 or more pending: no job) on kingston; the count and its words apart from fez's N = 30, the two
    devices compared beside only; a kingston-only night (the readout job, then the batch); the night's seconds by the
    formula with whether it fits the free allowance; and three [OWNER] questions (N, how to run, when to declare),
    each with a proposal and its reason, the SE at N = 15 and the effects of the fourth-job way written.
K2. By a script: the draft's batch line is byte-identical to the fez declaration's, and the sections "The measure",
    "Verdict 1" and "Verdict 2" of the fez declaration appear in the draft byte-identical.
K3. Rule 6 (`tools/procedure_dry.py`) on the draft with a recorded fetch_in that holds ibm_kingston: no line FAIL; the
    record used is written; lines SKIPPED for want of a record are listed.
K4. The try-build on that kingston record: psf-os's build check passes, `twin_check` and `hub_check --mps-steps 4`
    ALL PASS; the readout job builds and its check passes; the seconds of both (formula and psf-os model) are written.
K5. `git diff` from 0be14b6a shows no change under `results/` and none to any declared `prereg/*.md`.
