# Ohm rulers with and without dynamical decoupling, one night on ibm_fez, 2026-12-03, second declaration (queue limit 3) (Heron)

Second declaration for the same night. The first (`prereg/ohm_ruler_dd_night_2026-12-03.md`, f90cbed6) stopped at
its queue rule at the fetch of 11:30 CET (ibm_fez 3 pending, limit 2; `results/dd-night-2026-12-03`): nothing was
built or sent. The owner, 2026-12-03 19:32 JST, after seeing that count: "3件なら問題ない". This file is the first
declaration word for word except this paragraph, the title, the queue limit (at most 3 pending jobs on ibm_fez; 4 or
more: no run) and the rule 6 file. The limit was raised after the queue count was seen; the count is no result of the
test, and no device data of this test has been seen. The first declaration is not edited: its "no run that night" holds
for its own run; this is a second run under its own declaration.

The Ohm ruler nights ended with the seventh (the owner, 2026-11-29: "two more device nights, then stop"). This night
is a new question opened by the owner on 2026-12-03, not an eighth night of that series: it runs the fifth night's job
unchanged as one arm and the same circuits with dynamical decoupling (DD) written into them as a second arm, in one
job. Tools: `gpu/ohm_ruler_night5.py` unchanged (declared 75787d8c), new `gpu/ohm_ruler_dd.py`; psf-os 0.3.3
(e652257), under `prereg/README.md` rules 3 to 6. Everything not said to differ is the sixth night's declaration
(`prereg/ohm_ruler6_night_2026-12-01.md`) word for word.

## What differs from the sixth night

- **Two arms in one job, 350 circuits.** Arm "no DD": the fifth night's 175 circuits exactly as build5 makes them.
  Arm "DD": the same 175 circuits with a DD sequence in their idle windows (below). Every record is followed by its DD
  copy in the job (psf-os sorts records by name; the copy is `<name>_dd`), so the two arms run interleaved, circuit by
  circuit. SamplerV2's own DD and twirling stay off (`psf_os/ibm.py` OPTIONS, unchanged).
- **Each arm is scored by score5, unchanged**, as if it were the night's only job (`ohm_ruler_dd.py score` hands each
  arm's counts to score5 in build5's order).
- **Predictions** only on the no-DD arm, from earlier records (below). **The DD arm's effect is not predicted**: it is a
  beside question, whose reading is fixed here before the data (below).
- **A queue rule** before the build: no run when ibm_fez shows 4 or more pending jobs at the fetch (at most 3: run).
- Nothing else: circuits, rulers, words, tables, sealed answers and score5's arguments are the sixth night's.

## Why

psf-os sends every job with DD and twirling off. DD reads no calibration map and corrects no result: like parking an
idle qubit at |0>, it changes only what the circuit does while a qubit waits, and it is written into the circuit as
sent. Two things left open by the ruler nights may sit in those waits:

1. **The t = 3 lean.** Paper 12 could not say why the rulers' d leans positive at t = 3 (on fez every ruler on 11-26;
   (de) +0.011 / +0.038 / +0.033 on 12-01). If the lean comes from what happens on qubits while they wait inside the
   light cone (or on their neighbours), DD should make it smaller; if it does not change, the waits are not its cause
   (or DD does not reach them).
2. **101 to 104 on fez.** At copy drow 4, physical 101, 102, 103 and 104 sat low on the t = 4 |0> mirror on four
   nights (11-24, 11-25, 11-26, 12-01; on 12-01 all twelve below 0.22). If the low values come from idle time, DD
   should raise them; if not, the cause is elsewhere.

## Circuits

- Arm "no DD": as the sixth night (`build5 --pairs-t 1:7 3:7 4:9`): A0, A1, A2, t = 1, 3, 4, seed 20261124; 7 pairs
  at t = 1 and 3, 9 at t = 4; one |0> mirror and two string mirrors per (arm, t); 6 readout circuits; the ring
  sentinel; 175 circuits.
