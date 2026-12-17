# Home's psf-os 0.4.1 environment, 2026-12-17 (home VS)

- `~/psf_zero_wsl_env_041`: Python 3.12.13, qiskit 2.6.2, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.49.0, numpy 2.5.5,
  scipy 1.18.1; psf-os e617126 (0.4.1) and psf-verify v0.1.0 on PYTHONPATH (not pip-installed). The 0.3.3 environment
  is kept as it was (qiskit 2.5.2). Copies were made from the home PC's bundles and clones, not from GitHub.
- `reproduce.py --psf-os <0.4.1> --gate-hash`: **114 of 114 SAME** (scores). **Gates 0 of 4 SAME** here, against 4 of 4
  at the workplace (Python 3.13.18): in all four, only the sentinel record `ksent_n40_D24-fold_rule.qpy` differs, in the
  one-qubit angles (320 of 7840 positions; the two-qubit gates are the same in number and order). Home gives the same
  other value with psf-os 0.3.3, qiskit 2.5.2, Python 3.14 and other hash seeds. psf-os `job.py` already notes (2026-11-18)
  that the sentinel's one-qubit synthesis differed between environments. Recorded as "this is what the home machine
  gives" (owner, 2026-12-17); the cause goes to the workplace when it has time. Guess, not measured: a machine-level
  numerical difference in the one-qubit synthesis.
- So the answers' sha256 for the next nights are taken from home's own try-build before declaring (as
  `notes/drafts_2026-12-17/before_declaring_at_home.md` already says), not from the workplace's.
- Wall night form B dry run (nothing sent): readout and wall jobs check ALL PASS; "DRY RUN: stopped before sending.";
  the wall answers' sha256 at home `c_dry_sha256.txt`.
- IBM: the saved account (name only, no key shown) is read from the new environment, with VPN off and the owner's OK;
  backends listed; no job sent (`d_ibm_account.txt`).
- The home VS's own report: `report_ja.md`; checks: `SHA256SUMS`.
