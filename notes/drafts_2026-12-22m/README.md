# Drafts 2026-12-22m: the verdict-accuracy and check-cost drafts after the owner's answers to 22l

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22m. The owner's decisions of the same
afternoon: the measure is A (psf-verify 0.1.1 READS; B beside only); nights by (c) (twins added to coming nights, the
count declared before; a mirror verdict fixed and declared now, before any coming night's data, and counted beside the
twin verdict; the 44 past nights and 2026-11-13 set beside as retrospective, no words); cost: the role table written
from the build tools' code, the detection night's planted arm beside only, the unit price from IBM's published price.
No raw counts and no scores are opened today; skeletons are tried on made-up numbers only. Committed before the
changes.

## Pass conditions

M1. The mirror verdict rule is written in `prereg/drafts-2026-12-22l/verdict_accuracy.md` with its derivation from
    published definitions only (psf-verify's READ_LINE, the mirror's construction U then U-dagger, the floor), and says
    whether it leans on any past record's numbers.
M2. The proposal for twins on coming nights (`notes/drafts_2026-12-22m/twin_ride_proposal.md`) gives which circuits,
    how many, and the seconds added by the job formula; the demon draft is not changed.
M3. The role table (`notes/drafts_2026-12-22m/role_table.json` and `.md`) is written from the fields the build tools
    write into run records (`psfos_role`, `psfos_job.kind`, `kind`), with the code that writes them named; no raw
    counts or scores are opened.
M4. `verdict_accuracy_skel.py` (updated) on made-up cards gives, from floor, mirror and twin values, both verdicts and
    the four cells for each, checked by hand on a small case.
M5. `check_cost_skel.py` (updated) reads the role table and classifies a made-up job's circuits by their run records;
    it reads the current usage field (`usage.value`, resource units) and the old seconds field; checked by hand.
