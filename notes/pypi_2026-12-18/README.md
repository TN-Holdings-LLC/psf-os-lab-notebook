# psf-verify and psf-os as PyPI packages, checked at the workplace (2026-12-18; nothing uploaded)

Home's instruction of 2026-12-18 g, on the owner's decisions of 2026-12-18 (PyPI with the 0.4.2 release, psf-verify
first; a personal account; Trusted Publishing). The workplace did not connect to PyPI, TestPyPI, GitHub or IBM (no
upload, login or registration); the build tools and the packages' dependencies were installed from PyPI's index as for
any venv. The branches: psf-verify `pypi-0.1.x` (6ada07f, from main c2c88d8), psf-os `pypi-0.4.2` (b7c182a, from
`work-0.4.2` f1b705d). Each holds a `PYPI_RELEASE_DRAFT.md`.

| check | result | file |
|---|---|---|
| build and `twine check --strict` | the sdist and the wheel of each: PASSED (4 of 4) | `packages_2026-12-18.txt` |
| what the wheels hold | psf-verify: `psf_verify/` (12 files) and the dist-info; psf-os: `psf_os/` (51 files) and the dist-info; no test data, cache, notebook record or key-like file. The sdists add the changelog, citation, contribution notes, `docs/*.md`, `examples/` and `tests/test_*.py` (setuptools' own default); not `POC/` or `vs_check/` | `packages_2026-12-18.txt` |
| a new venv, the psf-verify wheel, then the psf-os wheel with `[test,sim]` | installs (pip took numpy 2.5.5, qiskit 2.6.3, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.52.1 from the index); `psf-os --help` answers (the `readout` subcommand is not listed in the help, as on the branch: `cli.main` hands it over before argparse) | -- |
| psf-os's tests against the installed package, as the new `tests.yml` runs them (no notebook, not the slow ones, `OPENBLAS_CORETYPE=Haswell`) | 408 passed, 26 skipped, 23 deselected | -- |
| the whole suite against the installed package, with the notebook | 455 passed, 2 skipped (quimb not installed), as from the source on 2026-12-17 | -- |
| `reproduce.py` with the installed psf-os (not on PYTHONPATH) | **118 of 118 SAME** | `reproduce_installed_2026-12-18.txt` |

The tests were run from a copy of `tests/` outside the repository, with `python -m pytest`, so that `psf_os` came from
the venv's site-packages and not from the source tree.

## 2026-12-18 i: psf-verify 0.1.1, absolute README links (the owner's decisions of 04:22 CET)

psf-verify `pypi-0.1.x` b8a30ed (0.1.1; CHANGELOG "only changes for distributing on PyPI"; `psf_verify/` unchanged
since 0.1.0's release checks), psf-os `pypi-0.4.2` e691f25 (README links absolute, `tests.yml` installs psf-verify
v0.1.1); on both, the workplace VS's one sentence "... is not affiliated with or endorsed by the Python Software
Foundation" picked onto the branch. Checked again: `python -m build` and `twine check --strict` PASSED for the four
files; no link into the repository left relative in either README (grep; psf-os's 5 in-page anchors made absolute too);
a new venv with the psf-verify 0.1.1 wheel and then the psf-os wheel: psf-os's tests as `tests.yml` runs them 408
passed, 26 skipped, 23 deselected; psf-verify's tests 39 passed, 44 skipped (no notebook).
