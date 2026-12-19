# Paper 13, version 1: Zenodo input (workplace draft, 2026-12-17; published by the owner on 2026-12-19, DOI 10.5281/zenodo.25402921, all versions 10.5281/zenodo.25402920)

Published 2026-12-19 (the owner). The uploaded files' md5 (Zenodo's page) match this commit's `paper13.pdf`
(fc8588b0ef1d65ca792fcd04806bfde3) and `tables.md` (667608d354d439223b8e7915f4914ca1). Two slips on the Zenodo page
(home, 2026-12-19; fixed by the owner the same day with Zenodo's Edit, which keeps the DOI): the description's "U then U-dagger and U-dagger
then U" lost its "-dagger" ("U then Uand U then U"), and the reference arXiv:2603.10224 reads arXiv:2603.1022.
The text below is as it stood before publishing.

Not published. Built from `draft.md` by `make_tex.py` (tables by `make_tables.py`, figures by `make_figures.py`, all
from the records; each tool gives the same files when run twice). Fill the DOI lines after publishing, as for papers
11 and 12.

- Upload (two files, as for paper 12):
  - `TN-Holdings_Paper13_v1_Where-the-Loss-Sits.pdf`: the same bytes as `notes/paper13/paper13.pdf`, built from
    `notes/paper13/paper13.tex` in the commit that adds the release copy (set the date line to "Version 1, December
    2026" first: `make_tex.py` writes "Version 1 (draft)").
  - `tables.md`: every table's values with its source file (`notes/paper13/tables.md`).
- Title: Where the Loss Sits: A User-Side Diagnosis on IBM Heron Without the Calibration Map
- Creator: TN Holdings (no personal name; no e-mail in the record).
- Resource type: Publication / Preprint. Language: English. Licence: as papers 1 to 12.
- Keywords (one per entry): quantum computing; IBM Heron r2; mirror circuits; Loschmidt echo; time reversal;
  coupler characterization; qubit placement; dynamical decoupling; readout error; pre-registration; reproducibility.
- Related identifiers:
  - is supplemented by https://github.com/TN-Holdings-LLC/psf-os-lab-notebook (URL);
  - is supplemented by 10.5281/zenodo.24496267 (DOI; psf-os 0.3.3, the version the nights up to 2026-12-14 record);
  - is supplemented by 10.5281/zenodo.25009519 (DOI; psf-os 0.4.1, the twirl night's and the 2026-12-18 night's version);
  - continues 10.5281/zenodo.24746946 (DOI; paper 12);
  - references arXiv:2201.00445, arXiv:2603.10224, arXiv:2607.25941, arXiv:2601.04856, arXiv:2112.09853 (the
    references [1] to [5]).
- Description (the abstract as plain text, from `draft.md`):

On ibm_fez (IBM Heron), with only the coupling graph and the lists of failed qubits and couplers, we placed a loss seen on a mirror circuit by a sequence of declared nights, each fixed in git before its data. Idle time did not explain it (DD changed nothing on the mirror while it did act on the same qubits); one coupler, 102-103, stood apart; a scan of every working coupler in one job of 15 circuits, charged 18 s, found it again among 173 edges, and found it again on a second night with 37 of the 43 most-falling edges kept. Running a 12-qubit mirror in its two orders, U then U-dagger and U-dagger then U, gave a difference at all six places and depths, up to -0.199, although the two orders take the same gates and length; two explanations are set side by side and neither is chosen. The same mirrors run with and without a Pauli twirl around every CZ, in one job, lost 1.06 and 0.83 of that difference at the two places (beside, not declared), near a computation with a coherent turn on every CZ (0.96, 0.92) and unlike one with errors per step, which the twirl does not touch; one place kept -0.0348. Avoiding the listed edges kept more than running through them (D +0.041, SE 0.0012), about half of what a model gave. No calibration number was read.

## Checks done on the draft PDF (2026-12-17)

- `latexmk -pdf paper13.tex`: 12 pages (10 before the twirl test), no overfull box, no undefined reference.
  Release copy (home, 2026-12-18): 11 pages in the cloud workspace's TeX build, the same text.
- `check_draft_numbers.py`: every decimal of the text (127 after 2026-12-18 d, with the twirl test) is in `numbers.md`; every declared word quoted (15) is in
  `prereg/`.
- No product name, no personal name other than cited authors, no local path (grep on `draft.md`, `paper13.tex`, the
  tables and the PDF's text).

## For the owner

- Decided 2026-12-17 (03:25 CET): Zenodo after the second hand has read `second_hand_pdf_2026-12-17.md`; the figure 4
  caption no longer names a notebook folder (done).