- Arm "DD": `gpu/ohm_ruler_dd.py build`. Each circuit is scheduled as late as possible with the device record's
  instruction lengths (x, sx, cz, measure, reset; read from the record as allowed on 2026-11-23, no error number). On
  each qubit, an idle window is the time between two of its consecutive operations (a barrier counts as one); the time
  before a qubit's first operation other than a barrier (still |0>) and after its last are never filled, and a qubit
  the circuit only crosses with barriers gets nothing. **Every window the block fits gets X X** (13 dt or more, with
  every delay in it at least the device's min_length; spacing 1/4, 1/2, 1/4 of the free time), filling it exactly;
  nothing else in the circuit moves and no other delay is added. The gates stay CZ, RZ, SX, X with delays and
  measurements (`build --seq xx --min-window 0`).
- **Pre-run check** (`ohm_ruler_dd.py check`, also at the end of build), for every DD circuit against its original:
  only cz, rz, sx, x, delay, measure, barrier; the same unitary (per qubit the same multi-qubit operations,
  measurements and barriers in the same global order, and between two of them the same one-qubit product up to a
  global phase; this covers the sentinel's wide circuits too); the sequence fits the waits (both scheduled as late as
  possible: equally long, every multi-qubit operation, measurement and barrier at the same time); every delay on the
  device's time grid; the DD copy acts on the same qubits as its original (barriers aside). ALL PASS or no run, as
  check5.
- The readout circuits and the ring sentinel have no idle window between operations, so their DD copies equal them
  (on the 12-01 fez record).

## The DD sequence and windows (the owner's choice, 2026-12-03: X X in every window it fits)

Counts from the 12-01 ibm_fez record; the night builds from its own record. Over the 175 circuits there are 12 644
idle windows between operations of the qubits the circuits use, 514 216 dt in all (dt = 4 ns); most windows are 6 dt
(an sx beside a cz) and too short for the block. The circuits are 421 to 1 867 dt long.

- X X goes into 1 914 windows, 449 350 dt (87 % of the idle time), in 165 of the 175 circuits: 3 828 pulses.
- The user circuits at t = 4 hold most of the idle time (258 thousand dt), then those at t = 3 (107 thousand), the
  string mirrors (95 thousand) and the |0> mirrors (47 thousand); the t = 1 circuits hold little. The readout circuits
  and the ring sentinel have no window.
- On physical 101 to 104 of the t = 4 |0> mirror, every arm gets the block: 4 to 10 pulses per qubit.
- X X refocuses a phase that builds up slowly while a qubit waits (dephasing, a fixed ZZ from a neighbour); flip errors
  during a wait are not refocused by it.

## Answers (sealed), pre-run check

The 11-25 sealed answers (9 pairs, sha256 e581df9d...), as the sixth night: nothing new is sealed; the DD copies are
judged against the same answers (DD is the identity, check above). `check5 OUT/base ANS` on the no-DD arm and
`ohm_ruler_dd.py check OUT/dd` on the pairs: both ALL PASS, or no run.

## Job and seconds (2.6 s + 0.000269 s x circuits x shots; psf-os's model beside)

| plan | circuits | shots | seconds (formula) | psf-os model |
|---|---|---|---|---|
| the sixth night (one arm) | 175 | 1 000 | 49.7 | 56.5 |
| **two arms, interleaved** | **350** | 1 000 | **96.7** | **110.3** |

Built for this draft on the 12-01 ibm_fez record with the sealed answers: 350 circuits, check ALL PASS
(175 of 175 pairs on each of the five checks), X X in every window it fits, as the procedure
below builds it.

## Device and queue (no quality number)

- **ibm_fez, fixed**: the t = 3 lean was strongest on fez, and 101 to 104 are fez qubits. If fez does not build, or a
  check fails, no run (no other device).
- **Queue rule**: `ohm_ruler_dd.py queue OUT/fetch_in/queue.json ibm_fez --max-pending 3` before the build; 4 or more
  pending jobs on fez at the fetch: no run that night. The pending count is the only number read.
- The chain by `gpu/hub_build.py`'s rule; on 11-24 to 12-01 it fell on copy drow 4. At another copy, ODD-2 and
  question 2 are NOT READ.

## Predictions (the no-DD arm only; each grounded on earlier nights)

- **ODD-1: in the no-DD arm, the raw W READS at t = 3 in every arm** (A0, A1, A2). Grounds: held on all six Ohm ruler
  nights (fez 11-24: 0.050, 0.119, 0.261; 11-25: 0.059, 0.109, 0.243; 11-26: 0.071, 0.158, 0.313; 12-01: 0.060,
  0.128, 0.255; kingston 11-27: 0.033, 0.067, 0.118; 11-30: 0.033, 0.072, 0.146).
- **ODD-2: in the no-DD arm, at copy drow 4, physical 101 to 104 sit below tau = 0.3 on the t = 4 |0> mirror in all
  three arms** (score5's OR5-2 field on the no-DD arm; its rule word for word). Grounds: 102 and 104 below tau in every
  arm on four fez nights (11-24, 11-25, 11-26, 12-01), 101 and 103 on three (11-25, 11-26, 12-01; on 12-01 the
  largest of the twelve was 0.218).
- No prediction on the DD arm, and none on the difference.

## Beside questions on DD (read after the data by the reading fixed here; never a verdict)

Each arm's numbers come from its own score5. A difference is DD minus no DD; its SE is the two arms' SEs in
quadrature (`dd_side.json`). The arms share their circuits and run interleaved in one job, so their pair-to-pair
scatter is shared and the quadrature SE overstates the difference's SE (guess, not measured): the reading leans to
"no change seen". `ohm_ruler_dd.py score` writes both questions' words (`dq` in `dd_side.json`, and the end of
`dd_side.txt`) by the rules below; a value with SE 0 is NOT READ (no scatter, as rule 5).

**DQ1, the t = 3 lean.** At t = 3, in each arm A0, A1, A2: the d of rulers (d) and (de), and the raw W excess (W device
minus W exact), in both arms. The reading is **R2**; R1 is set beside it.

| | what is compared | word |
|---|---|---|
| **R2, pooled (the reading)** | per ruler, the mean over A0, A1, A2 of d with DD, against the same mean without (SE: the three arms' difference SEs in quadrature, divided by 3) | **SMALLER WITH DD**: \|mean\| with DD below \|mean\| without and \|difference\| above 2 SE; **LARGER WITH DD**: above and \|difference\| above 2 SE; **NO CHANGE SEEN**: otherwise |
| R1, per cell (beside) | per arm and ruler, d with DD against d without | the same three words |

Reading rows: SMALLER WITH DD in (d) or (de) points to the waits inside the light cone or their neighbours as part of
the lean; NO CHANGE SEEN points away from the waits, or to waits that DD does not reach; LARGER WITH DD points to the
DD pulses adding error of their own. The raw W excess is read beside the rulers: DD may raise the raw signal and the
mirrors alike, which leaves a ruler's d unchanged.

**DQ2, 101 to 104.** The twelve t = 4 |0> mirror values (4 qubits x 3 arms) in both arms, with the binomial SE of each
value at 1 000 shots. The reading is **R2**; R1 is set beside it. NOT READ at another copy than drow 4 (score5's
OR5-2 field NOT READ in either arm).

| | what is compared | word |
|---|---|---|
| **R2, per qubit (the reading)** | per qubit, the mean over the three arms of the difference (SE: the three SEs in quadrature, divided by 3) | **RAISED BY DD**: difference above +2 SE; **LOWERED BY DD**: below -2 SE; **NO CHANGE SEEN**: otherwise; four qubits |
| R1, per value (beside) | each of the twelve: with DD against without | the same three words; the count of each |

Beside: whether all twelve DD values are below 0.3 (OR5-2's rule applied to the DD arm), never a prediction.
Reading rows: RAISED BY DD on most values points to idle time as a cause of the low values; NO CHANGE SEEN points
elsewhere (the qubits' readout or their gates; the readout ruler (e) is read beside, its circuits have no DD).

**Beside, also:** every other cell's and ruler's difference (`dd_side.txt`), the qubits.csv of both arms, and the
tail-minus-head readout change of each arm. None of them is read as a word.

## Dry runs

- Without noise, DD is the identity (check above); `notes/dd_night_2026-12-03/dry_dd.py` samples each DD copy with
  its original's seed and compares the final states (see `notes/dd_night_2026-12-03/README.md`).
- Simulators hold little of what DD acts on (a phase that builds up while a qubit waits, crosstalk during waits); a
  noisy simulator's difference between the arms is recorded beside, for reference only, never as an expectation.

## Device procedure (home)

As the sixth night: GitHub first (VPN ON), push the declaration. Then the device (VPN OFF), from a fresh notebook clone
at the declaring commit, with psf-os 0.3.3 (e652257) on PYTHONPATH and the sealed answers (9 pairs) outside the
repository:
```
python gpu/daily_fetch.py OUT/fetch_in
python gpu/ohm_ruler_night.py pick OUT/fetch_in/queue.json > OUT/pick_rule.txt   # recorded only; DEV is fixed below
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3    # 4 or more pending: no run
python gpu/ohm_ruler_night5.py build5 OUT/fetch_in/$DEV/dev OUT/base ANSWERS_SEALED OUT/base_answers --pairs-t 1:7 3:7 4:9
python gpu/ohm_ruler_night5.py check5 OUT/base OUT/base_answers                   # ALL PASS, or no run
python gpu/ohm_ruler_dd.py build OUT/base OUT/fetch_in/$DEV/dev OUT/dd --seq xx --min-window 0
python gpu/ohm_ruler_dd.py check OUT/dd                                           # ALL PASS, or no run
python -m psf_os submit --job OUT/dd/job ; python -m psf_os collect --job OUT/dd/job --wait-min 20
python gpu/ohm_ruler_dd.py score OUT/dd OUT/base_answers --tau 0.3
```
`score` writes `OUT/dd/arms/nodd/` and `OUT/dd/arms/dd/` (each with score5's scores3.json, scores5.json, qubits.csv
and score.txt) and `OUT/dd/dd_side.json` and `dd_side.txt` (with DQ1's and DQ2's words). The home run script:
`notes/dd_night_2026-12-03/run_dd_night.sh` (its draft; the run copy with the declaring commit filled in goes into the record). The `pick` line records only. Rule 6: this block was run
word for word on a try-build (`tools/procedure_dry.py`, the 12-01 ibm_fez record, the sealed 9-pair answers):
`notes/dd_night_2026-12-03/procedure_dry_dd_workplace.txt`, and again at home on 2026-12-03:
`notes/dd_night_2026-12-03/procedure_dry_dd_home.txt` (PASS 7, FAIL 0, SKIPPED 3), and for this second declaration:
`notes/dd_night_2026-12-03/procedure_dry_dd_home_b.txt`.

## Limits

- One night, one device, two arms in one job: the arms share the night's device state, which makes their difference
  readable, but nothing here says how DD behaves on another night or device.
- The idle windows are computed from the record's instruction lengths and an as-late-as-possible schedule. The device
  runs the circuit as sent; how its own scheduler places the original operations around the DD blocks is not known
  from here (guess, not measured: within the waits, because every block is no longer than its window).
- DD adds pulses (3 828 on the 12-01 record), each with its own small error; a LARGER WITH DD word can come from them.
- The readout circuits and the sentinel have no DD; a readout change between the arms comes from the job, not from DD.
- Not error correction, not post-selection: every shot counts; DD is a change of the circuit as sent, declared before
  the data, the same for every circuit of its arm.
