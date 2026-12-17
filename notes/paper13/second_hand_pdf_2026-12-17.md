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
