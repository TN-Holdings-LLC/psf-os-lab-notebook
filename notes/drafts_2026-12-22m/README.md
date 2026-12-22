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

## Outcome (added after the runs)

- M1 PASS: the mirror rule (mean over the user circuit's qubits of sqrt(max(0, floor) x max(0, mirror)) >= 0.293)
  is derived in the draft from READ_LINE's definition and the mirror's construction (twice the gates) under the same
  pure-shrink picture; no past record's numbers were used. The draft says that papers 9 and 12 read mirrors against
  user circuits before, and puts that to the owner.
- M2 PASS: `twin_ride_proposal.md`. A try-build on the 2026-12-21 record (`gpu/ffxx91.py --n 33 --steps 4,8,12 --twin`,
  nothing sent): 16 circuits (3 user, 3 floor, 3 mirror, 3 twin, 1 sentinel of 4 points), psf-os model 20.9 s,
  formula 19.8 s. It cannot ride the joined demon job unchanged: its chain (80..116) holds the qubit-90 part's chain
  84..95 and its sentinel holds the demon's qubits 3 and 4; a third job on the same night is proposed. The demon draft
  is not changed.
- M3 PASS: `role_table.json` / `.md` from the run-record fields the build tools write; 36 combinations found, 34
  classed, 2 left to the owner. No raw counts or scores opened.
- M4 PASS: 6 made-up rows (`verdict_accuracy_skel_fake.txt`): mirror shrink of c0 0.3102 checked by hand; twin cells
  2 / 3 / 0 / 1, mirror cells 3 / 1 / 2 / 0, the two verdicts agree on 3 of 6.
- M5 PASS: a made-up job classed through the role table (`check_cost_skel_fake.txt`): 7 checks per 3 user circuits,
  6.3 s and 0.105 RU allocated, 7.532 s added by the formula, 12.532 s with the readout job.
- The unit price: IBM's pricing page, Pay-As-You-Go "Starts at $96 USD / minute" (USD 1.60 per second); taxes not
  stated; IBM's two pages disagree on converting RU to minutes (in `check_cost.md`).
