# Drafts of 2026-12-21: the detection night (form B), pass conditions of the pre-check

Workplace Claude, 2026-12-21; author The Architect. Home's instruction of 2026-12-21, item 1 (the owner's choice of
form B on 2026-12-18: show, in numbers, what the standard flow does not do: detection rate and false-alarm rate,
beside "doing nothing").

This README is written and committed before any build or simulation of the draft is run. The conditions below are
not moved afterwards; a harness fix is reported as such.

## What is drafted here

- `prereg/drafts-2026-12-21/detect_night.md`: the draft declaration (not declared). Faults with known answers are
  planted on the device in one job, beside clean copies of the same circuits; the existing tools' rules (edge scan
  reasons a and b; readout rule e at 0.90) are applied to each arm unchanged.
- `gpu/detect_night.py`: build, check, split and score of that job. The clean arm's scan circuits are
  `gpu/edge_scan.py`'s `circuit` (imported, not changed); its readout circuits are `gpu/readout_pre.py`'s with one
  delay per qubit placed where the qubit is in |0> (so that both arms are equally long).
- `notes/drafts_2026-12-21/sim_detect.py`: a pre-check with made-up counts from this desk's own simple noise model
  (per-qubit relaxation and readout flips, per-edge depolarising CZ error, all numbers invented and written in the
  file; no device error number, no fake backend). Its outputs are never results.

## Pass conditions of the pre-check (fixed now)

P1. `detect_night.py build` on the fez device record of 2026-12-20 (`results/qubit-first-2026-12-20/fetch_in/
    ibm_fez/dev`) with the draft's defaults ends with `detect_night check ALL PASS`. The check includes: the clean
    arm's scan circuits equal `edge_scan.circuit`'s; every planted circuit without noise returns the same ideal
    outcome as its clean copy (|0...0> for the scan and readout0, |1...1> for readout1, apart from the planted
    rotation, whose ideal P(1) is written); every delay fits the device's time grid; no failed qubit or coupler is
    touched.
P2. The seconds by the formula 2.6 + 2.69e-4 x circuits x shots, plus the delays' term and fez's 2 s margin, are
    written; they are at most 60 s at the defaults. (Not a pass condition of the night; a number for the owner.)
P3. `sim_detect.py` scenario `default` (the draft's plant strengths), three noise-model seeds: `detect_night.py score`
    runs through every step and writes, for each of the three plant kinds, the detection rate, the location-hit rate
    and the false-alarm rate with their SEs over sites, and the words. Each kind's detection word is FLAGS PLANTED
    SITES in at least 2 of the 3 seeds.
P4. Scenario `zero` (every plant at strength 0, so the planted arm is the clean arm's circuit in content): each kind's
    detection word is NOT SHOWN in at least 2 of the 3 seeds.
P5. Scenario `drift` (the default plants, and a random fifth of the qubits given a worse readout in the planted arm
    only, to stand for the device changing between the arms): the readout false-alarm word FALSE ALARMS SEEN comes
    out for at least one of the two readout kinds in at least 2 of the 3 seeds.
P6. Across P3 to P5, every word of the draft comes out at least once. A word that never comes out is reported as
    such, with the reason, and is not adjusted afterwards.

If P3 to P6 fail, the failure is reported as it is; the draft's strengths are not tuned on the simulation's numbers
without the owner's decision.

## Outcome of the pre-check (added after the runs)

P1 PASS (34 of 34 circuits, every working edge once per k and arm, no delay off the grid). P2: 42.0 s with fez's
margin at the defaults. P3 PASS (FLAGS PLANTED SITES for every kind in 3 of 3 seeds). P4 PASS (NOT SHOWN for every
kind in 3 of 3). P5 PASS (FALSE ALARMS SEEN for both readout kinds in 3 of 3). P6 PASS: every word came out at least
once. The guard value NOT SCORED (no eligible site) never came out; it is not a word.

Harness fix, before the zero scenario was run: `score` first counted the delay kind's planted sites only when the
delay was moved, so at strength 0 the delay kind had no planted site. It now always uses the plan's sites (at
strength 0 they are planted at strength 0). Nothing else was changed after the first run.

Commands (OPENBLAS_CORETYPE=Haswell, venv of psf-os 0.4.1):

    python gpu/detect_night.py build results/qubit-first-2026-12-20/fetch_in/ibm_fez/dev W/b_default
    python gpu/detect_night.py build results/qubit-first-2026-12-20/fetch_in/ibm_fez/dev W/b_zero --r 0 --theta 0 --move-delay 0
    # per scenario and noise seed s in 1 2 3, on a copy O of the build:
    python notes/drafts_2026-12-21/sim_detect.py O DEV --scenario default|zero|drift --noise-seed s
    python gpu/detect_night.py split O && python gpu/detect_night.py score O

Score files: `sim/<scenario>_<seed>_score.txt` (made-up counts; never a result).
