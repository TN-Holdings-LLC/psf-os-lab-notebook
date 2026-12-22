# Drafts 2026-12-22n: verdict accuracy and check cost, made declarable

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22n, the owner's answers to 22m:
the mirror rule declared as it stands, with one line on what its author knew; twins by a third job on the same night;
N = 30 user circuits, with stopping and extension rules written before; the cost table's open cases filled (floor-only
nights are checks; repair circuits are "OS work", a column of their own); the price USD 1.60 per second; RU not
converted, both usage fields beside. Tonight's detection-night drafts and the demon draft are not changed. These
conditions are committed before any run.

## Pass conditions

N1. `prereg/drafts-2026-12-22l/verdict_accuracy.md` holds decisions 1 to 3 (the line on what the author knew, the
    third job, N = 30 with stop and extension rules) and a "Device procedure" block for the third job.
N2. Rule 6 on it with `results/echo-night-2026-12-21/fetch_in`: no line FAIL.
N3. The try-build of the third job on that record: psf-os's check passes, and the seconds (formula, psf-os model) and
    the night's total with the demon night's joined job are written.
N4. `gpu/verdict_night.py` (new): `fake` writes made-up counts by a noise-free simulation of the job's own circuits
    (never a result); `score` runs on them and gives, for every user circuit, A, the twin verdict and the mirror
    verdict; on noise-free counts every user circuit READS and both verdicts SAY READS.
N5. A run-script draft for the third job (to be added to a night's script; not to tonight's) and its dry run on the
    12-21 record: the check passes and it stops before sending.
N6. `check_cost.md` holds decision 4; the role table's two open combinations are classed; the cost skeleton runs again
    on a made-up job that holds a repair circuit, with that circuit in the "OS work" column.

## Outcome (added after the runs)

- N1 PASS: the draft holds the line on what the author knew (decision 1, as written by the owner), the third job
  (decision 2), N = 30 with no early stop on the data, stops for other reasons only, and no extension without a new
  declaration (decision 3), and a "Device procedure" block.
- N2 PASS: rule 6, 9 lines, PASS 5, FAIL 0, SKIPPED 4 (`procedure_dry_verdict.txt`).
- N3 PASS: the try-build in rule 6: 16 circuits, psf-os model 20.9 s, formula 19.8 s; `twin_check` ALL PASS (3 twins,
  same schedule, RZ multiples of pi/2, stabilizer answers worst 0.0) and `hub_check --mps-steps 4` ALL PASS (worst
  3.8e-11, mirror 1.5e-14; the 8- and 12-step circuits not simulated, as on 2026-11-13). With the demon night: readout
  job 4.8 s + joined job 31.7 s + third job 19.8 s = 56.3 s by the formula (psf-os model 59.2 s), about 62 s with
  fez's margin. Answers sha256 aba52adf..., twin answers 027c6a99....
- N4 PASS after one harness change: `fake` first ran a noise-free MPS simulation of the job's own circuits and did not
  end in 10 minutes; it now writes independent bits with each circuit's noise-free <Z> (the user circuit its answer,
  the twin its twin answer, floor, mirror and sentinel 1). On those made-up counts `score` gave, for all 3 user
  circuits, A READS, r_twin 1.000 SAYS READS, mirror 1.000 SAYS READS, B close.
- N5 PASS: `third_job_block.sh` (a function for a night's script; not for tonight's) and its dry run alone on the
  12-21 record (`dry_third_job.txt`): both checks ALL PASS, the answers' sha256 written, stopped before sending.
- N6 PASS: decision 4 in `check_cost.md`; the role table classes `full_floor` as check and `repair2d` as OS work; the
  skeleton on a made-up job with a repair circuit (`check_cost_skel_fake.txt`): 1 circuit in the OS-work column
  (1.076 s by the formula), checks 7 of 11, money 12.532 s x USD 1.60 = USD 20.05 (made-up numbers), checked by hand.
- Also written: the home procedure draft and the VS second-hand instruction draft for the third job.
