# arXiv: the fields of the two submissions (workplace Claude, 2026-12-02; home's instruction f)

Drafts to paste into arXiv's form. Nothing here has been sent; no login was made. The endorsement code and the names
of people asked to endorse are not written in this record.

## Order

1. **The synthesis paper first**, on the day the endorsement arrives.
2. **Paper 12 after the synthesis paper is public** (a few days apart). Reason: a first submission can be held for a
   person to look at (a guess, not checked); the second waits so that it can cite the first by its arXiv number if the
   owner wishes, and so that one hold does not catch both.

## 1. Synthesis paper (`synthesis_v1_arxiv.tar.gz`)

- **Title**: What a User-Side Layer Can Know Without the Calibration Map: Declared Tests on IBM Heron Devices, 2026
- **Authors**: [the representative's name, typed at submission] (TN Holdings LLC)
- **Abstract**: `synthesis_v1_abstract.txt` (home's `arxiv_abstract.txt` of 2026-11-29, unchanged): 1 721 characters
  counted (Python `len`, the final newline not counted); arXiv's limit is 1 920.
- **Comments**: 6 pages, 4 tables. Records, analyses and code: https://github.com/TN-Holdings-LLC/psf-os-lab-notebook ;
  also on Zenodo, doi:10.5281/zenodo.24641066.
- **Primary category**: quant-ph. Cross-list to cs.ET: the owner decides.
- **Licence**: CC BY 4.0, chosen by the owner on the form.
- **Source**: one file, `main.tex` (no figures). Compiles with pdflatex alone (no shell escape), 6 pages, no warning
  of an undefined reference, an overfull box or a font substitution (workplace, TeX Live of the workspace).

## 2. Paper 12 (`paper12_v1_arxiv.tar.gz`)

- **Title**: Rulers Inside the Circuit: What Raw Quantum Dynamics Carries, and What It Leaves, on IBM Heron
- **Authors**: [the representative's name, typed at submission] (TN Holdings LLC)
- **Abstract**: `paper12_v1_abstract.txt` (the Zenodo abstract with its TeX written out: `\_` as `_`, `$\geq$` as
  `>=`): 1 460 characters counted; limit 1 920.
- **Comments**: 9 pages, 4 figures, 4 tables. Records, analyses and code:
  https://github.com/TN-Holdings-LLC/psf-os-lab-notebook ; also on Zenodo, doi:10.5281/zenodo.24746946.
  - The paper's own DOI (filled in by home on 2026-12-02, after the Zenodo deposit): 10.5281/zenodo.24746946. The
    tex holds no DOI of the paper itself (as the synthesis paper's arXiv source).
- **Primary category**: quant-ph. Cross-list to cs.ET: the owner decides.
- **Licence**: CC BY 4.0, chosen by the owner on the form.
- **Source**: `main.tex` and `figs/` (the four PDFs the text uses). The four tables, read from `figs/tab*.tex` in the
  Zenodo build, are written into `main.tex`. Compiles with pdflatex alone, 9 pages, no warning of an undefined
  reference, an overfull box or a font substitution.

## What differs from the Zenodo versions

- The author line (`[AUTHOR NAME] \\ TN Holdings LLC, Japan \\ love.os.architect@proton.me`; the name is given at build
  time, `ARXIV_AUTHOR_NAME=... python notes/arxiv_ready/make_arxiv.py`, and that build is not committed, as the synthesis paper's
  arXiv version), and for paper 12 the PDF author field with it.
- The internal comment lines at the top of each tex, and the synthesis paper's unused `\pending` macro, are removed.
- The text extracted from the PDFs built from these packages equals the Zenodo PDFs' word for word, but for the author
  line (and one table's place on its page in paper 12).

## Rebuild

`python notes/arxiv_ready/make_arxiv.py --synthesis-ref <the synthesis branch>` writes both folders, both tar files
(reproducible: sorted names, time 0, owner 0) and `SHA256SUMS`.
