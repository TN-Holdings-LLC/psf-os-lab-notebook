# Drafts 2026-12-25b: fez addendum, kingston declaration, the second detection night with delays in both readouts

Workplace Claude, 2026-12-25; author The Architect. Home's instruction of 2026-12-25b (the owner's decisions of the
morning: all four workplace [OWNER] points as home recommended). Declared files and records are not changed. These
conditions are committed before any of the work below.

## Pass conditions

A1. `prereg/drafts-2026-12-25b/verdict_accuracy_addendum.md` (a separate file; the fez declaration's text unchanged):
    a night of the readout job and the batch only may carry a batch, counted in the same 30; written after batch 1's
    numbers were seen, with the reason, and that the decision does not depend on them; the design unchanged; a device
    procedure block.
A2. A run script for such a night (`notes/drafts_2026-12-25b/run_vt_fez.sh`) from the demon night's script (the readout
    job and the third-job block, the queue rule at most 3 pending before each job).
A3. Rule 6 on the addendum with the 2026-12-24 record: no line FAIL; the run script's dry run on the same record
    stops before sending with both jobs built and checked; the night's seconds by the formula written.
B1. The kingston draft with its three [OWNER] marks replaced by "decided 2026-12-25" (N = 30, kingston-only nights,
    declared now); `same_as_fez.py` ALL SAME.
B2. A run script for a kingston night (`notes/drafts_2026-12-25b/run_vt_kingston.sh`), DEV=ibm_kingston, the same
    queue rule on kingston.
B3. Rule 6 on the kingston draft with the 2026-12-24 record: no line FAIL; the script's dry run stops before sending
    with both jobs built and checked; seconds written.
C1. `gpu/detect_night2.py` and the draft's section 3: readout0 carries the same per-qubit delays as readout1 (before
    the rx, idle in |0>), as on the first night; the [OWNER] mark of section 3b replaced by "decided 2026-12-25".
C2. D1 again: build and check on the 2026-12-24 record ALL PASS, the check now holding readout0's delays.
C3. D2 again on made-up counts: the same flags as this morning's (couplers 12 of 12, 0 false; rx(0.4) 0 of 8, rx(0.8)
    and rx(1.2) 8 of 8; delays 8 of 8 at each strength).
C4. Section 3b and `detect_night2_expected.json` remade (sites unchanged, new sha256), `compare_detect_plan.py` SAME;
    rule 6 on the draft with the 2026-12-24 record: no line FAIL; the seconds again.
C5. A run script for the second detection night (`notes/drafts_2026-12-25b/run_detect2.sh`, from the first night's
    with the tool's name and the expected file changed) and its dry run on the 2026-12-24 record stopping before
    sending; a README of what home does tonight, VPN ON and OFF apart.

## Outcome (added after the runs)

- A1 PASS: `prereg/drafts-2026-12-25b/verdict_accuracy_addendum.md`: readout-and-batch nights on ibm_fez count in the
  same 30; decided after batch 1's numbers were seen (written, with the numbers), the reason (no other fez night with
  jobs of its own is planned apart from the second detection night), the decision independent of those numbers; the
  design unchanged; a device procedure block.
- A2 PASS: `run_vt_fez.sh` (from the demon night's script: its head, readout job and third-job block; the queue rule
  before each job; the batch not depending on the readout job).
- A3 PASS: rule 6 on the 2026-12-24 record: PASS 8, FAIL 0, SKIPPED 6, NOT REACHED 0 (`procedure_dry_fez_1224.txt`);
  the dry run builds and checks both jobs and stops before sending (`dry_run_fez_1224.txt`). Seconds: the readout job
  4.8 s and the batch 19.8 s by the formula, 24.6 s for the night (psf-os model 5.2 + 20.9 = 26.1 s; with fez's 2 s
  margin per job, 28.6 s).
- B1 PASS: the kingston draft holds "decided 2026-12-25" for N = 30, kingston-only nights and declaring now; no
  [OWNER] mark left; `same_as_fez.py` ALL SAME (`same_as_fez_kingston.txt`).
- B2 PASS: `run_vt_kingston.sh` (the same script with DEV=ibm_kingston; the queue rule on kingston).
- B3 PASS: rule 6: PASS 8, FAIL 0, SKIPPED 6, NOT REACHED 0; the dry run stops before sending with both jobs built and
  checked. Seconds: 24.6 s by the formula (model 26.1 s; with kingston's 4 s margin per job, 32.6 s).
- Harness change, honestly: the first dry runs of both scripts ended in a STOP from a beside line
  (`tools/beside_shares.py` does not read the batch's psf-os manifest), after both jobs had been built and checked.
  The beside line was taken out of both scripts (the kingston draft now says the shares are read beside later), and
  the dry runs were made again: both clean.
- C1 PASS: `gpu/detect_night2.py` puts the same per-qubit delays into readout0 (first, before any rx); section 3 and
  3b say so, "decided 2026-12-25"; no [OWNER] mark left in the draft.
- C2 PASS: build and check on the 2026-12-24 record: 34 of 34 PASS, plan as drawn, every working edge once per k and
  arm, no delay off the grid; the check now holds readout0's delay lengths (`detect2_check_1224.txt`).
- C3 PASS: on made-up counts the score is line for line this morning's (`detect2_fake_score.txt`).
- C4 PASS: the sites are unchanged; the sha256 of the two readout0 circuits changed and `detect_night2_expected.json`
  was remade; `compare_detect_plan.py` SAME; rule 6 PASS 7, FAIL 0, SKIPPED 6, NOT REACHED 0
  (`procedure_dry_detect2_1224.txt`). Seconds: formula 39.2 s, with the delays' term 40.6 s, with fez's margin 42.6 s,
  psf-os model 42.4 s; with the readout job about 49.4 s for the night.
- C5 PASS: `run_detect2.sh`; its dry run on the 2026-12-24 record stops before sending with both jobs built and
  checked and the plan SAME AS THE DECLARATION'S LISTS (`dry_run_detect2_1224.txt`). Its first dry run also stopped at
  the beside line (`tools/beside_shares.py` did not know the new night's manifest); the tool now reads it (the other
  manifests' lines unchanged: the demon night's two recorded beside lines come out the same), and the dry run was made
  again: clean.

## Tonight at home (the owner decides; the order of home's instruction)

VPN ON (GitHub):
1. Take the take-home bundle into the notebook (fast-forward to the workplace's last commit). Declare by copying the
   drafts unchanged into `prereg/` (as on 2026-12-24): the fez addendum and the kingston declaration (and, if the owner
   declares it tonight, the second detection night with `detect_night2_expected.json`). Commit (this is DECL) and push.
2. psf-os 0.4.2: `main` to 819b40a, push, tag `v0.4.2`, push the tag, approve the `pypi` environment (the checklist
   in `notes/drafts_2026-12-25/psfos_042/README.md`).

VPN OFF (IBM; each script copied out of the notebook first; NB, PSFOS = psf-os 0.4.1, PSFVERIFY, OUT_ROOT, DECL,
NIGHT_MACHINE=home):
3. The fez readout-and-batch night: `run_vt_fez.sh` (about 24.6 s by the formula).
4. The kingston night: `run_vt_kingston.sh` (about 24.6 s), after 3 has ended.
5. The second detection night: `run_detect2.sh`, after its declaration; tomorrow or later is fine (about 49.4 s). It
   could also carry fez's batch as a third job under the declaration's own words; the script does not do that today.
