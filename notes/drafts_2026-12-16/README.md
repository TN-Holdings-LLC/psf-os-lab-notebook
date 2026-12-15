# Workplace drafts, 2026-12-16: the wall night in two forms, and the home 0.4.1 environment

Home's instruction of 2026-12-16, items 1 and 2. Nothing declared; no declared file, record or tool changed.

## The wall night: forms A and B

| | A (`prereg/drafts-2026-12-16/wall_night_A.md`) | B (`wall_night_B.md`) |
|---|---|---|
| jobs | the wall (6 circuits x 4 000 shots) | the small readout job (2 x 4 000, `gpu/readout_pre.py`, unchanged) first, then the wall |
| seconds (formula / psf-os model) | 9.1 / 9.7 | 13.9 / 14.9 (4.8 / 5.2 more) |
| queue checks | one | one before each job (a second fetch before the wall) |
| what the readout job changes | - | nothing: no word, not the chain, not the circuits; the chain's 12 readout shares are listed beside the score |
| rule 6 (`procedure_dry_A.txt`, `_B.txt`) | PASS 4, FAIL 0, SKIPPED 3 | PASS 7, FAIL 0, SKIPPED 6 |
| run script draft | `run_wall_A.sh` | `run_wall_B.sh` (no wall job unless the readout job was collected; writes `beside_readout.txt`) |

- Both keep the owner's form: chain 84..95, depth 3, J dt = pi/4, Delta = 1, 6 circuits x 4 000 shots; psf-os 0.4.1,
  psf-verify 0.1.0, qiskit 2.6.x. [DATE] and [COMMIT] blank.
- Try-build (`try_build_AB.txt`) on `results/avoid-pays-2026-12-14/fetch_in` with psf-os 0.4.1 and qiskit 2.6.2: the
  wall 6 of 6 PASS (answers sha256 754ec343...), the readout job 2 of 2 PASS. B's beside list, as an example from the
  2026-12-14 readout job: the chain's smaller share 0.964 at the lowest (qubit 87).
- Run scripts (`dry_run_scripts.txt`): both dry runs end "stopped before sending" with the notebook put back; the
  stops for a psf-os that is not 0.4.1, a missing declaring commit and a missing psf-verify were tried and stop. The
  qiskit 2.6.x stop was not tried here. No git network line in either.

## The home 0.4.1 environment

`VSクロードへの指示_0.4.1環境.md`: a new venv beside the old one (the old one is not touched), the versions of the
workplace's 12-15 re-score (qiskit 2.6.2, qiskit-aer 0.18.4, numpy 2.5.5, scipy 1.18.1; qiskit-ibm-runtime 0.49.0
first, 0.52.1 if pip refuses), psf-os 0.4.1 and psf-verify 0.1.0 on PYTHONPATH, checks (versions, five re-scores
SAME, the wall's dry run), and the saved IBM account checked by name only.
