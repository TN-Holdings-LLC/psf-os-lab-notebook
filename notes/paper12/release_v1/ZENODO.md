# Paper 12, version 1: Zenodo input (workplace draft, 2026-12-02; published by the owner on 2026-12-02, DOI 10.5281/zenodo.24746946, all versions 10.5281/zenodo.24746945)

Draft for home. **Not published**: the owner publishes on Zenodo after the reading and the number check.

- Upload (one file): `TN-Holdings_Paper12_v1_Rulers-Inside-the-Circuit.pdf` (sha256 eaf186cf...; 9 pages), built from
  `notes/paper12/paper12.tex`, which `notes/paper12/make_tex.py` builds from `notes/paper12/draft.md` (2026-12-02).
- Title: Rulers Inside the Circuit: What Raw Quantum Dynamics Carries, and What It Leaves, on IBM Heron
- Creator: TN Holdings (no personal name; no e-mail in the record).
- Resource type: Publication / Preprint. Language: English. Licence: as papers 1-11.
- Keywords (one per entry): quantum computing; IBM Heron r2; mirror circuits; readout error; in-job calibration;
  error mitigation; pre-registration; reproducibility; benchmarking; light cone.
- Related identifiers:
  - is supplemented by https://github.com/TN-Holdings-LLC/psf-os-lab-notebook (URL; the nights under
    results/ohm-ruler*-night-*, the paper's numbers in notes/paper12/);
  - is supplemented by 10.5281/zenodo.24496267 (DOI; psf-os 0.3.3);
  - continues 10.5281/zenodo.24496368 (DOI; paper 11);
  - references 10.5281/zenodo.24641066 (DOI; the synthesis paper) and 10.5281/zenodo.24278888 (DOI; paper 9).
- Description (the abstract as plain text):

A raw, unmitigated result from a quantum device can be readable and still sit far from the exact value, and nothing in the result says how far. We ask whether rulers made of the job's own circuits (mirrors of the compiled circuit, string mirrors, readout pairs), declared before the data and run in the same job, can say how far a raw result can be trusted, without correcting it. On light-cone circuits of a 40-qubit chain with a sealed exact transfer W, run on ibm_fez and ibm_kingston on six nights from 24 November to 1 December 2026, the vanity numbers are these: the raw W read at t = 3 in every arm on every ruler night, and the readout-corrected string-mirror ruler (de) agreed with the exact W in four, five, five and six of six cells at t >= 3 on the four nights it was judged. The essence numbers stand beside them: the raw W stayed above the exact value by +0.129 to +0.467 at t = 3 and 4; on the night (de) agreed in all six cells its widths were about twice those of the kingston night before; and at t = 3 the rulers' d leaned positive, but not uniformly. Pooled over two nights per device (beside, for kingston chosen after the data), (de) at t = 3 was +0.017, +0.038 and +0.041 on fez and +0.015, -0.004 and +0.013 on kingston. A fixed two-qubit rotation in the dry runs moved the rulers the other way, so the lean is not explained. No shot is discarded, no ruler corrects a result, and every answer is computed exactly on a classical machine.

## Checks done before upload (workplace, 2026-12-02)

- 9 pages; latexmk: no overfull box, no undefined reference; T1 fonts (underscores are real characters in the text);
  no Type 3 font; title and author in the PDF's fields.
- `draft_check.py --file notes/paper12/paper12.tex`: 103 ok, 0 missing (number and section; the abstract's numbers stand
  in rows used in 3.1 to 3.4). `draft_check.py` (draft.md): 95 ok. `numbers_check.py --calib-ref HEAD`: 96 ok.
- Figures and tables: `notes/paper12/figs/make_figs.py` from the records; every value in `notes/paper12/fig_data.csv`
  with its source file and field.
- The workplace VS's number check (2026-12-02): six points in the text and four in the PDF, all applied the same day
  (11-27 in the list of re-counts; 11-26's range named by ruler; 11-24's (a) negative in every arm; 11-27's rho_a not
  LESS; the sentinel's overlap not "the first time"; the second set of noise-free runs; the t = 3 pooled values over
  their errors and fez's two readout layouts; (d) 6/6 on 12-01; table 1 with (d1); figure 4's negative values; the
  tilde; TrueType fonts in the figures; title and author in the PDF's fields).
- To do before upload: home's reading.
