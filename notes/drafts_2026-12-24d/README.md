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

## Outcome (added after the runs)

- K1 PASS: the draft holds the device (ibm_kingston only), the batch, A, both lines, answers at build and no early
  stop as fez; the queue rule on kingston; its own N and words, never pooled with fez, kingston against fez beside
  only; kingston-only nights (readout job beside, then the batch, the batch not depending on it); the seconds (one
  night 24.6 s by the formula, 26.1 s by psf-os's model) against the free allowance; three [OWNER] points with
  proposals, the SE at N = 15 (0.045 / 0.094 / 0.129 at all / about 90 % / half, against 0.023 / 0.058 / 0.091 at
  N = 30) and the fourth-job way's effects.
- K2 PASS: `same_as_fez.py`: the three sections and the batch paragraph ALL SAME (`same_as_fez.txt`).
- **K3 FAIL as written:** rule 6 on the 2026-12-21 record (`results/echo-night-2026-12-21/fetch_in`) stopped at the
  queue line: kingston had 10 pending jobs at that fetch, and the rule (at most 3) stops there, so nothing would have
  been sent (PASS 1, FAIL 1, SKIPPED 6, NOT REACHED 6; `procedure_dry_1221.txt`). The rule worked as declared; the
  condition "no line FAIL" did not foresee a record whose queue stops the night. Beside, not in place of K3: rule 6 on
  the newest kingston record with 3 or fewer pending, `results/qubit-first-2026-12-20/fetch_in` (0 pending), chosen
  after the first run for that reason: PASS 8, FAIL 0, SKIPPED 6 (fetches, sends and scores), NOT REACHED 0
  (`procedure_dry_1220_beside.txt`).
- K4 PASS: on the 12-21 kingston record outside rule 6 (`try_build_1221.txt`) and inside rule 6 on the 12-20 record:
  psf-os's build check passes, `twin_check` and `hub_check --mps-steps 4` ALL PASS, the readout job's check ALL PASS;
  readout job formula 4.8 s, model 5.2 s; batch formula 19.8 s, model 20.9 s; the answers' sha256 equal fez's.
- K5 PASS: no change under `results/` and none to a declared `prereg/*.md` since 0be14b6a.
