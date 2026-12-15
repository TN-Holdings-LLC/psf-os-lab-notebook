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

Added on 2026-12-09: `edge-scan-2026-12-07` (the edge scan's declared tool, `gpu/edge_scan.py score`, on its recorded
`edges/`); no earlier entry changed. On the workplace's cloud workspace (Python 3.13, qiskit 2.6.2, qiskit-aer 0.18.4,
psf-os 0.3.3, this notebook at bac3b5fb): **103 of 103 reproduced**, in 9 minutes.

Added on 2026-12-10: `arrow-night-2026-12-09` (question 3, `gpu/arrow_night.py score`), `edge-repeat-K-2026-12-09`
(ibm_kingston's first scan, `gpu/edge_scan.py score`) and `edge-repeat-K-2026-12-09-avoid` (its avoid list, through
`tools/rescore_avoid_edges.py`, which runs `tools/avoid_edges.py` unchanged and puts back the record's `source`, the
path of the folder the list was made from); no earlier entry changed. On the workplace's cloud workspace (Python 3.13,
qiskit 2.6.2, psf-os 0.3.3): **106 of 106 reproduced**.

Added on 2026-12-11: `return-night-2026-12-10` (question 1, through `tools/rescore_return_night.py`, which checks the
answers' seal `ret/answers.sha256` and then runs `gpu/return_night.py score` unchanged); no earlier entry changed. On
the workplace's cloud workspace (Python 3.13, qiskit 2.6.2, psf-os 0.3.3): **107 of 107 reproduced**.

Added on 2026-12-14: `size-night-2026-12-11` (question 2, `gpu/size_night.py score`), `arrow-phase-2026-12-11`
(`gpu/arrow_phase.py score`), `edge-repeat-F-2026-12-12` (ibm_fez's scan again, `gpu/edge_scan.py score`) and
`edge-repeat-F-2026-12-12-avoid` (its avoid list, through `tools/rescore_avoid_edges.py`); no earlier entry changed.
On the workplace's cloud workspace (Python 3.13, qiskit 2.6.2, psf-os 0.3.3): **111 of 111 reproduced**, in 9 minutes.

Added on 2026-12-15: `avoid-pays-2026-12-14-pre`, `avoid-pays-2026-12-14-list` and `avoid-pays-2026-12-14` (the
declaration's three score lines, through `tools/rescore_avoid_pays.py`); no earlier entry changed. On the workplace's
cloud workspace (Python 3.13, qiskit 2.6.2): **114 of 114 reproduced** and the four run2d rebuilds the same gates, with
psf-os 0.3.3 and with psf-os 0.4.1 alike (`notes/reproduce_0.4.1_2026-12-15/`).

## 3. Tell us what came out

Please open an issue with the **Reproduction report** template (`.github/ISSUE_TEMPLATE/reproduction.md`), or send the
same fields by any other way:

- OS (and version), and the versions of Python, qiskit and qiskit-aer (`pip list`);
- the commits of psf-os and of this notebook (`git rev-parse --short HEAD` in each);
- how many lines were `SAME`, and the names (and printed lines) of those that were not;
- how long the install and `reproduce.py` took;
- anything you had to guess or add that these steps do not say.

A `DIFFERENT` or a `FAILED` is as useful to us as a `SAME`.

## 4. Run a declared night again on a device

Sections 1 to 3 need no IBM account. This section does: it runs one of this notebook's declared device nights again,
word for word, on your own IBM Quantum account. The account, its key and its costs are yours; nothing here reads or
asks for the key. Save the account once yourself with qiskit-ibm-runtime (`QiskitRuntimeService.save_account`, as its
documentation says), before you start.

### Environment

The device nights were built with psf-os 0.3.3 and qiskit 2.5.2 (`results/ENVIRONMENT.md`). Use those, not psf-os 0.4
or a newer qiskit:

```
git clone https://github.com/TN-Holdings-LLC/psf-os
git -C psf-os checkout e652257          # psf-os 0.3.3 as the nights used it
git clone https://github.com/TN-Holdings-LLC/psf-os-lab-notebook
python -m venv venv-night && source venv-night/bin/activate     # Windows: venv-night\Scripts\activate (cmd), source venv-night/Scripts/activate (Git Bash)
pip install "qiskit==2.5.2" "qiskit-aer==0.17.2" "qiskit-ibm-runtime==0.49.0" numpy   # as in results/edge-scan-2026-12-07/versions.txt
```

qiskit-aer is used only for the checks. The edge scan of 2026-12-07 was built with qiskit-aer 0.17.2 and Python 3.12
(its `edges/job/manifest.json`); qiskit-aer 0.18.0 (Python 3.13) and 0.18.4 (Python 3.11) built the same circuits byte
for byte, so where 0.17.2 does not install, use one of them and say so. Other nights have not been checked with other
qiskit-aer versions.

The nights' psf-os is commit e652257, which is what the public tag `v0.3.3` points to on GitHub
(`git ls-remote https://github.com/TN-Holdings-LLC/psf-os` shows `refs/tags/v0.3.3^{}` = e652257..., checked
2026-12-09). A clone made before the tag was moved may still hold an older local `v0.3.3` (a45c54a, one commit
earlier: it lacks a change to `psf_os/feedforward.py`, the changelog, the README and one test); fetch the tags again
(`git fetch --tags --force`). For the edge scan of 2026-12-07, a45c54a builds the same circuits byte for byte (checked
at the workplace on 2026-12-09); for the other nights this has not been checked.

### The template

`tools/run_declared_night.sh` runs the flow of the owner's run scripts (each night's `results/*/run_*.sh`): it moves
the notebook to the declaration's commit, fetches the device records, reads the queue rule, builds, checks (the
check's last line must say `ALL PASS`), sends, collects, scores and writes the versions. Everything machine-specific
comes from the environment; the head of the script lists every variable. Before anything changes it stops, with the
reason, when an input is missing, when the notebook checkout has uncommitted or untracked files, when the notebook
does not hold the declaration's commit, or when psf-os or qiskit is another version. It makes no git network step.
The stops on the machine come before the notebook moves, so the notebook stays where it was. Once it has moved, every
exit (a stop, a failure, the dry run's end, the night's end) puts it back on the branch (or commit) it was on, and says
`notebook back at ...`. A second run on the same day writes to `NAME_<date>_2`, and so on, so a folder of an earlier
try is never written over; a stopped run keeps its folder (with `fetch_in` and `queue.txt` when it stopped at the queue
line) and so uses its number, and the next run takes the one after it. Lines a declaration writes after the score are
not run by the template: run them by hand afterwards, as that declaration writes them, with the notebook at that
declaration's commit (`git checkout DECL`, and back afterwards). The edge scan of 2026-12-07 has no such lines; the
repeat scan's draft has two (`tools/edge_repeat.py`, `tools/avoid_edges.py`), which are in the notebook only from
later commits, so they are run at the repeat scan's own declaration once it is declared.

Copy the script out of the notebook first (it moves the notebook to an older commit while it runs), and give it the
declaration's own values. The edge scan of 2026-12-07 (`prereg/edge_scan_2026-12-07.md`, declared at 4d660f04):

```
cp psf-os-lab-notebook/tools/run_declared_night.sh .
NB=$PWD/psf-os-lab-notebook PSFOS=$PWD/psf-os OUT_ROOT=$PWD/nights \
DECL=4d660f04 DEV=ibm_fez TOOL=edge_scan.py SUB=edges NAME=edge_scan \
BUILD_ARGS="--k 0,4,16 --spacing 1 --shots 4000" \
bash run_declared_night.sh
```

It waits for Enter before sending (`CONFIRM=0` sends without asking). `WATCH_QUBITS="..."` prints which of the named
qubits a built chain holds, as a note. To see everything up to the send without reaching IBM, add
`DRY_FETCH_IN=psf-os-lab-notebook/results/edge-scan-2026-12-07/fetch_in`: the recorded device records are used in
place of the fetch, and the script stops before sending (the recorded folder is copied before the notebook moves:
the declaration's commit does not hold it yet). With that dry run, `queue.txt`, `build.txt` and `check.txt` came out
byte-equal to the night's own, and the 15 circuits byte-equal (Linux, 2026-12-09).

On Windows (Git Bash, a second trial on 2026-12-09): Windows Python writes its text files with CRLF line ends, so
`queue.txt`, `build.txt` and `check.txt` differ from the records by one CR per line and are the same once it is taken
away (`diff --strip-trailing-cr`); the 15 circuits were byte-equal as they were. The `:` in the script's `PYTHONPATH`
reached Windows Python under Git Bash without change.

### The queue rule and the seconds

The declaration's queue rule is part of the night: with more than 3 pending jobs on the device at the fetch
(`MAX_PENDING`, as the declaration writes it), the script stops and nothing is sent. Run it again later; a night that
was not sent is not a result. The device seconds are the declaration's formula, 2.6 + 0.000269 × circuits × shots
(18.7 s for the edge scan: 15 circuits × 4 000 shots), and the build line prints them before the send.

### What to expect

The device is not the same device on another day: its qubits and couplers drift between calibrations, and a night run
again reads the device of that day. So compare what the declaration says to compare, not every number: the declared
words (each night's README states them, and the score prints them), and each movement against the night's own within
2 standard errors. Differences are expected and are what we want to hear about: please send the night's folder (or its
`score.txt`, `versions.txt` and `queue.txt`) with the fields of section 3.

## What this does not reproduce

- The exact answers: each result folder's README names the scripts that computed them (a GPU for the deep ones).
- The device runs themselves: those need an IBM account and a device; the steps are in psf-os's README
  (`## Reproduce`, level 3), and section 4 above runs a declared night again with this notebook's template.
