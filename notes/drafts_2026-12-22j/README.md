# Drafts 2026-12-22j: gpu/demon_place.py compares couplers undirected, as the rule's text says

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22j, on the owner's decision of the
same morning: `gpu/demon_place.py` follows phrases 1 and 2 of the rule's text itself. The record's couplers and its
`failed_couplers` are both put into one undirected form (sorted pairs) before they are compared; psf-os's
`Device.working_couplers()` (which compares as written) is no longer used by the rule. These conditions are committed
before the change.

## Pass conditions

J1. On the 2026-12-21 record: 472 triples listed, 414, 226, 190 left; first (2, 3, 4); next (2, 3, 16), (3, 4, 5),
    (3, 16, 23): unchanged.
J2. A made-up record (the 2026-12-21 record copied, with one failed coupler written the other way round: [32, 33] as
    [33, 32], the only failed coupler that touches no failed qubit; never stored in the notebook) gives the same
    counts and triples as the 2026-12-21 record. The code before the change gives a different answer on it (shown).
J3. Rule 6 on `prereg/drafts-2026-12-22g/demon_q90_night.md` with `results/echo-night-2026-12-21/fetch_in`: 17 lines,
    PASS 10, FAIL 0, SKIPPED 7, as in 22i; the build's `placement.json` and `answers.json` byte for byte the same as
    22i's.

## Outcome (added after the runs)

- J1 PASS: on the 2026-12-21 record the changed code prints the same lines as before (`place_before_record.txt`,
  `place_after_record.txt`): 472, 414, 226, 190; (2, 3, 4); (2, 3, 16), (3, 4, 5), (3, 16, 23).
- J2 PASS: on the made-up record ([32, 33] written [33, 32] in `failed_couplers`; kept outside the notebook) the code
  before the change kept 32-33 as working: 478, 420, 228, 192 (`place_before_madeup.txt`; the first triple still
  (2, 3, 4)). The changed code gives the 2026-12-21 record's answer, line for line (`place_after_madeup.txt`).
- J3 PASS: rule 6, 17 lines, PASS 10, FAIL 0, SKIPPED 7, every line as in 22i (`procedure_dry_demon_q90.txt`); the
  build's `placement.json` and `answers.json` byte for byte the same as 22i's.
- Not changed, noted: the build's `check` (`gpu/hyp_common.py`'s `common_checks`, shared by every draft) still asks
  psf-os's `Device.working_couplers()` whether a CZ is on a working coupler. On psf-os's records (sorted pairs) that
  is the same; on a record written by hand with a reversed failed coupler it would not flag a CZ on that coupler. The
  placement no longer depends on it.
