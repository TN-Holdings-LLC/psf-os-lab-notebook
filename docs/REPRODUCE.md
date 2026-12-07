# Reproduce the records without IBM

These steps re-score every device result in this notebook from its committed raw counts, with the committed scorers,
and compare with the committed scores. No IBM account and no device are needed. If you try them, we would like to
hear what came out (below), whatever it is.

## 1. Environment

- Python 3.11 or later, git, and a few GB of free disk (the notebook holds the raw counts of every night).
- Clone both repositories side by side, **with git** (not as ZIP downloads: a few results are scored with the scorer
  of an earlier commit, which `reproduce.py` takes from the git history):

```
git clone --branch v0.1.0 https://github.com/TN-Holdings-LLC/psf-verify
git clone --branch v0.4.0 https://github.com/TN-Holdings-LLC/psf-os
git clone https://github.com/TN-Holdings-LLC/psf-os-lab-notebook
python -m venv venv               # needed on Ubuntu 24.04 and similar: a system pip refuses to install
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install ./psf-verify "./psf-os[sim]"
```

psf-os 0.4 depends on psf-verify 0.1, which is not on PyPI yet: it is installed from its clone first. With psf-os 0.3.3
(tag `v0.3.3`), psf-verify is not needed.

## 2. Run

```
cd psf-os-lab-notebook
python reproduce.py --psf-os ../psf-os
```

It prints one line per result, `SAME` (every number equal to 1e-9), `DIFFERENT` (with the first key that differs) or
`FAILED`, and at the end `N of M reproduced`.

With psf-os 0.4.0 and psf-verify 0.1.0 (2026-12-02, a 4-vCPU Linux machine, this notebook at 1b378fe6, with
`--gate-hash`): **100 of 100 reproduced**, and the rebuilt gates the same in 4 of 4.

What we got on 2026-12-01, from a fresh virtual environment on a 2-CPU Linux machine (Python 3.13, qiskit 2.6.2,
qiskit-aer 0.18.4, psf-os 0.3.3 at commit 3237fc3, this notebook at 65fc71ad): **99 of 99 reproduced**, in 8 minutes
(another job ran on the machine at the same time). The install took 13 s there, with the packages already in pip's
cache. A second trial the same day, by someone following only these steps on an 8-CPU Linux machine (Ubuntu 24.04,
Python 3.12, qiskit 2.6.2, qiskit-aer 0.18.4, no pip cache): install 19 s, `reproduce.py` 334 s, **99 of 99
reproduced**; a 20 GB disk was enough.

`python reproduce.py --psf-os ../psf-os NAME [NAME ...]` re-scores only the named results (the names are the first
column of the output).

Added on 2026-12-07: `dd-night-2026-12-03b` (through `tools/rescore_dd_night.py`, which points a copy at its own
`base/`) and `split-2026-12-04`; no earlier entry changed. With them, on the workplace's cloud workspace (Python 3.13,
qiskit 2.6.2, qiskit-aer 0.18.4, psf-os 0.3.3, this notebook's branch finish-2026-12-07f): **102 of 102 reproduced**,
in 9 minutes.

## 3. Tell us what came out

Please open an issue with the **Reproduction report** template (`.github/ISSUE_TEMPLATE/reproduction.md`), or send the
same fields by any other way:

- OS (and version), and the versions of Python, qiskit and qiskit-aer (`pip list`);
- the commits of psf-os and of this notebook (`git rev-parse --short HEAD` in each);
- how many lines were `SAME`, and the names (and printed lines) of those that were not;
- how long the install and `reproduce.py` took;
- anything you had to guess or add that these steps do not say.

A `DIFFERENT` or a `FAILED` is as useful to us as a `SAME`.

## What this does not reproduce

- The exact answers: each result folder's README names the scripts that computed them (a GPU for the deep ones).
- The device runs themselves: those need an IBM account and a device; the steps are in psf-os's README
  (`## Reproduce`, level 3).
