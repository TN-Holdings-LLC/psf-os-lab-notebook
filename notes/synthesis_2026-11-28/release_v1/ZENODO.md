# Synthesis paper, version 1: Zenodo input (home, 2026-11-29)

Published by the owner on 2026-11-29 (12:04 JST): **doi:10.5281/zenodo.24641066** (version 1; the DOI resolves to
zenodo.org/records/24641066; the record page itself was not read from home's workspace). Not numbered in the series (paper 12, the rulers inside the circuit, keeps its number
and its plan in `notes/paper12/`).

- Upload (one file): `TN-Holdings_Synthesis_v1_What-a-User-Side-Layer-Can-Know.pdf` (sha256 267f410c...), built from
  `release_v1/synthesis_v1.tex` (= draft 1d of 0dc7e633 with the date line "Version 1, 29 November 2026").
- Title: What a User-Side Layer Can Know Without the Calibration Map: Declared Tests on IBM Heron Devices, 2026
- Creator: TN Holdings (no personal name; no e-mail in the record).
- Resource type: Publication / Preprint. Language: English. Licence: as papers 1-11.
- Keywords (one per entry): quantum computing; IBM Heron r2; calibration; error mitigation; benchmarking; mirror
  circuits; pre-registration; reproducibility; placement; self-check; prediction ledger; drift.
- Related identifiers:
  - is supplemented by https://github.com/TN-Holdings-LLC/psf-os-lab-notebook (URL; the analyses are in
    notes/synthesis_2026-11-28/);
  - is supplemented by 10.5281/zenodo.24496267 (DOI; psf-os 0.3.3);
  - continues 10.5281/zenodo.24496368 (DOI; paper 11);
  - references 10.5281/zenodo.22977930, 22978090, 23826596, 23826764, 23827536, 23883938, 24046673, 24136512,
    24278888, 24367001 (DOIs; papers 1 to 10).
- Description (the abstract as plain text):

A user of a cloud quantum computer sees the device through two numbers it is given: a calibration map that is hours old when it is read, and results that error mitigation has already changed. We ask what a layer on the user's side can find out and do with neither: it places circuits from the coupling graph and the failed elements only, applies no mitigation, puts its checks into the user's own job, and declares every test in git before the data exist. Eleven preprints (September to November 2026) and the records after them report its pieces; here we test the whole on the committed records with five analyses, each declared before it was run. (A) Of 287 predictions declared from 8 October to 27 November, 158 held and 78 failed (15 not read, 36 unclear); about a third of the decided ones failed in every period until the series declared only predictions an earlier device record grounded, after which none of 17 decided did; the declared noise models and expected numbers failed most often (20 of 35). (B) Paper 9's line, that a raw result reads when the share of the exact pattern it keeps is at least 1-1/sqrt(2), held on 94 of 96 later units, all far above the line, so the region near it was not tested. (C) Against IBM's own calibration over the 136 jobs of the record that could be scored, the qubits our in-job mirrors found weak sat on qubits of IBM's two-qubit-gate column at 2.29 times chance, while IBM marked no column for 291 of 721 of them; the map behind a job was more than a day old for 17 of 67 jobs on one device. (D) The same circuit moved beyond shot noise from day to day in 14 of 16 units, and copies inside one job in none of 9. (E) All 98 re-scoring entries of the record give the committed numbers again. With these, the series' device results read as follows: raw, unmitigated two-dimensional circuits of 151 and 153 qubits came within 0.05 of sealed exact answers at two of three angles, and a 91-site dual-unitary chain kept its decay rates within 0.0037 of theory to 2,205 CZ; where results did not read, the record says so. No quantum advantage is claimed: every answer here is computed exactly on a classical machine.

## Checks done before upload

- 6 pages; latexmk: no overfull box, no undefined reference; `pdftotext ... | grep -c PENDING` gives 0.
- Every number was checked one by one against its source by the home VS (`numbers_check_draft1b.md`, merged in
  99a75eee..bcd57a3b); its points were checked against the records and applied in draft 1c (88e6d5dd), two not applied
  with reasons (fez's P5 ran on 153 qubits; 0.30 against 0.41 is in the practice records).
- An outside reading of the PDF text (2026-11-28) found no error in the source; the underscore glyph was made a real
  character in draft 1d.
