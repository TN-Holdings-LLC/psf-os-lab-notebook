# DRAFT (not declared): what the check circuits cost, counted from the records

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22l, item 2; the owner's direction of
the same afternoon (the cost of checking, in numbers; against doing nothing). **Not declared.** No record has been
counted for this draft; the skeleton was tried on made-up numbers only.

## Question

On the declared nights, how large are the check circuits next to the user's own circuits, in circuits and in QPU
seconds, and how many QPU seconds does checking add to one user job?

## What is read from each record (nothing else)

- The job's manifest (`job/manifest.json`): the circuits (`pubs`, `cells`), the shots, and each circuit's role.
  - Where the manifest holds `roles` (psf-os user2d jobs: `user`, `floor`, `mirror`, `twin`, `sentinel`), a circuit is
    a **check** when its role is not `user`.
  - Where it does not (nights built by notebook tools: rulers, arms, scans), the role of each circuit family is
    written in a table in the declaration before counting ([OWNER] 1), from the night's own declaration.
- The charged seconds of each job: `metrics.usage.qpu_charge_time_seconds` in `job/raw_counts.json`. A job without it
  is listed as "not charged in the record" and left out of the seconds (not estimated).
- The small readout job of form B (`pre/`), where the night has one: counted **whole** as checking (it serves no user
  circuit).

## The numbers

For each job with user circuits:
1. **Circuit share:** n_check / n_user, and n_check / n_total.
2. **Seconds share, by allocation:** the job's charged seconds split in proportion to circuits x shots (a job has one
   shot count in psf-os, so in proportion to circuits): s_check = S x n_check / n_total.
3. **Added seconds, by the formula:** the formula the notebook uses for jobs, 2.6 s + 0.000269 s x circuits x shots,
   splits into a fixed part per job and a part per circuit-shot. Checking adds only the second part:
   delta_s = 0.000269 x n_check x shots, plus the readout job's charged seconds where there is one. The fixed 2.6 s is
   the user job's own (a job is sent anyway).
4. **Money:** delta_s x [UNIT PRICE PER QPU SECOND, blank]. The price is not written in this draft.

For each night: the sums over its jobs. Beside, no word: per device, per kind of night (user2d batch, ruler night,
detection night), and the formula's seconds next to the charged seconds of the whole job.

## How the shapes of jobs differ ([OWNER] 2)

- **user2d batch jobs** (2026-11-04 to 11-14, by the scan of run-record names): each user circuit has its floor and mirror (and on 11-13 its twin) and
  the job has one ring sentinel; roles are in the manifest.
- **Ruler and window nights** (2026-11-23 to 12-01): the rulers are inside the same job; which circuits are user
  circuits and which are rulers is written per night.
- **Form B nights** (2026-12-17 onward): the readout job is a separate job; counted whole.
- **Detection nights** (2026-12-22 onward): two arms (clean and planted); the planted arm is a test of the checks, not
  a cost a user would pay. Proposed: count only the clean arm's check circuits as cost, and set the planted arm beside.
- **Nights with no user circuit** (scans, echo, demon): no user job, so no share; their seconds are set beside as
  "the price of learning the device", not as a cost per user job.

## Predictions

None.

## [OWNER]

1. Who writes the role table for nights whose manifests hold no roles, and whether a circuit whose role cannot be told
   from the declaration is left out or counted as a check.
2. The detection nights' planted arm: beside only (proposed), or counted.
3. The unit price for the money line, and its source.

## Skeleton

`notes/drafts_2026-12-22l/check_cost_skel.py` (made-up manifest and counts only; never a result).
