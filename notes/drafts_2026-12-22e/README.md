# Drafts of 2026-12-22e (pass conditions written before the builds of items 2 and 3)

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22e. Item 1's files (record
template, reproduce entries, rescore commands) are in this folder and were tried before this README; the conditions
below are for items 2 and 3 and are committed before their builds.

## Item 2: the qubit-90 test, two forms (tool `gpu/q90_rz.py`, new; echo_night.py imported read only)

Q1. The exact difference P(all 0 | +eps) - P(all 0 | -eps) is 0 for every place and eps (an rz insertion between U and
    U-dagger gives |<psi| Rz(eps) |psi>|^2 = cos^2(eps/2) + sin^2(eps/2) <Z_j>^2, even in eps); `check` confirms it to
    1e-12 on the built circuits' exact answers.
Q2. Form 1 (alone): rule 6 on `prereg/drafts-2026-12-22e/q90_rz_alone.md` with `results/echo-night-2026-12-21/fetch_in`:
    no line FAIL; the chain is 84..95 and the circuits are the echo night's depth-1 U (the same answers for eps = 0 as
    the echo night's `echo_t1_none_none_e0`).
Q3. Form 2 (riding the demon night): rule 6 on `prereg/drafts-2026-12-22e/q90_rz_ride_demon.md` with the same record:
    no line FAIL; the joined job holds the demon's 8 circuits and the q90 circuits; `unride` on made-up counts gives
    back each part's counts in the shape its own scorer reads, and both scorers run on them (made-up, never a result).
Q4. The seconds of each form are written (formula with the delays' term).

## Item 3: the demon draft on the current record

D1. Rule 6 on `prereg/drafts-2026-12-07/demon_night.md` with the echo night's record: no line FAIL (run before this
    README; written into the outcome as it came out).
D2. The list of points that do not fit the tools and rules changed since 2026-12-07 is written; nothing in the draft
    is changed.
