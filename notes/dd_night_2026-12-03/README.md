# The DD night's preparation (workplace Claude, 2026-12-03; author The Architect; not declared)

Home's instruction 2026-12-03b: prepare a night that runs the fifth to seventh nights' Ohm ruler job with and without
dynamical decoupling (DD) in one job on ibm_fez, as far as a declaration draft, the tools and their checks. Nothing
here is declared; `prereg/ohm_ruler_dd_night_2026-12-03.md` is the draft, with the options for the owner and home to
choose (★). Every number below was built on the 12-01 ibm_fez record
(`results/ohm-ruler6-night-2026-12-01/fetch_in/ibm_fez/dev`) with the sealed 9-pair answers (e581df9d...), psf-os 0.3.3
(e652257), Qiskit 2.6.2, Aer 0.18.4, on the workplace's cloud workspace (2 CPUs).

## Files

- `gpu/ohm_ruler_dd.py`: build, check, queue, score (its docstring says how DD is placed and what check proves).
- `dry_dd.py`: dry runs of the two-arm job (noise-free with each DD copy sampled with its original's seed, and the
  final states compared; or Aer with FakeFez's noise model).
- `procedure_dry_dd_workplace.txt`: rule 6 on the draft (PASS 7, FAIL 0, SKIPPED 3).

## The build (option A-xx: X X in every window it fits)

- build5 rebuilt the sixth night's 175 circuits from the record: the 171 user and readout circuits equal the circuits
  sent on 12-01 gate by gate; the four sentinel pubs differ, as in every rebuild of that record.
- 350 circuits, every record followed by its DD copy. The formula 2.6 + 0.000269 x 350 x 1000 gives 96.7 s; psf-os's
  model 110.4 s.
- Idle windows between operations of the qubits the circuits use: 12 644, 514 216 dt in all; DD in 1 914 of them
  (449 350 dt, 87 %), in 165 of the 175 circuits. The readout circuits and the ring sentinel have no window.
- Check (`check_dd.json`): 175 of 175 pairs PASS on each of the five checks (gates; the same unitary; the sequence fits
  the waits; the time grid; the same qubits).
- The four options of the draft all build and check (175 of 175 on each check); their counts are in the draft's table.

## A fault found and fixed the same morning

The first build (7ff9d3bc) treated a qubit that the circuit only crosses with barriers as having idle windows between
those barriers, and put DD on it: the string-mirror circuits got
pulses on qubits they do not use (all 18 string mirrors, s00 and c00 of every arm and t). The sampling showed it: those DD copies needed more than 28 qubits after compaction,
their originals did not. Fixed in 4c7abab0 (a qubit with no operation but barriers gets nothing; the windows before a
qubit's first operation other than a barrier are never filled) with a fifth check, the same qubits; under that check
the first build fails on exactly those 18 pairs. The first build's VS kit (その14) was replaced by その14b. The workplace VS's own checks (その14b) also found
the 18 pairs; their state overlap stayed 1, so a state comparison alone does not see this fault.

## Without noise, DD is the identity

`dry_dd.py OUT --states` on the 350 circuits:
- the final states before measurement (barriers, measurements and delays removed; Aer state vector), compared pair by
  pair: 171 pairs (every pair but the sentinel's 4 pubs, too wide to simulate), largest 1 - |<a|b>| 8.4e-14;
- each DD copy sampled with its original's seed: the same counts in 175 of 175 pairs (the sentinel's pubs not sampled,
  as in every dry run);
- `ohm_ruler_dd.py score` on those counts: scores3.json and scores5.json of the two arms byte for byte the same; every
  ruler's difference (120 rows) and every mirror's (126 rows) exactly 0.

## With FakeFez's noise model (reference only)

`dry_dd.py OUT --fake-fez`: Aer's matrix product state with qiskit-ibm-runtime's FakeFez noise model on the full
circuits. A local copy of a device's properties, not tonight's device; Aer adds no noise to idle time that is not
written as a delay, so the no-DD arm's waits are noise-free in this simulator and the DD arm's waits carry the
delays' relaxation and the pulses' gate errors. Its difference between the arms is therefore not an expectation for
the device, in either direction. Not completed at the workplace: on the cloud workspace's 2 CPUs the full job did
not finish in about 12 minutes of CPU time (the container restarted during it), and even one t = 3 |0> mirror with its
noise model took more than 5 minutes. Handed to the workplace VS's POD (more CPUs), with a time limit.

## psf-verify 0.1 and delays

`psf_verify.build.checks` accepts a DD circuit (a t = 3 user circuit of option A-xx, 30 delays): the floor, the |0>
mirror and the twin are built, and they carry the delays (the floor 30, the mirror 60, the twin 30). The scoring of
the night itself is the notebook's (score5 per arm).

## The workplace VS's second hand (その14b)

With its own scripts, not the workplace's tool: the 350 circuits rebuilt from the record give the workplace's gate
hashes for every circuit; on both its build and the workplace's, the order, the gates, the measured clbits and the
qubits touched agree, and the largest 1 - |<a|b>| is 8.5e-14; the tool's check FAILs on each of three planted faults
(an x turned into sx, a longer delay, a 1 dt delay); the heaviest circuit (22 qubits, 1000 shots) samples in 1.9 s;
its own scheduler also finds no window in the sentinel, and 12 644 windows and 514 216 dt, record by record as the
workplace's.

## The owner's choices (2026-12-03, home's instruction c)

X X in every window it fits (the build's `--seq xx --min-window 0`), DQ1 and DQ2 read by R2 (pooled over the three
arms) with R1 beside, at most 2 pending jobs on ibm_fez, ibm_fez fixed. The draft now names only these; `score`
writes the two questions' words (`dq` in dd_side.json). Rule 6 on the draft again: PASS 7, FAIL 0, SKIPPED 3
(`procedure_dry_dd_workplace.txt`). `run_dd_night.sh` is the draft of home's run script (home's 11-27 form: the
declaring commit and psf-os e652257 checked, the device fixed, the pick rule recorded only, the queue rule, no run if
the build or a check fails).

## The ring sentinel is built a little differently on each machine (seen again on 2026-12-03)

The workplace VS rebuilt the 350 circuits with the draft's procedure (その17): 342 of 350 gate hashes equal the
workplace's; the 8 that differ are the ring sentinel's 4 pubs and their DD copies (40 qubits). The shape is the same; on
each of the 40 qubits, two RZ angles differ, by 0.127 rad in all. The same holds against the circuits sent on 12-01
(there by 0.255 rad: on 12-01 the angle was pi/4, the workplace's rebuild gives 0.658), and the workplace's build is the
same on every run (the hash seed changes nothing). Library versions are the same on the VS's POD and the workplace
(Qiskit 2.6.2, numpy 2.5.3), so the machine is what is left (guess, not measured: a numerical step of the sentinel's
compilation). Every rebuild of a record since the fifth night has shown its sentinel pubs differ in this way. It does
not touch the DD night's reading: the sentinel is scored by psf-os as before, its DD copies equal their originals (no
window), and check compares each DD copy with the original built that night on that machine.

The run script's draft now prints its STOP line before stopping (under set -e and pipefail a bare failing pipeline
ended the script first; found by the workplace VS).

## FakeFez, t = 1 and t = 3 only (the workplace VS's POD, その18; reference only)

`dry_dd.py --fake-fez --only t1,t3` on the 350 circuits, then `score`: 3 567 s on a POD with about 14 CPUs. The t = 4
circuits (126 of them, over 180 s each) were not sampled; their rows and DQ2 are not read (their counts are all 0).

- FakeFez's noise model is far heavier than ibm_fez's nights: the raw W at t = 3 does not read in any arm without DD
  (ratios 0.55, 0.66, 1.07; the device's 12-01 night read 0.060, 0.128, 0.255).
- DQ1 (R2): (d) +0.282 without DD, +0.299 with, difference +0.018 (SE 0.034); (de) +0.175 and +0.212, +0.038 (0.049);
  the raw W excess +0.539 and +0.543, +0.004 (0.024): NO CHANGE SEEN for all three, and R1 the same in every arm.
- The workplace VS recomputed DQ's 28 words by hand from these numbers and from a seeded noise-free run: all equal to
  score's.
- Aer adds no noise to waits not written as a delay, so the no-DD arm's waits are noise-free here: the simulator
  cannot show what DD does on the device. These numbers are not an expectation for the night.
