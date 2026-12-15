# Workplace drafts, 2026-12-15: the wall night in declaration form for psf-os 0.4.1

Home's instruction of 2026-12-15, item 2. Draft: `prereg/drafts-2026-12-15/wall_night.md` (not declared; [DATE] and
[COMMIT] blank). The 2026-12-07 draft and `gpu/wall_night.py` are not changed; the form is the owner's (chain 84..95,
depth 3, J dt = pi/4, Delta = 1, 6 circuits x 4 000 shots).

## Files

- `try_build_wall.txt`: the build on the latest ibm_fez record (`results/avoid-pays-2026-12-14/fetch_in`) with psf-os
  0.4.1 (e617126) and qiskit 2.6.2: chain 84..95, 6 of 6 PASS, answers sha256 754ec343..., 9.1 s by the formula
  (psf-os model 9.7 s); `psf-os cost` with the 2026-12-12 list as the avoided set: 660 CZ on 11 edges, edge layers PASS
  6; the same gates as a psf-os 0.3.3 build (gate hash 7f58615b24a51417); a planted fault (one CZ removed) FAILs;
  made-up counts score end to end.
- `procedure_dry_workplace.txt`: rule 6 on the draft's device procedure: PASS 4, FAIL 0, SKIPPED 3.
- `run_wall_version_lines.sh`: a proposal for the version checks of home's run script (psf-os 0.4.1 at e617126 or
  5343b0f, psf-verify importable, qiskit 2.6.x). Checked once here: syntax, and the checks pass with psf-os 0.4.1 and
  qiskit 2.6.2. No git network step.

## [OWNER] points (in the draft; the form is not changed)

- 84..95 touches no listed edge of the 2026-12-07, 2026-12-12 or 2026-12-14 lists and holds no low qubit of any of
  them; qubit 83 (readout-low on 2026-12-14) is its neighbour and takes no gate.
- A small readout job first, as avoid-pays had: it would add 4.8 s (13.9 s in all) and a second job, and with the
  chain fixed it would only be read beside.
