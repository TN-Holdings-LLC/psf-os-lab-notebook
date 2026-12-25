# gpu/detect_night2.py, section 3b and rule 6 for the second detection night (2026-12-25)

Workplace Claude, 2026-12-25; author The Architect. Home's handover of 2026-12-25, task 5 (after the tool fixes,
decision 6 of 2026-12-24). The draft `prereg/drafts-2026-12-24/detect_night2.md` is the specification; the first
night's tool `gpu/detect_night.py` and its record are not changed (the new tool imports it read-only). These conditions
are committed before the tool is written.

## Pass conditions

D1. `detect_night2.py build` on the newest fez record (2026-12-24 demon night, `fetch_in`): 34 circuits (15 scan and 2
    readout per arm); the draw by `random.Random(20261224)` as the draft's section 3 says (12 edges sharing no qubit;
    then 8 + 8 + 8 rotation qubits at rx(0.4), rx(0.8), rx(1.2) and 8 + 8 + 8 delay qubits at 5 000, 10 000, 20 000 dt);
    `check` ALL PASS: arm C's scan circuits equal `edge_scan.circuit`, arm P's equal the planned triple CZ on the
    planted edges only, every working edge once per k and arm, the ideal P(1) of each readout qubit (rx: sin^2(theta/2)
    on the rotation qubits of P's readout0, 0 elsewhere; 1 in readout1), readout1's delay after the x exactly on P's
    delay qubits and before it elsewhere, each delay of its planned length, no delay off the time grid.
D2. `detect_night2.py fake` writes made-up counts (never a result) with the plants' expected effects, and `score` on
    them gives: the planted edges flagged at z > 4 and no unplanted edge; rotation flagged at rx(0.8) and rx(1.2) and
    not at rx(0.4) (made-up share 0.961 above 0.90); delay flagged at all three strengths (made-up shares below 0.90);
    the words DN-1, DN-1s, DN-2, DN-3 and the beside lines written.
D3. Section 3b: the sites and the 34 circuits' sha256 on the newest record written to a file; the expected lists for
    the run script's plan comparison.
D4. Rule 6 (`tools/procedure_dry.py`) on the draft with the newest record: no line FAIL.
D5. The seconds from the try-build (formula with the delays' term, psf-os model) written.

## Outcome (added after the runs)

- D1 PASS: on the 2026-12-24 record, 34 circuits; check 34 of 34 PASS, plan as drawn, every working edge once per k
  and arm, no delay off the grid (`try_build_1224.txt`). The draw: section 3b of the draft.
- D2 PASS: on made-up counts (`fake_score.txt`, never a result): couplers 12 of 12 flagged, 0 of 159 false alarms;
  rotation rx(0.4) 0 of 8 (NOT SHOWN AT THIS STRENGTH), rx(0.8) and rx(1.2) 8 of 8; delay 8 of 8 at each strength;
  DN-1, DN-1s, DN-2, DN-3 and the beside lines written (3 SE, the first night's rule, z of the planted edges and of
  39-53, the arms' difference for readout).
- D3 PASS: `prereg/drafts-2026-12-24/detect_night2_expected.json` (34 sha256); `tools/compare_detect_plan.py` on the
  try-build: SAME AS THE DECLARATION'S LISTS.
- D4 PASS: rule 6 on the 2026-12-24 record: PASS 7, FAIL 0, SKIPPED 6, NOT REACHED 0 (`procedure_dry_1224.txt`).
- D5 PASS: formula 39.2 s, with the delays' term 40.0 s, with fez's margin 42.0 s, psf-os model 41.8 s; with the
  readout job about 48.8 s.
- Found while writing: the draft's section 3 puts the delays in readout1 only; the first night had them in both
  readout circuits. The tool follows the draft; [OWNER] in section 3b.
