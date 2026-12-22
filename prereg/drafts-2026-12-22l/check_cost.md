# DRAFT (not declared): what the check circuits cost, counted from the records

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22l, item 2, changed on 2026-12-22m
after the owner's decisions (the role table written from the build tools' code; the detection night's planted arm
beside only; the unit price from IBM's published price). **Not declared.** No record has been counted for this draft;
the skeleton was tried on made-up numbers only.

## Question

On the declared nights, how large are the check circuits next to the user's own circuits, in circuits and in QPU
seconds, and how many QPU seconds does checking add to one user job?

## What is read from each record (nothing else)

- The job's manifest (`job/manifest.json`): the circuits (`pubs`, `cells`) and the shots.
- Each circuit's class, from its run record (`runs/<name>.json`: `psfos_role | psfos_job.kind | kind`, written by the
  build tool) through the role table `notes/drafts_2026-12-22m/role_table.json`: **user circuit**, **check**, **readout
  job**, **device learning**, **planted arm**, out of scope. (The manifest's own `roles` are not used: the notebook's
  night tools write `psfos_role="user"` for every circuit.) A circuit whose fields are not in the table stops the count
  for that job (an owner's case).
- The charged usage of each job, from `metrics.usage` in `job/raw_counts.json`: `value` in resource units (the current
  field) and `qpu_charge_time_seconds` (the old field; IBM's guide "Migrate to resource units" says to disregard it and
  read `value`). Both are written; the seconds line uses the old field where present, and the RU line the current one.
  A job with neither is listed as "not charged in the record" and left out (not estimated).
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
4. **Money:** delta_s x USD 1.60 (the list price per second, below).

For each night: the sums over its jobs. Beside, no word: per device, per kind of night (user2d batch, ruler night,
detection night), and the formula's seconds next to the charged seconds of the whole job.

## The unit price (IBM's published list price, read 2026-12-22)

- IBM Quantum pricing page (https://www.ibm.com/quantum/pricing; the copy read was retrieved 2026-12-21 18:50 UTC; it
  shows the "IBM Quantum products & services" page): Pay-As-You-Go "Starts at $96 USD / minute", "Billed per second of
  usage": **USD 1.60 per second** at that rate. Flex "Starts at $72 USD / minute" (minimum 400 minutes); Premium
  "Starts at $48 USD / minute" (minimum 5 200 minutes); Open free, up to 10 minutes a month.
- Currency: USD on the page; IBM's guide "Manage cost on the Pay-As-You-Go Plan"
  (https://quantum.cloud.ibm.com/docs/en/guides/manage-cost.md) says the cost limit is set in USD and the monthly bill
  is in the local currency of the IBM Cloud account.
- Taxes: none of the pages read says whether taxes are included.
- Usage unit: IBM's plans overview (https://quantum.cloud.ibm.com/docs/guides/plans-overview) says "For standard QPU
  workloads, 1 RU = 1 minute of QPU compute time" (as of November 2026); the migration guide
  (https://quantum.cloud.ibm.com/docs/en/guides/migrate-to-resource-units) says "Do not convert RUs to time. There is no
  fixed rate between RUs and time." The two do not agree; the money line here uses seconds x USD 1.60 and writes the
  RU beside, without converting (decided 2026-12-22n).
- "Starts at" is IBM's wording: the price a given account pays may differ.

## How the shapes of jobs differ

- **user2d batch jobs** (2026-11-04 to 11-14, by the scan of run-record names): each user circuit has its floor and mirror (and on 11-13 its twin) and
  the job has one ring sentinel; roles are in the manifest.
- **Ruler and window nights** (2026-11-23 to 12-01): the rulers are inside the same job; which circuits are user
  circuits and which are rulers is written per night.
- **Form B nights** (2026-12-17 onward): the readout job is a separate job; counted whole.
- **Detection nights** (2026-12-22 onward): two arms (clean and planted); no user circuit. Both arms are set beside
  (the owner, 2026-12-22m: the planted arm beside only); the readout job counted whole.
- **Nights with no user circuit** (scans, echo, demon): no user job, so no share; their seconds are set beside as
  "the price of learning the device", not as a cost per user job.

## Predictions

None.

## Decided (the owner, 2026-12-22n)

1. Floor-only nights (the `full_floor` circuits, 2026-11-13 to 11-16) are **checks**.
2. Repair circuits (`repair2d`) are **OS work**: a column of their own, beside the checks (their circuits and formula
   seconds written apart; not in the check share).
3. The price line is **USD 1.60 per second** (IBM Pay-As-You-Go list, https://www.ibm.com/quantum/pricing, read
   2026-12-22). Flex and Premium are not used.
4. RU is **not converted** to minutes: `usage.value` (RU) and `qpu_charge_time_seconds` are both written, side by side.

Still open (beside the count, not in it): the October nights' roles seen only in manifests (`off`, `tw`, `raw`, ...);
those nights hold no user circuit with a mirror and do not enter the cost table's user jobs.

## Skeleton

`notes/drafts_2026-12-22l/check_cost_skel.py` (made-up manifest and counts only; never a result).
