# The check rules of PSF-Zero, written without Python (draft of 2026-12-14)

Workplace draft, home's instruction of 2026-12-14 b. **A draft in the notebook; not published, not in docs/.** It
writes down the rules that psf-os 0.4.1 and the notebook's tools already apply; it adds none. Where the code and a
plain reading of a rule part, the difference is listed in `README.md` ("What was found"), not settled here. Each rule
section has the same parts: inputs, outputs, rule, ties, refusals, reference implementation, tests. Small hand-made
cases for every rule are in `vectors.py` (31 cases, all agree with the reference; `vectors_out.txt`).

Words used throughout. A **device record** is what `psf-os fetch` writes: the qubit count, the couplers, the qubits
and couplers marked failed, the clock step `dt` (seconds), the instruction lengths (in dt) and the timing constraints
(granularity, pulse alignment, minimum length). A **working coupler** is a coupler not marked failed; a coupler that
touches a failed qubit can still be a working coupler, and failed qubits are tested on their own. No rule reads an
error rate or any other quality number from the record. A **circuit** is a list of operations on numbered qubits and
classical bits; a **conditional** is a block of operations run only when classical bits hold a given value.

## R1. The time grid and the delay limit (psf-os 0.3.2 / 0.3.3)

- **Inputs:** the circuits of a job; the device record's `dt` and timing constraints.
- **Outputs:** the circuits with every delay written in dt; per circuit its delay (dt and microseconds); refusals.
- **Rule.**
  1. A delay written in a unit of time (s, ms, us, ns, ps) is rewritten as k dt with k = duration / dt. It must be
     a whole number: |k - round(k)| <= 1e-6, else refused.
  2. A delay of d dt is on the device's time grid when d is a multiple of the granularity g, a multiple of the pulse
     alignment a, and d = 0 or d >= the minimum length m. A record without timing constraints checks nothing.
  3. A circuit's delay is the largest, over its qubits, of the sum of the delays on that qubit. A circuit whose delay
     is over 100 us (`DELAY_LIMIT_US`, the owner's value) is refused unless the user passes `allow_long_delay`.
     Steps 3 and 4 need the record's dt; without it the delays (already in dt) are recorded in dt only, neither
     limited nor priced.
  4. The delays are priced: the job's seconds include shots x (the sum over circuits of each circuit's delay in s).
