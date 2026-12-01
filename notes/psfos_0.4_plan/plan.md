# psf-os 0.4: plan notes (home, 2026-11-30)

Decided by the owner, 2026-11-29 and 2026-11-30. Nothing here is built yet; 0.4 comes after the sixth night and
paper 12 (the cut of 2026-11-29).

## What 0.4 holds

- The in-circuit rulers of the Ohm nights (string mirrors, readout pairs, (de), (a'), the direction) move into psf-os.
- The checks (floors, mirrors, rulers, sentinel, sealed answers, declared tests, re-scoring) are built from the start
  as a part of their own inside psf-os (a library, not a second OS), usable on circuits compiled by anyone; the
  placement (heavy-hex formulas) and the gate translation stay apart from it.
- Packaging (the owner, 2026-12-01): the checks ship as a package of their own, **psf-verify** (`pip install
  psf-verify`, `import psf_verify`), not as a module inside psf-os; psf-os depends on it. It comes in two halves that
  go together: building the check circuits (mirrors, readout pairs, rulers) beside the user's own, and recounting
  from raw counts. It does not check a job after the fact: the check circuits have to be in the same job.
  Licence AGPL-3.0 with the CLA; its own repository, TN-Holdings-LLC/psf-verify (the owner, 2026-12-01).
  The repository was created on 2026-12-01 as private, with the workplace's first build (42eacf0); it is made public
  with psf-os 0.4.

## README: collaboration on other architectures (to be added in 0.4; the owner, 2026-11-30)

The owner keeps the option of releasing psf-os under another licence later, so contributions need a contributor
licence agreement (CLA) that lets TN Holdings LLC release them under other terms as well. The CLA text itself is to be
written with care (not legal advice; a lawyer's reading is advisable) and kept in `CONTRIBUTING.md`.

Draft (English, for the README):

    ## Collaboration on other architectures

    The checks of psf-os (floors, mirrors, in-circuit rulers, sealed answers, declared tests and re-scoring) do not
    depend on the device's layout; the placement (formulas for IBM heavy-hex) and the gate translation do. We welcome
    work that pairs the checks with placement for other architectures (square lattices, trapped ions). It needs a
    backend that runs circuits as sent (no compiler pass that cancels a mirror) and returns raw per-shot counts.
    Contributions are released under AGPL-3.0 and credited in the CHANGELOG; contributors sign the contributor licence
    agreement in CONTRIBUTING.md, which also lets TN Holdings LLC offer psf-os under other licences. Papers are
    discussed case by case.
    Contact: love.os.architect@proton.me
