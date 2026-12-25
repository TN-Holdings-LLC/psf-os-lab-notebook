# psf-os 0.4.2 on PyPI: prepared at the workplace (2026-12-25), to be tagged and pushed at home

Workplace Claude, 2026-12-25; author The Architect. Home's handover of 2026-12-25, task 2 (the owner's decision: after
the demon night). Nothing was pushed, tagged or uploaded; no GitHub, IBM or PyPI account was used (pip read PyPI's
index to install packages for the checks).

## What is prepared (psf-os bundle `psf-os_be5d621..release-0.4.2-readme.bundle` in the take-home ZIP)

Two branches on top of `pypi-0.4.2` (be5d621, home's branch):

- `release-0.4.2` (a878169): the release commit. CHANGELOG "0.4.2 (2026-12-25; after the wall, echo and demon
  nights)"; CITATION.cff `date-released: 2026-12-25`, `doi:` the all-versions DOI 10.5281/zenodo.24211404 (as
  psf-verify 0.1.1 did), the DRAFT comment removed; `.zenodo.json` "(draft, not released)" removed; README status
  "0.4.2 (2026-12-25)", a 0.4.2 entry under Releases, and the clone tags v0.1.1 (psf-verify) and v0.4.2.
- `release-0.4.2-readme` (819b40a, on top of a878169): the README's Quick start and Reproduce install by
  `pip install "psf-os[sim]"` (psf-verify comes with it from PyPI); the quick-start script still from the repository.
  Written before the tag, as psf-verify 0.1.1 did (its decision 9), because the PyPI page shows the README as tagged.
  **[OWNER]: tag this commit, or a878169** (then the README keeps "psf-verify ... is not on PyPI yet", which has been
  untrue since 2026-12-21, on the PyPI page).
- The date 2026-12-25 assumes the tag is pushed today; if later, the three dates (CHANGELOG, CITATION, README) change.
- The last known `main` (e617126) is an ancestor of be5d621, so `main` fast-forwards to either commit, unless `main`
  has moved at home since.

## Checked here (both commits)

- `python -m build`: a wheel and an sdist (`psf_os-0.4.2-py3-none-any.whl`, `psf_os-0.4.2.tar.gz`); `twine check
  --strict`: PASSED for both, for both commits.
- The wheel of 819b40a in a new Python 3.12 venv: psf-verify 0.1.1 came from PyPI as a dependency (`psf-verify==0.1.*`);
  `psf-os --help` and `psf-os readout` answer; `psf_os.__version__` 0.4.2, `psf_verify.__version__` 0.1.1; the wheel
  holds `psf_os/` (51 files) and its dist-info only.
- The tests against the installed wheel (a copy of `tests/` run outside the source tree, CI's selection `-m "not
  slow"`, with `qiskit-ibm-runtime` installed as `[sim]` gives it): **408 passed, 26 skipped, 23 deselected**. A first
  run without `qiskit-ibm-runtime` failed in `test_chain.py` (the module missing), which is CI's `[sim]` extra.
- The lab notebook's `reproduce.py` (at 0fcccdd9) against the installed wheel of 819b40a (qiskit 2.6.3, as pip chose;
  numpy 2.5.5, qiskit-aer 0.18.4): **136 of 136 SAME** (`reproduce_042wheel.txt`).

## The GitHub Release text (to paste; English)

Title: `psf-os 0.4.2`

> The first psf-os release on PyPI: `pip install "psf-os[sim]"` (psf-verify 0.1.1 comes with it).
>
> - Delays inside control-flow blocks are counted: rewritten in dt, held to the 100 µs limit, priced and checked
>   against the time grid; a branching block counts its longest branch.
> - The job's length limit is tested on the charge formula plus a margin per device taken from the recorded charges
>   (ibm_fez 2 s, ibm_kingston 4 s, ibm_marrakesh 11 s, others 11 s).
> - `psf-os readout build | score | list`: the small readout job, its per-qubit shares, and reason e added to a scan's
>   avoid list (a rule written after data were seen: for placing circuits only).
> - The wait-parking decision runs on matrix product states above 14 active qubits (exact, the same branches).
> - `psf-os cost`: count keys read one way, `--avoid-per-circuit`, and `--kak` (the least CZ per two-qubit block).
>
> Every committed result in the lab notebook re-scores the same (`reproduce.py`). Details: CHANGELOG.md.
> Not affiliated with or endorsed by the Python Software Foundation.

## The checklist before and after the tag (from psf-verify 0.1.1's day, `notes/pypi_2026-12-21/`)

Before:
1. PyPI's pending publisher for psf-os (project `psf-os`, this repository, workflow `publish.yml`, environment
   `pypi`) is still registered on the owner's account (registered 2026-12-19; a pending publisher does not reserve the
   name until the first upload).
2. GitHub: the environment `pypi` exists and requires the owner's approval.
3. Home takes the bundle; `main` fast-forwards (or merges) to the chosen commit; optional at home: build, `twine check
   --strict`, install the wheel in a new venv and run the tests (done here, above).
4. Push `main`; tag `v0.4.2` on it; push the tag (VPN ON).

During:
5. Actions, `publish`: build (with `twine check --strict`), then it waits for the `pypi` environment's approval;
   approve under "Review deployments"; the upload by Trusted Publishing.
6. Look for a Node 20 warning in the run's log (upload-artifact v6 and download-artifact v7 were raised for Node 24;
   checkout, setup-python and gh-action-pypi-publish were not looked up).

After:
7. https://pypi.org/project/psf-os/0.4.2/: version 0.4.2; two files (sdist and wheel); the README's links open; the
   repository and changelog links marked as verified; no "not on PyPI yet" if 819b40a was tagged.
8. New venv: `pip install "psf-os[sim]"`; `python -c "import psf_os, psf_verify; print(psf_os.__version__,
   psf_verify.__version__)"` gives 0.4.2 0.1.1; `psf-os --help` answers.
9. GitHub Release "psf-os 0.4.2" from `v0.4.2` (text above); Zenodo's GitHub link (zenodo.org/account/settings/github/,
   the psf-os switch ON) makes the version DOI; CITATION's `doi:` stays the all-versions DOI.
10. If something went wrong before the upload: fix and run the same tag's job again. A version once uploaded can never
    be reused: a bad upload is yanked and 0.4.3 is released.
