# Drafts 2026-12-23: one script for the demon night with its two riders; the detection record after three stops

Workplace Claude, 2026-12-23; author The Architect. Home's handover of 2026-12-23. The declared detection night
(93df389c) is not changed. Conditions committed before the work.

## Pass conditions

P1. `run_demon_q90_vt.sh` (new; made from `notes/drafts_2026-12-22g/run_demon_q90.sh` and
    `notes/drafts_2026-12-22n/third_job_block.sh`, both kept) runs, in this order, the readout job, the demon's joined
    job (with the qubit-90 part) and the third job, each after its own queue check (4 or more pending: that job and
    the ones after it are not sent; a stop of the third job never touches the first two).
P2. Its dry run on `results/echo-night-2026-12-21/fetch_in`: every check passes (readout, qubit-90, demon, twin,
    hub), "B, A, C = 2 3 4: SAME AS THE DECLARATION'S", it stops before sending, and the notebook is back on its
    branch. The night's seconds are written (formula and psf-os model).
P3. The three files to be declared (`prereg/drafts-2026-12-22g/demon_q90_night.md`,
    `prereg/drafts-2026-12-22l/verdict_accuracy.md`, `prereg/drafts-2026-12-22l/check_cost.md`) name the same run
    script, nights and tools; their final sha256 are listed. Rule 6 on the two with a device procedure gives no FAIL.
P4. The home procedure draft (each step with VPN; the folder renames for each kind of stop) is written.
P5. The detection night's record template holds the three stops of 2026-12-22 as the handover's table gives them, and
    says that the readout job sent at the first stop is kept as a stop's record and used for no score.

## Outcome (added after the runs)

- P1 PASS: `run_demon_q90_vt.sh` (0656306e): the readout job, the joined job, then `third_job` (pasted from
  `third_job_block.sh`) after the joined job's scores and beside lines; the third job's stops print "STOP (third job
  only)" and return, so the script goes on to `versions.txt` and DONE.
- P2 PASS: dry run with DECL 0656306e on the 2026-12-21 record (`dry_run_demon_q90_vt.txt`): kernel Haswell; readout,
  qubit-90 (19 of 19), demon (8 of 8), twin and hub checks ALL PASS; "B, A, C = 2 3 4: SAME AS THE DECLARATION'S"; the
  joined job 27 circuits; the third job 16 circuits; stopped before sending; the notebook back on work-2026-12-23.
  Seconds: readout 4.8 s (psf-os 5.2), joined 31.7 s (33.1), third 19.8 s (20.9): 56.3 s by the formula (59.2 s), about
  62 s with fez's 2 s per job.
- P3 PASS: the demon draft names the new script and says the verdict batch is a job of its own; the verdict draft
  names the demon night as its first night and the script; its last [OWNER] wording replaced by the owner's decision.
  Rule 6: demon 17 lines, PASS 10, FAIL 0, SKIPPED 7; verdict 9 lines, PASS 5, FAIL 0, SKIPPED 4
  (`procedure_dry_demon.txt`, `procedure_dry_verdict.txt`). The sha256 of the files to declare are in the handback.
- P4 PASS: `今夜の手順_悪魔の晩と3つ目のジョブ.md` (VPN on each step; renames for the first and second stops; the third
  job's stop is not re-run).
- P5 PASS: `detect_record_README_template.md` (a copy of the 22e template, which is kept) with the three stops of
  2026-12-22 from home's handover, and the first stop's readout job (dcl62je3bgfs73dramlg) kept as a stop's record and
  used for no score, no word and no beside line.

## 2-3 (added before its work): gpu/hyp_common.py, couplers undirected (a draft patch for after the demon night)

P6. A patch (`hyp_common_undirected.patch`, not applied to `gpu/hyp_common.py`) makes `chain_of`, `chain_avoiding`
    and `common_checks` compare couplers as sorted pairs with the record's failed couplers removed (the rule of
    `gpu/demon_place.py` since 22j). On the 2026-12-21 record, builds and checks with the patched copy write
    `check.json`, `answers.json` and every run record byte for byte as the unpatched tool for the echo, demon (old and
    rule placement), qubit-90 and wall drafts; and on the made-up record with [32, 33] reversed (22j), the patched
    check refuses a CZ on 32-33 that the unpatched check lets through.

### Outcome of 2-3

- P6 PASS: `hyp_common_undirected.patch` adds `working_pairs(dev)` (couplers less failed couplers, both as sorted
  pairs) and uses it in `chain_of`, `chain_avoiding` and `common_checks`; `gpu/hyp_common.py` itself is not changed.
  On the 2026-12-21 record, builds with an unpatched and a patched copy of `gpu/` wrote the same bytes in every
  `check.json`, `answers.json`, `placement.json` and run record: echo 102 files, wall 14, demon (old placement) 18,
  qubit-90 40, demon (rule placement) 19; all checks ALL PASS. On the made-up record with [32, 33] written [33, 32]
  (22j), a CZ on 32-33: unpatched check PASS, patched check FAIL [(32, 33)]; on the real record both FAIL
  (`hyp_common_reversed_check.py`). To be applied after the demon night.
- Not in this patch, written for the owner: other tools ask psf-os's `working_couplers()` the same way
  (`gpu/edge_scan.py`, used by the detection night; `gpu/split1014.py`; `gpu/avoid_pays.py`; `gpu/newq_common.py`;
  `gpu/twirl_arrow.py`, `gpu/twirl_arrow2.py`; `gpu/weekend_shared_night.py`). On psf-os's records (sorted pairs) it
  changes nothing.