- **Known gap (the owner's decision 1 of 2026-12-14; written in 2026-12-16):** delays inside conditional blocks are
  not rewritten in dt, not held to the limit, not priced, and checked against the grid only inside if_else blocks and
  only when already in dt; qiskit's QPY then keeps such a delay's number and drops its unit. A later small psf-os
  version counts them (prototype: the notebook's `proto/delays-time/`, both counting rules "max" and "all" kept for
  the owner).
- **Ties:** none (every test is a comparison of integers, or of one number with the limit).
- **Refusals:** a delay in a unit of time when the record has no dt; a delay that is not a whole number of dt; a delay
  off the grid (the first one is named); a circuit over the limit (the longest is named). Every refusal happens before
  anything is written.
- **Reference implementation:** `psf_os/job.py`: `delays_to_dt`, `delay_grid_problems`, `delay_record`,
  `DELAY_LIMIT_US`, `assemble` (where they are applied, in that order: convert, limit, grid, then the time model).
- **Tests:** psf-os `tests/test_units_charge.py` (8: conversion, pricing, the limit refusing before writing, no dt) and
  `tests/test_checks_durations.py::test_a_delay_off_the_time_grid_is_refused`; `vectors.py` R1 (7 cases). The
  nights' manifests record the delays ("delays": dt_seconds, limit_us, per circuit dt and us).

## R2. The CZ count and the cost reading (psf-os 0.4.1, `psf-os cost`)

- **Inputs:** a built job (circuits, device record, shots); optionally a per-CZ retention r as a low and a high end,
  given by the user from the user's own records (there is no default); optionally an avoid list (for R3).
- **Outputs:** per circuit: the CZ count, the edges that carry a CZ, the most CZ on one qubit, the length in dt, the
  delay in dt, the number of CZ layers and the R3 result; in all: the same summed or ranged, and the seconds.
- **Rule.**
  1. Every CZ is counted, inside conditionals too, as if every branch ran. A circuit holding a conditional has its
     count marked "upper bound (every branch counted)". **The CZ are counted as written in the circuit as sent**, not
     the least number another circuit for the same operation would need (written in 2026-12-16; proposal, item 13).
     Proposal, beside only: the least CZ of a two-qubit block can be given next to it by KAK (Qiskit's Weyl
     decomposition, `TwoQubitBasisDecomposer(CZGate()).num_basis_gates`): two CZ in a row need 0, rzz(pi/2) as
     compiled is written with 2 and needs 1, the TFIM step's rzz(0.5) is written with 2 and needs 2
     (the notebook's `proto/spec-p3/`).
  2. The most CZ on one qubit = the largest, over qubits, of the number of counted CZ that touch it.
  3. Seconds = 2.6 + 2.69e-4 x circuits x shots, plus shots x the sum of the circuits' delays in seconds.
  4. With r: the whole circuit's retention r^(2 N_cz) and one qubit's retention r^(the most CZ on one qubit), each at
     both ends of r. Which one to read depends on what the job reads (the whole register or each qubit).
  5. The length in dt (only when the record holds instruction lengths): each operation as soon as its qubits allow,
     with the record's lengths (the decision time of a conditional is not in the record and is not counted, so a
     conditional's wait is a lower bound).
- **Ties:** none.
- **Refusals:** none; it is a reading, not a rule ("it does not decide whether the job is sent"). Its exit code is 1
  only when a circuit fails R3.
- **Reference implementation:** `psf_os/cost.py` (`circuit_row`, `job_cost`, `seconds_formula`, `retention`);
  `psf_os/compiled.py` `schedule` (re-exported from `psf_verify.assent`).
- **Tests:** psf-os `tests/test_cost_layers.py` (formulas, parallel CZ, delays priced, the upper bound, the CLI, the
  same numbers as the notebook's prototype `proto/arm-isa`); `vectors.py` R2 (6 cases).
- **Beside:** psf-os also has a second time model, used to refuse an over-long job and recorded in manifests as
  `qpu_seconds_model` ("psf-os model" in the notebook's outputs): 3 + 0.036 x circuits + 2.7e-4 x circuits x shots,
  plus the delays (`psf_os/job.py` `qpu_seconds`). See README, found 2.

## R3. The edge-layer check (psf-os 0.4.1)

- **Inputs:** a circuit; the device record (couplers, failed marks); optionally a set of avoided edges.
- **Outputs:** PASS, FAIL with its problems, or "outside the form (conditional operations): a separate road".
- **Rule.**
  1. The form: layers, each made of one-qubit operations and then CZ on pairs of qubits (no qubit twice in a layer),
     and a tail of one-qubit operations after the last layer. Barriers carry no operation and are dropped (counted).
  2. Reading a circuit into the form: walk the operations in order. Keep, per qubit, t = the number of CZ layers it
     has passed (0 at the start). A one-qubit operation waits for its qubit's next CZ; a CZ on (a, b) goes to layer
     L = max(t_a, t_b), the waiting one-qubit operations of a and b go into the one-qubit part of layer t_a and t_b,
     and t_a = t_b = L + 1. At the end, a qubit's waiting operations go into layer t if that layer exists, else into
     the tail. The order of the operations on every qubit is kept, so the form gives back the same circuit.
  3. Checked against the record: no qubit twice in a CZ layer; every CZ on a working coupler; no CZ on an avoided
     edge; no operation on a failed qubit. An operation on two or more qubits other than CZ does not fit: FAIL.
  4. A circuit with a conditional is not in the form. It is "outside the form" (never a failure) unless a problem of
     step 3 is found in the operations outside its conditionals, which is a FAIL.
- **Ties:** none; the placement is fixed by the walk.
- **One avoid list per job (the owner's decision 3 of 2026-12-14; written in 2026-12-16):** `psf-os cost --avoid`
  holds every circuit of the job to the one list, whatever reason put an edge on it. A job that crosses listed edges on
  purpose in some circuits (the avoid-pays W arm) fails there (3 circuits on 2026-12-14). A per-circuit list comes
  later (prototype: each circuit against its own record's `listed`; on 2026-12-14 no circuit fails, and a CZ planted
  on a G chain's listed edge does; the notebook's `proto/spec-p3/`).
- **Refusals:** none in `check` itself; `psf-os cost` exits 1 when any circuit fails.
- **Reference implementation:** `psf_os/layers.py` (`from_circuit`, `check`, `to_circuit`, `same_wires`,
  `avoid_pairs`).
- **Tests:** psf-os `tests/test_cost_layers.py` (round trip, what does not fit, bad layers, conditionals);
  `vectors.py` R3 (8 cases). In the notebook, every build's `check` holds the same tests on the circuit as sent
  ("qubits", "listed", "cz_count"), and the planted faults of 2026-12-08 c, 2026-12-11 and 2026-12-14 trip them.

## R4. The edge words, the avoid list (a)(b)(c) and the readout rule (e) (the notebook's tools)

R4 runs after a device job: its inputs are counts. It writes the list that R3 reads.

- **Inputs:** the edge scan's counts (per group of edges, a circuit at k = 0 and at k = K, each edge's two ends
  measured); the scan's score; for (e), counts of a readout pair (|0...0> and |1...1> prepared and measured at once).
- **Outputs:** per edge d, its SE, the word and NEGATIVE AT K; the avoid list (edges with reasons, the low qubits).
- **Rule.**
  1. <Z> of a qubit from counts of N shots = (N - 2 N1) / N, N1 the shots reading 1 on that qubit's bit; its SE =
     sqrt((1 - <Z>^2) / N).
  2. Per edge: d = the mean over its two ends of (<Z> at k = 0 minus <Z> at k = K); SE = sqrt(s_a^2 + s_b^2) / 2,
     each end's s the two circuits' SEs in quadrature. **FALLS WITH CZ** when d > 2 SE, **NO FALL SEEN** otherwise
     (with d and SE as computed, not rounded). **NEGATIVE AT K** when the ends' mean <Z> at K is below -2 x its SE
     (SE = sqrt(sK_a^2 + sK_b^2) / 2). The score file writes d and SE rounded to 4 decimals.
  3. An edge is avoided for (a) NEGATIVE AT K; (b) being among the top share s (0.25) of the scored edges by d as the
     score file writes it (4 decimals), the number taken being round(s x edges) with halves rounded to even;
     (c) touching a qubit whose mean <Z> over its k = 0 readings (one per scanned edge it is on) is below 0.5.
     (c) was written after data were seen: for placing circuits only, never a word of a declaration.
  4. (e): per qubit, P(0 | |0>) = the mean over its readout0 readings of (1 + <Z>) / 2 and P(1 | |1>) = the mean over
     its readout1 readings of (1 - <Z>) / 2. A qubit is low when the smaller of the two (the one present, if only
     one was measured) is below 0.90; every scored edge touching a low qubit is avoided for (e). (e) was written after
     data were seen: for placing only.
  5. **Count keys (the owner's decision 4 of 2026-12-14; written in 2026-12-16):** a key is read with its spaces
     removed, its rightmost character being classical bit 0. With one classical register (every record so far) that
     is the whole rule. **Proposal for two or more registers (item 10; the owner chooses):** the same, over the
     circuit's classical bits in order (`qc.clbits`), which is how `join_data().get_counts()` writes keys ("1001" for
     a[0] = 1, a[1] = 0, b[0] = 0, b[1] = 1) and how the older spaced form ("10 01", the last register first) reads
     once its spaces are removed. The other reading, the spaced words taken left to right as the registers in order,
     gives a's bits to b and is not used.
  6. The count of (b) rounds halves to even (decision 4, as now): 0.25 x 170 = 42.5 gives 42; 0.25 x 174 = 43.5 gives 44.
- **Ties:** (b) ranks by d (4 decimals) from the largest, ties broken by the edge's qubit numbers (smaller first).
- **Refusals:** none in the rules; the tools stop on missing files.
- **Reference implementation:** the notebook's `gpu/edge_scan.py` (`cmd_score`), `gpu/split1014.py` (`_z`),
  `tools/avoid_edges.py` (`main`), `tools/avoid_edges_v2.py` (`readout_shares`), `tools/avoid_edges_e.py`.
- **Tests:** `reproduce.py` (the edge scans of 2026-12-07, 2026-12-09 K and 2026-12-12 F, and the K and F avoid lists
  through `tools/rescore_avoid_edges.py`); the second hands of the home VS and the workplace VS (own code, the same
  words and lists); `vectors.py` R4 (7 cases).

## R5. Waiting in |0> (psf-os 0.3, "park")

- **Inputs:** a logical circuit with mid-circuit measurements or conditionals.
- **Outputs:** the circuit with an X before and after the wait on the qubits put in |0>, and a record of what was
  parked; or the circuit itself.
- **Rule.**
  1. Fence the waits: a barrier on every qubit before each mid-circuit measurement group and around each run of
     conditionals. A wait is a full barrier followed by a measurement group (with the conditionals after it, up to the
     closing barrier) or by a run of conditionals. Measurements at the end (nothing but measurements and barriers after
     them on any qubit) are not waits.
  2. Simulate the circuit without noise, branching on every measurement, and read each waiting qubit (not measured in
     the wait and not inside its conditionals) at the wait's start.
  3. **Always rule:** a waiting qubit in |1> in every branch is parked: X before the wait, X after it.
  4. **Likely rule (0.3.1, on by default):** after 3, a waiting qubit whose probability of |1>, over the branches
     with their weights, is above 0.5 is parked, with a barrier on the parked qubits and the wait's own qubits only.
  5. Both checked: the noiseless distribution of the classical bits is the same as before (to 1e-9), else not built;
     on the device the compiled CZ count must not change, and the compiled circuit must keep the parking
     (`check_parked`).
- **Two kinds of stop (proposal, item 11; written in 2026-12-16):** psf-os tells "over the bound" (left unparked) from
  "cannot take this circuit" by the words of one ValueError. Proposed: two types, `BoundExceeded` and `Unsupported`,
  both ValueError so that callers that catch ValueError keep working (the notebook's `proto/spec-p3/p3.py`). Beside:
  a matrix product state simulation gives the same branches up to 14 qubits and runs on chains of 30
  (`proto/r5-mps/`), which would move the bound from qubits to branches.
- **Ties:** the likely rule parks only above 0.5 (0.5 itself is not parked).
- **Refusals:** a changed distribution; a compiled circuit that did not keep the parking; a changed compiled CZ count.
  Above the simulation's bounds (14 active qubits, 2^20 branch-amplitudes held at once) the circuit is left unparked
  and the build record says why.
- **Reference implementation:** `psf_os/footprint.py` (`fence_waits`, `_windows`, `_decide_always`, `park_waits`,
  `_decide_likely`, `park_likely`), `psf_os/feedforward.py` `build` (the order: fence, always rule, likely rule),
  `psf_os/compiled.py` `check_parked`.
- **Tests:** psf-os `tests/test_park_default.py` (10), `tests/test_park_likely.py` (10), `tests/test_footprint.py`
  (7), `tests/test_checks_durations.py` (the compiled check); `vectors.py` R5 (3 cases). The nights that rest on it
  (qpe-parked 2026-11-21, likely-park 2026-11-22) are in `reproduce.py`, whose re-scores check the scoring, not the
  parking decision.

## Size: what "light" means here, counted from records

Counted on the ibm_fez records named; no time was measured.

| item | count | from |
|---|---|---|
| qubits / failed qubits | 156 / 1 (qubit 72) | `results/edge-repeat-F-2026-12-12/fetch_in` |
| couplers / working couplers | 176 / 175 | same |
| edges scored by the scan | 173 | `results/edge-repeat-F-2026-12-12/edges/score.json` |
| avoid list (a, b, c) | 1 bit per scored edge: 173 bits, 51 set | `.../edges/avoid_edges.json` |
| with (e) from the size night's readout pairs | 53 set (qubit 90 adds 89-90, 90-91) | `notes/drafts_2026-12-14/try_build.txt` |
| reasons kept per edge | 4 bits (a, b, c, e) | same |
| readout rule | 2 shares per qubit for 155 working qubits; per qubit one smaller-of-two and one comparison with 0.90 | `notes/drafts_2026-12-14/try_build.txt` (the small readout job, 2 circuits x 4 000 shots) |
| the scan job that makes the list | 15 circuits, 13 336 operations, 3 460 CZ, 692 delays, 1 038 measurements | `results/edge-repeat-F-2026-12-12/edges/job` |
| R1 on that job | 692 delays x 3 integer tests (granularity, alignment, minimum); per circuit one sum per qubit and one comparison with the limit | same (fez: granularity 1, alignment 1, minimum 2) |
| R3 on the avoid-pays try-build | 18 circuits, 528 CZ: per CZ one look-up in the working couplers and one in the avoided set (1 056 look-ups), plus one failed-qubit test per qubit used | scratch try-build of 2026-12-14 (`notes/drafts_2026-12-14/`), `psf-os cost` |
| R2 on the same job | per CZ two counter steps (its two qubits); 18 lengths | same |
| R4 on the scan | per edge 4 <Z> values from counts, 2 comparisons (word, NEGATIVE AT K); one sort of 173 values for (b) | 2026-12-12 scan |
| R5 | not a look-up: a noiseless branching simulation, at most 14 active qubits and 2^20 amplitudes held at once | `psf_os/footprint.py` |

R1 to R4 are table look-ups, integer tests, counters and one sort, and their memory is a few hundred bits plus the
counts. R5 is the exception: its decision needs a simulation, bounded but not small (README, found 8).

## Where it goes in

- **Inputs:** the device record (fetched); the scan's counts and the readout pair's counts (device jobs of the
  project's own circuits); the user's circuits.
- **Outputs:** the avoid list with reasons; per circuit the checks' PASS / FAIL and why; the cost reading.
- **Where.** Home's view: the build (transpile) stage or the cloud's intake stage, not the control FPGA's stage. The
  workplace agrees, with one point: the rules sit in two places. R4 runs after a device job (it reads counts), so the
  list is made after the scan's result comes back; R1, R2, R3 and R5 run at build, before a job is sent, and read
  R4's list. None of them needs to act during a shot. R1 is the nearest to the pulse level (it reads dt and the
  timing constraints), but it still runs before sending. R5 needs a simulation, which belongs on the build side.

## Does it pay

Waits for AV-1's result.

## The test set: which test checks which rule

| test | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| `reproduce.py`: edge scans 2026-12-07, 2026-12-09 K, 2026-12-12 F (`gpu/edge_scan.py score`) | | | | yes | |
| `reproduce.py`: avoid lists K and F (`tools/rescore_avoid_edges.py`) | | | | yes | |
| `reproduce.py`: the other 106 entries (re-score of the nights' own words) | | | | | scoring of the parked nights only |
| psf-os `test_units_charge.py` (8) | yes | yes (pricing) | | | |
| psf-os `test_checks_durations.py` (13) | yes (grid) | | | | yes (compiled check) |
| psf-os `test_cost_layers.py` (10) | | yes | yes | | |
| psf-os `test_park_default.py`, `test_park_likely.py`, `test_footprint.py` (27) | | | | | yes |
| notebook `check` of every build (qubits, listed, cz_count, ideal, time grid) | yes | yes | yes | | |
| planted faults 2026-12-08 c, 2026-12-11, 2026-12-14 (`notes/drafts_*/`) | | yes (count) | yes | | |
| made-up counts (`fake`) 2026-12-08 c, 2026-12-11, 2026-12-14 | | | | words only | |
| second hands, home VS and workplace VS (own code) | | yes (cost, 2026-12-09) | | yes | |
| `vectors.py` (31 hand-made cases) | 7 | 6 | 8 | 7 | 3 |

The 111 re-scores check scorers: they confirm R4 directly and say nothing about the build-time rules (R1, R2, R3,
R5), which rest on psf-os's tests, the notebook's build checks and the planted faults.
