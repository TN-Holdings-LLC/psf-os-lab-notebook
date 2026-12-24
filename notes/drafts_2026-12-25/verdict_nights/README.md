# Which nights can carry fez's verdict batches 2 to 10 (2026-12-25)

Workplace Claude, 2026-12-25; author The Architect. Home's handover of 2026-12-25, task 3. Reading only: no
declaration, record or tool is changed. Batch 1 of 10 ran as the third job of the 2026-12-24 demon night.

## What the declaration says (`prereg/verdict_accuracy_2026-12-24.md`, quoted)

- Section heading: "Which nights (the owner's decision 2 of 2026-12-22n: a third job on the same night)".
- "Coming nights that carry the batch below as **a third job of the night** (after the night's own jobs; built on the
  night's first fetch's record), from the first such night after this draft is declared."
- Device procedure: "On a night that already runs its own jobs, these lines come after them; the first fetch's record
  is the night's own (OUT/fetch_in), and a fetch of its own reads the queue again before this job".
- The procedure's second line: `DEV=ibm_fez`.
- "If a night carries more than 3 user circuits (a change of batch), only a new declaration can count them."

## Nights inside the declaration

1. **The second detection night** (`prereg/drafts-2026-12-24/detect_night2.md`, not declared yet; after the tool
   fixes and `gpu/detect_night2.py`): on ibm_fez, its own jobs are the small readout job and the one detection job
   (34 circuits), so the batch would be the third job, as on the demon night. Inside the declaration as written.
   Seconds: about 49.6 s for the night's own jobs (the draft's estimate) + 19.8 s for the batch.
2. **Any other fez night with jobs of its own**, declared later: the batch after them, the same way.

## Nights outside it, or not clear

- **A kingston night** (kingston-only nights of the kingston draft, or any other night on ibm_kingston): outside. The
  fez procedure fixes `DEV=ibm_fez`; batches on kingston can be counted only by the kingston declaration
  (`prereg/drafts-2026-12-24d/verdict_accuracy_kingston.md`, not declared), apart from fez's 30.
- **A fez night of the readout job and the batch only**: [OWNER]. The declaration speaks of "a third job of the night"
  and "a night that already runs its own jobs". If the small readout job counts as the night's own job, the batch is
  that night's second job, not its third; the words "third job" do not fit. The workplace reading: **not inside the
  declaration as written**; such nights would need a new declaration (or an addendum declared before their first
  night) saying that a night of the readout job and the batch only may carry a batch, counted into the same 30 or
  apart. The design (batch, A, lines, N = 30, no early stop) need not change.

## What this means for the count (推測（測っていない）, a plan, not a measure)

With only fez nights that have jobs of their own, the count reaches 30 after 9 more such nights. No fez night after
the second detection night is planned in the notebook today, so without a new declaration the count may wait long.
