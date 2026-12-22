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

## Outcome (added after the runs)

- Item 1 (before this README): the six `reproduce.py` entries gave 6 of 6 SAME on a made-up record (`sim_detect.py`
  counts, never a result; the record not committed), and rescoring in place left 112 files byte for byte the same.
  The arms' `avoid.json` is not an entry: its "source" path differs in reproduce.py's temporary copy (checked: the only
  differing key).
- Q1 PASS: the exact difference between the two signs at most 6.7e-16.
- Q2 PASS: rule 6 on form 1, 13 lines, PASS 7, FAIL 0, SKIPPED 6; chain 84..95; the eps = 0 answer equals the echo
  night's `echo_t1_none_none_e0` (and +pi/16 on 90 equals `echo_t1_rz_middle_e1o16`).
- Q3 PASS after one harness fix: the first rule-6 run on form 2 failed at a separate `unride` line (it needs the
  counts); `unride` is now run by `q90_rz.py score OUT/q90 --unride OUT/ride OUT/demon` (one procedure line), and rule
  6 gave 17 lines, PASS 10, FAIL 0, SKIPPED 7. On made-up counts, both parts' `score.json` after `unride` are byte for
  byte the same as each part scored on its own. A second fix on the way: psf-os takes one shot count per job, so the
  q90 part's default shots became 4 000 (the demon's) for both forms.
- Q4: form 1, readout 4.8 s + q90 23.0 s; form 2, readout 4.8 s + joined job 31.7 s (the demon alone 11.2 s).
- D1 PASS (13 lines, FAIL 0; run before this README). D2: `demon_check.md`.
