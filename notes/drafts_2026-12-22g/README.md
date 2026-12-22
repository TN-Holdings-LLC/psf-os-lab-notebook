# Drafts 2026-12-22g: the demon night with the qubit-90 part riding, made declarable

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22g, on the owner's decisions of the
same morning (answers to 22e's [OWNER] points): the demon draft's open marks are fixed at the draft's values
(theta = pi/4, pi/2, 3 pi/4, pi; phi = pi; 4 000 shots; no prediction); B, A, C are re-placed (placement only, never a
word); the limits get the sentence "the words hold for those three qubits on that night only"; a beside step after the
score; the Haswell line in the text; the qubit-90 test rides the demon night (form 2), 4 000 shots. This README holds
the placement rule and the pass conditions; both are committed before the rule is run on any record and before any
build. The tonight detection-night drafts are not touched.

## The placement rule (written before it is run)

On the device record the build reads (on the night: the first fetch's record):

1. List every ordered triple (B, A, C) of three different qubits with A coupled to B and to C by working couplers
   (couplers the record does not mark as failed), and none of the three a failed qubit of the record. (A sits in the
   middle, as the circuit needs: the CNOT A -> B and the controlled ry from A on C.)
2. Drop a triple when
   - any of its qubits is on the low list of the 2026-12-21 readout job
     (`results/echo-night-2026-12-21/pre/readout.json`, smaller share below 0.90: qubits 1, 65, 83, 102, 113, 148),
     or was not measured by that job;
   - either of its edges (B-A, A-C) is on the avoid list of 2026-12-12
     (`results/edge-repeat-F-2026-12-12/edges/avoid_edges.json`) or of 2026-12-18
     (`results/avoid-pays-2026-12-18/avoid_edges_e.json`), whatever the reason;
   - any of its qubits is a qubit of the qubit-90 part (the chain its own build placed; built first on the night).
3. Take the first triple left, ordering the triples by their numbers (B, A, C): the smallest B first, then the
   smallest A, then the smallest C.

The rule is a fixed function of the record and these four files. The draft writes the triple it gives on the
2026-12-21 record; when the night's record gives another (a qubit or coupler failed that night), the night's holds, as
for the detection night's sites.

## Pass conditions

G1. The rule above, as code: `gpu/demon_place.py` (new) and new build options of `gpu/demon_night.py` that call it.
    Without the new options the build does what it did: on the 2026-12-21 record, the 12-07 procedure's build
    (`--avoid results/edge-scan-2026-12-07/avoid_edges.json`) writes `answers.json`, every `runs/*.json`, every
    `runs/*.qpy` and `job/manifest.json` byte for byte the same as the tool before the change (reference built first).
G2. On the 2026-12-21 record the rule gives one triple; the number of triples listed and left at each step is written.
    The triple shares no qubit with the qubit-90 part (chain 84..95 on that record), and none of its qubits is on the
    low list.
G3. The build with the rule: `check` 8 of 8 PASS (with the bit order), no CZ on any edge of the two lists, 3 CZ per
    circuit; the seconds of the demon part and of the joined job (formula and psf-os model) written.
G4. Rule 6 on `prereg/drafts-2026-12-22g/demon_q90_night.md` with `results/echo-night-2026-12-21/fetch_in`: no line FAIL.
G5. Made-up counts (never a result) through the joined job: after `q90_rz.py score OUT/q90 --unride OUT/ride OUT/demon`
    both parts' `score.json` are byte for byte the same as each part scored on its own made-up counts.
G6. The run script's dry run (new `notes/drafts_2026-12-22g/run_demon_q90.sh`, Haswell): the readout job's check and
    both parts' checks ALL PASS, it stops before sending, and the notebook is back on its branch.

Not conditions: the home procedure (`今夜の手順_悪魔の晩.md`) and the instruction for the VS's second hand are written
after G1 to G6, in the detection night's form.

## Outcome (added after the runs)

- G1 PASS with one honest note: the 12-07 procedure's build after the change wrote `answers.json` and all 16 files
  under `runs/` byte for byte the same as the reference built before the change; `job/manifest.json` differs only in
  its "written" time stamp (two builds by the unchanged tool differ the same way; the condition should have said so).
  Checked again after the last change to `gpu/demon_place.py`.
- G2 PASS: on the 2026-12-21 record 472 triples listed; 414 left after the readout step; 226 after the two avoid lists
  (59 edges together; the 2026-12-18 list holds the 2026-12-12 one); 190 after the qubit-90 part's chain 84..95.
  **B, A, C = 2, 3, 4**; next (2, 3, 16), (3, 4, 5), (3, 16, 23). A separate brute-force count over all qubit triples
  gave the same 472 and the same first triple. None of 2, 3, 4 is on the low list or on chain 84..95; the edges 2-3
  and 3-4 are on neither list (nor on the 2026-12-07 list).
- G3 PASS: `check` 8 of 8 PASS (with the bit order; no CZ on the 59 edges; 3 CZ each). Seconds: demon part 11.2 s
  (psf-os model 11.9 s); joined job 27 circuits x 4 000 shots, 31.7 s (33.1 s); readout job 4.8 s (5.2 s).
- G4 PASS: rule 6, 17 lines, PASS 10, FAIL 0, SKIPPED 7 (`procedure_dry_demon_q90.txt`). One fix on the way, before
  this run was kept: the placement record named the other build by a path relative to the notebook, which would put a
  local folder into the night's record; it now names it relative to the build's own folder (`../q90`).
- G5 PASS: made-up counts (never a result) through the joined job; after `score --unride` both parts' `score.json`
  and `score.txt` are byte for byte the same as each part scored on its own made-up counts.
- G6 PASS: the run script's dry run (`dry_run_demon_q90.txt`, the night's folder written as OUT): kernel Haswell;
  the readout job's check, the q90 check (19 of 19) and the demon check (8 of 8) ALL PASS; "B, A, C = 2 3 4: SAME AS
  THE DECLARATION'S"; the joined job 27 circuits; both beside lines came out on made-up readout counts; stopped before
  sending; the notebook back on its branch.
- Written after G1 to G6: `今夜の手順_悪魔の晩.md` and `VSクロードへの指示_悪魔の晩_二人目の手.md`.
