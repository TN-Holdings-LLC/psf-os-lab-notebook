# Reproduce two device nights from their raw counts (kit v0)

This kit lets anyone re-compute, without an IBM account and without the author, the published numbers of two device
nights of the psf-os lab notebook: the "wall" night of 2026-12-17 and its repeat on 2026-12-18 (IBM Heron, ibm_fez).
Each night has two results: the small readout job (`-pre`) and the main job (`wall`). The script re-runs each night's
scorer, unchanged, on a copy of the committed raw counts and compares every number with the committed score file. If
all four print `SAME`, you have reproduced the nights' numbers.

Draft (2026-12-21). Written so that it can be followed with no knowledge of the project.

## What you need

- Linux, or Windows with WSL (Ubuntu). macOS should work too but has not been tried.
- Python 3.11 to 3.14 (`python3 --version`). Tried with 3.13 and 3.14.
- git, and about 4 GB of disk (the notebook clone downloads about 450 MB and unpacks to about 3 GB; the
  packages take about 0.4 GB).
- Time: about 10 to 20 minutes, most of it the downloads.

## Steps

Run every line from one terminal, in an empty folder of your choice.

### 1. Get the notebook, psf-os and psf-verify at fixed versions

```
git clone https://github.com/TN-Holdings-LLC/psf-os-lab-notebook.git
git -C psf-os-lab-notebook checkout [TAG]
git clone --branch v0.4.1 https://github.com/TN-Holdings-LLC/psf-os.git
git clone --branch v0.1.0 https://github.com/TN-Holdings-LLC/psf-verify.git
```

`[TAG]` is the notebook tag that holds this kit (to be filled in when the tag is made). psf-os 0.4.1 is also on
Zenodo (doi:10.5281/zenodo.25009519); an unpacked copy of that archive can be used in place of the clone, under the
folder name `psf-os`.

### 2. Make a virtual environment with the pinned packages

```
python3 -m venv venv
. venv/bin/activate
pip install -r psf-os-lab-notebook/notes/reproduce_kit_2026-12-21/requirements-pinned.txt
```

These are the exact versions the nights were scored with (qiskit 2.6.2, numpy 2.5.5, scipy 1.18.1 and their
dependencies). psf-os and psf-verify are not installed with pip here; step 3 puts them on the path.

### 3. Set the path and the numerical kernel

```
export PYTHONPATH="$PWD/psf-os:$PWD/psf-verify"
export OPENBLAS_CORETYPE=Haswell
```

`OPENBLAS_CORETYPE=Haswell` makes numpy's linear algebra take the same code path on every x86-64 machine, so that the
numbers agree to the last digit (the project builds and scores with it since 2026-12-18). Set both lines again in any
new terminal.

### 4. Re-compute the four results

```
cd psf-os-lab-notebook
python reproduce.py wall-night-2026-12-17 wall-night-2026-12-17-pre wall-night-2026-12-18 wall-night-2026-12-18-pre
```

## What you should see

```
wall-night-2026-12-17            SAME
wall-night-2026-12-17-pre        SAME
wall-night-2026-12-18            SAME
wall-night-2026-12-18-pre        SAME
4 of 4 reproduced
```

The command takes about a second. `SAME` means every number of the committed score file was re-computed equal
within 1e-9. `DIFFERENT` names the first key that differs; `FAILED` gives the error.

| result | what is re-computed | committed file |
|---|---|---|
| wall-night-2026-12-17-pre | per-qubit readout shares P(0 given 0), P(1 given 1) | `results/wall-night-2026-12-17/pre/readout.json` |
| wall-night-2026-12-17 | the wall night's M, d and SE per step, the words | `results/wall-night-2026-12-17/wall/score.json` |
| wall-night-2026-12-18-pre | as above, the repeat night | `results/wall-night-2026-12-18/pre/readout.json` |
| wall-night-2026-12-18 | as above, the repeat night | `results/wall-night-2026-12-18/wall/score.json` |

What the nights measured and how they were declared before the data: `results/wall-night-2026-12-17/README.md` and
`results/wall-night-2026-12-18/README.md`.

## If something goes wrong

- `warning: refs/tags/v0.1.0 ... is not a commit!` while cloning psf-verify: harmless (the tag is an annotated tag;
  git checks out the commit it points to).
- `ModuleNotFoundError: No module named 'psf_os'` (or `psf_verify`): step 3 was not run in this terminal, or the
  clones are not in the folder you started from.
- `ModuleNotFoundError` for another package: the virtual environment is not active (`. venv/bin/activate`).
- `DIFFERENT`: please open an issue on the notebook's GitHub page with the line and the output of `pip freeze`
  and `python --version`. A difference is a finding, not your mistake.
