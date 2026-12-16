# psf-os 0.4.2: the plan (no psf-os code changed yet)

Workplace Claude, 2026-12-17; author The Architect. Home's instruction of 2026-12-16e, item 4, after the owner's
decisions of 2026-12-16 03:27 CET (1, 5, 7, 8). **A plan only:** psf-os stays at 0.4.1 (e617126) and the items below
stay prototypes in the notebook until the owner says to write them into psf-os. The nights wall (form B), twirl, G and
Q, echo, demon run on 0.4.1 (plan F); 0.4.2 is used from after the demon night (decision 1).

## What goes in, from which prototype, and the test for each

| # | item (decision) | from | into psf-os | tests to carry over / add |
|---|---|---|---|---|
| 1 | delays inside control flow, counted by **max** (1) | `proto/delays-time/delays_cf.py` | `psf_os/job.py`: `delays_to_dt`, `delay_record`, `delay_grid_problems` open every block; `assemble` refuses a while loop holding a delay; `psf_os/cost.py` `_delay_dt` uses the same count | `proto/delays-time/test_proto.py` (18) as psf-os tests; the demon-shaped cases V0 to V4 (`compare_demon.py`) as a test file; the rule "all" is dropped from the code and named in the spec as not used |
| 2 | the limit = formula + **per-device margin** (2; the owner's decision 1 of 2026-12-16 04:19 CET: fez 2 s, kingston 4 s, marrakesh 11 s, a device with no record 11 s) | `proto/delays-time/time_model.py`, `margin_device.py`, `margins.json` | one table in `psf_os/job.py`: the formula row as the estimate; `assemble`'s refusal tests formula + margin(device) <= max_seconds, the margins read from a file given with the build (the notebook's `margins.json` at the declaring commit), 11 s when the device is not in it; the margin used is written in the manifest; `qpu_seconds_model` kept beside | equality with the old rows (1e-9); a test per device that the margin is what refuses; `margin_device_2026-12-17.txt`'s lists as the expected changes; after each night the notebook's `margin_device.py --write` (a rise is only proposed) |
| 3 | the readout step, rule (e) form (5) | `proto/readout/readout.py` | a `psf-os readout` subcommand (build, score, list) writing notebook-free paths; placement takes the low qubits out through the list's reason e (not by marking them failed) | `proto/readout/test_readout.py` (4); R1 to R3 of `compare_avoid_pays.py` as a regression test on the 2026-12-14 records |
| 4 | R5 by MPS above 14 qubits only (7) | `proto/r5-mps/mps_sim.py` | `psf_os/footprint.py`: `_simulate` keeps the state vector up to 14 active qubits and uses the MPS above; the bound below | `proto/r5-mps/compare.py` M1 (psf-os's 27 R5 tests with both simulations compared) and M3 (200 made-up circuits) as tests; M4's chains of 20 to 30 as a test that a build above 14 no longer stops |
| 5 | spec items 10 to 13 (8) | `proto/spec-p3/` | 10: count keys over `qc.clbits` with spaces removed (one helper used by every reader); 11: `BoundExceeded` and `Unsupported` (both ValueError) in `footprint`; 12: `psf-os cost` takes a per-circuit list (each record's `listed`) when given, the one-list rule otherwise; 13: `psf-os cost` prints the least CZ by KAK beside the count as written | `run_p3.py` P10 to P13 as tests; the 31 + new vectors of the spec |

## R5's bound above 14 qubits (the owner's decision 3 of 2026-12-16 04:19 CET: as proposed below)

Today's bound is a memory budget: branches x 2^n amplitudes <= 2^20 (`MAX_WORK`), and at most 14 active qubits. The
proposal keeps the same budget and counts what the MPS holds:

- **work = the sum over branches of the numbers stored in their tensors (sum over sites of left bond x 2 x right
  bond) <= 2^20**, checked after every measurement and gate; above it the circuit is left unparked and the build
  record says why (as today).
- No separate qubit limit and no bond cap: the simulation stays exact (singular values dropped only below 1e-14 of the
  largest); a circuit whose bond grows is stopped by the work budget.
- Measured on the prototype (`proto/r5-mps/compare_2026-12-16.txt`): a 30-qubit chain with one mid-circuit
  measurement holds 4 branches of bond 16, about 4 x 30 x 2 x 256 = 61 440 numbers, well inside 2^20; the bound that
  matters on long chains becomes the number of branches (each mid-circuit measurement can double it).

## The order of checks on the records (when the code is written)

1. psf-os's own test suite at 0.4.1 and at the 0.4.2 branch (all pass; the new tests above added).
2. `reproduce.py` with `--psf-os` at 0.4.2: all 114 entries SAME, and `--gate-hash` (4 gates) SAME, as for 0.4.1 on
   2026-12-15. Item 1 changes nothing on past jobs (no past job held a delay inside a block, `compare_records`);
   item 2 changes no score (only the refusal test); items 3 to 5 change no recorded output.
3. `proto/delays-time/compare_records.py` and `margin.py` against 0.4.2's functions: the same lists as the prototypes'.
4. The try-builds of the next nights' drafts (wall, twirl, G and Q) at 0.4.2: the same circuits (gate hashes) as at
   0.4.1, so that nothing declared on 0.4.1 would read differently.
5. Only then a release; the nights after the demon night name 0.4.2 in their declarations.

## Not in 0.4.2 (the owner's earlier list): psf-verify's `_sim` in one place, OpenQASM 3 input, gates other than CZ,
devices without dt.
