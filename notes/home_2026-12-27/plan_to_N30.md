# The plan to N = 30 (home, 2026-12-27)

Nothing here changes a declaration: the nights, circuits, rules and stops are those of
`prereg/verdict_accuracy_2026-12-24.md` with `prereg/verdict_accuracy_addendum_2026-12-25.md` (ibm_fez) and
`prereg/verdict_accuracy_kingston_2026-12-25.md` (ibm_kingston), all in f5bd0062.

## Where the count stands

| device | batches done | circuits counted | batches left | circuits left |
|---|---|---|---|---|
| ibm_fez | 4 (12-24, 12-25, 12-26, 12-27) | 12 of 30 | 6 | 18 |
| ibm_kingston | 3 (12-25, 12-26, 12-27) | 9 of 30 | 7 | 21 |

## How each night runs (unchanged)

- One fez night (`notes/drafts_2026-12-25b/run_vt_fez.sh`) and one kingston night (`run_vt_kingston.sh`) per evening,
  DECL=f5bd0062, form B: the small readout job, then the batch (16 circuits; formula 4.8 s + 19.8 s = 24.6 s a night).
- The queue rule as declared: 4 or more pending jobs on the night's device stops the night; a stopped try is kept in
  the night's record (`stopped_<date>/`), and the night runs again on a later try.
- The record of each evening: a neutral commit (the records, `reproduce.py` entries rescored SAME), then the home VS
  second hand, then the commit with numbers; pushed from home.

## The schedule (if every night runs on its first try)

| evening | ibm_fez batch (circuits after) | ibm_kingston batch (circuits after) |
|---|---|---|
| 2026-12-28 | 5 (15) | 4 (12) |
| 2026-12-29 | 6 (18) | 5 (15) |
| 2026-12-30 | 7 (21) | 6 (18) |
| 2026-12-31 | 8 (24) | 7 (21) |
| 2027-01-01 | 9 (27) | 8 (24) |
| 2027-01-02 | 10 (30): fez complete | 9 (27) |
| 2027-01-03 | | 10 (30): kingston complete |

A stopped night shifts that device's remaining rows by one evening.

## Device time

13 nights x 24.6 s by the formula, about 5.3 minutes (the seconds charged run a little over the formula). The open
plan's remaining time is read on the dashboard before each evening; if it would not cover the rest, the owner decides
before any night is sent.

## When each device reaches 30

- The words of the declaration on the 30 circuits of that device: the four cells, the twin's and the mirror's rates,
  the doing-nothing reference, as declared. ibm_fez and ibm_kingston each get their own words; they are never pooled.
- The home VS second hand on the pooled count, the same way as on every night.
- Beside, set apart from the words: `mirror_12_steps.md` (this evening) brought up to the 30 nights' numbers.

## After 30 (each a decision for the owner, none taken here)

- Whether to declare a new mirror line (for example with a depth term), fixed before its own nights' data, the 30
  nights beside as retrospective only.
- Whether to write B's SE in a declaration. B is beside and carries no word; the records compute it as psf-verify's
  card does (qubits taken as independent, `psf_verify.recount._card`), and the second hand also shows an SE per shot
  beside. The two disagreed on 2 of 21 B's so far (2026-12-26 kingston 4 steps, 2026-12-27 kingston 12 steps).
- What goes into a product's specification from the words (outside this notebook).

## Decided by the owner (2026-12-27, evening), for after 30

- **Output-only changes to the night's tools, all together after both devices reach 30** (no verdict changes; each
  followed by a full `reproduce.py` rescore and a rule-6 dry run before use): local paths written as `~` at the one
  place files are written; a list in each record of what was left out and what was added; the copy offset in
  `build.json`; a flag when the readout job and the main job ran on different calibration times (times only, no
  calibration number); the unrounded d kept beside the rounded one.
- **For the next declarations** (after the words on 30): B's SE (qubits as independent, per shot, or both); a mirror
  line with depth, if any; the detection night's coupler rule read on both sides; what the card's `agrees` field is.
- **A declaration's first line:** from the next declaration on, when a draft is declared its first line is changed to
  "Declared on <date> (the commit that adds this file)"; the check against the draft becomes "the same bytes but the
  first line". Declarations already made keep their first line as committed.
