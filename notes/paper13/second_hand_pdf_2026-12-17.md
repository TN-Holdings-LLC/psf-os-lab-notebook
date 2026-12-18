# Paper 13: what the last second hand checks before the owner decides (workplace, 2026-12-17)

The list for the home VS or the workplace VS, with their own code. `second_hand_checklist.md` (made by
`check_draft_numbers.py`) is the number-by-number part; this file adds what changed on 2026-12-17 (handover) and what
the PDF adds. Nothing here is a new claim; the paper uses the records only.

1. **Numbers of the text.** `second_hand_checklist.md`: 100 decimals, each found in `numbers.md`; trace a sample of
   them to the record named in `numbers.md` (the tool checks characters, not meaning).
2. **Declared words.** The 15 words listed at the end of `second_hand_checklist.md` are each found in `prereg/`; check
   that each is used for the night whose declaration holds it. Changed on 2026-12-17 to quote as declared: section 4
   now reads "read MOVES WITH THE WAIT", "read FALLS WITH CZ" and "RAISED BY DD on 101, 103 and 104 (NO CHANGE SEEN on
   102)" (before: "MOVE WITH THE WAIT", "FALL WITH CZ", "DD RAISES").
3. **Tables 1 to 10** (`tables.md`, `tables/tabN.tex`): rebuild each from the record named under its title with your
   own code. Tables 1 to 6 are new on 2026-12-17; tables 5 and 7 were reshaped (rows per phase, rows per arrangement)
   without changing any value.
4. **Numbering.** Tables and figures are numbered in the order the text first names them: the arrow-phase test is now
   table 5 and the kingston scan table 8 (they were 8 and 5); `draft.md` and `outline.md` say the same.
5. **Figures 1 to 5** (new): 1 the split night's three edges (mean of the two qubits' <Z> per k); 2 the scan's d sorted
   with 2 SE; 3 the scan on the coupling graph (qubits placed from the device record's couplers only: check that the
   drawn edges are the record's couplers); 4 82-83 at k = 0 and 16 only (the second hand's output holds these two k;
   the outline had said 0, 4, 16); 5 question 3 with explanation (i)'s model, labelled as a computation.
6. **Beside / guess marks.** Every observation outside a declaration carries "beside, not declared" (or "beside,
   declared" where the declaration names the observation without a word), every guess "guess, not measured"; the two
   explanations of question 3 are captioned "A computation, not a measurement".
7. **References.** [1] to [5] as checked on 2026-12-10 (`outline.md`); [6] is paper 12 (doi:10.5281/zenodo.24746946).
   The text no longer says where the second hands worked.
8. **Build.** `python notes/paper13/make_tables.py`, `make_figures.py`, `make_tex.py`, then `latexmk -pdf paper13.tex`
   in `notes/paper13/`: 10 pages, no overfull box, no undefined reference; the three tools give the same files when
   run twice.
9. **Changed on 2026-12-17 (handover f; the owner's decisions B and C).** Section 6 (ii) now gives, beside the 200
   random twirls, the exact twirl average: -0.002883 at 0.05 and -0.009349 at 0.1 (`numbers.md`, two new rows from
   `notes/coherent_cz_2026-12-17/exact_twirl_2026-12-17.json`; the text's decimals are now 102, all found). The
   figure 4 caption no longer names a notebook folder: "checked by the project's second hand (files in the notebook's
   notes)". The PDF's date line stays "Version 1 (draft)".
10. **Added on 2026-12-18 (handover d; the owner's decision of 2026-12-18 01:47 CET: paper 13 takes the twirl night).**
    - Section 6 ends with "The twirl test (2026-12-17)": TW-1 and TW-2 quoted as declared (A PLAIN D NEGATIVE, TWIRL
      SHRINKS D TO NEAR 0; B PLAIN D NEGATIVE, TWIRL SHRINKS D, NOT TO 0), D, SE, the difference and its SE, the
      charged 20 s, the home VS's agreement; beside, not declared: the plain D against question 3's (-0.099, -0.199)
      and the shares taken away (1.06 at A, 0.83 at B, computed from the score rows).
    - **Table 8** (the twirl test, from `results/twirl-arrow-2026-12-17/twirl/score.json`) and **figure 9** (the
      device's D plain and twirled at A and B with the two explanations' computations beside). Tables and figures are
      still numbered in the order the text first names them, so the kingston scan, part F and avoid-pays are now
      tables 9, 10, 11 and avoid-pays' figure is figure 10 (`outline.md` says the same).
    - **Explanation (i) under the twirl** (`notes/paper13/twirl_models_2026-12-18/`): the step of
      `notes/arrow_night_2026-12-09/model_check_density.py` written with explicit CZ (M1: the model's +0.0023 and
      +0.0305 again), twirled with the night's Pauli rule: over 200 twirls every twirled D equals the plain D, and the
      exact mean is the plain D (each pair next to its CZ, (i)'s errors after the step). Rebuild it with your own code.
    - The sentences changed: the abstract (one sentence on the twirl test added); section 6's "is left to the next
      paper" replaced by "was run on 2026-12-17; it closes this section" (with "by the computations alone" added to
      "not settled here"); section 8 (the twirl test's limits: one depth, one device, one day, 72 dt shorter). The text
      does not choose between (i) and (ii); B's remaining -0.0347 is said to be accounted for by neither computation.
    - `numbers.md` 161 rows (14 new, sections "the twirl test" and "the two explanations under the twirl");
      `check_draft_numbers.py`: 127 decimals, all found; 18 declared words, all in `prereg/`. PDF 12 pages, no overfull
      box, no undefined reference; the tools give the same files twice (built with `OPENBLAS_CORETYPE=Haswell`).

