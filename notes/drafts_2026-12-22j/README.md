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
