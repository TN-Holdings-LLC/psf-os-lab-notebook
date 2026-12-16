# Prototypes: delays inside control flow, and one time model (no device)

Workplace Claude, 2026-12-16; author The Architect. The owner chose two of the core points listed on 2026-12-16
(delays inside conditional blocks; the two time formulas). **Prototypes, not adopted.** psf-os is not changed; no
declaration, declared tool or record changes. The next group (wall, echo, demon) runs on psf-os 0.4.1 as decided
(plan F); whether and when any of this goes into a later psf-os is the owner's decision. No calibration number is read:
the device records give dt and the time grid only. Nothing is sent.

Environment: psf-os 0.4.1 (e617126), psf-verify 0.1.0, qiskit 2.6.2, numpy 2.5.5, Python 3.13.

| file | what it is |
|---|---|
| `delays_cf.py` | `to_dt`, `delay_dt` / `per_qubit_dt` / `delay_record`, `grid_problems`, `limit_problems`, `refusals`: psf-os's delay handling with every control-flow block opened |
| `time_model.py` | both time formulas as two rows of one table, one function `seconds(..., row=)`; `DEFAULT = None` until the owner chooses |
| `compare_delays.py` | nine hand-made circuits through psf-os 0.4.1 and the prototype, along a job's own path (dt rewrite, QPY, limit, grid, price) |
| `compare_records.py` | every recorded job with charged seconds (126) through both: delays seen, control flow, both time rows beside the charged seconds |
| `test_proto.py` | 18 tests; 18 passed (`tests_2026-12-16.txt`) |
| `compare_delays_2026-12-16.txt`, `compare_records_2026-12-16.txt`, `compare_records_2026-12-16.json` | the outputs |

## 1. Delays inside control flow

What psf-os 0.4.1 does (read from the code, then run): `delays_to_dt`, `delay_record` and `cost._delay_dt` walk the top
level of a circuit only; `delay_grid_problems` opens if_else blocks (not for loops, switch or box) and checks delays in dt.

What the hand-made cases show (`compare_delays_2026-12-16.txt`, ibm_fez record: dt 4e-9 s, min_length 2 dt):

- **A unit is lost inside a block.** A delay of 3 us inside an if_else is not rewritten; QPY keeps the number and drops
  the unit, so the job file holds 3 dt (12 ns) instead of 750 dt. The prototype writes 750 dt. With 1 us the job file
  holds 1 dt, which the grid check refuses only because 1 is below min_length 2.
- **The 100 us limit and the price miss it.** 30 000 dt (120 us) on the top level is refused by psf-os; the same delay
  inside an if_else passes and is priced 0 s. The prototype refuses it and prices 0.48 s at 4 000 shots.
- **for loops:** 3 x 40 us is seen by the prototype as 120 us (refused); psf-os sees nothing. 1 dt inside a for loop is
  off the grid; psf-os does not look inside for loops, the prototype does.
- **while loops** holding a delay have no known length: the prototype refuses them with that reason.
- **No control flow** (case 9 and the tests): the prototype gives exactly what psf-os gives (the rewritten circuits,
  `delay_record`, the grid, `cost._delay_dt`).

Rules the owner chooses (both are implemented): `branch="max"` adds per qubit the longest branch (one branch runs per
shot; an upper bound of the wait); `branch="all"` adds every branch (the convention `psf-os cost` uses for CZ inside
conditional blocks). Case 5 (60 us | 70 us on one qubit): max 70 us, all 130 us, so only "all" refuses it.

Past records (`compare_records_2026-12-16.txt`): 126 jobs, 49 of them with control flow (1 191 circuits). In **none**
does the prototype see a different delay than psf-os: no past job held a delay inside a block. The gap matters for
circuits not yet built (a wait inside a conditional block, as a demon-type circuit might hold: a guess, not looked at).

## 2. One time model

`time_model.TABLE` holds "model" (psf_os.job.qpu_seconds: 3 + 0.036 x circuits + 0.00027 x circuits x shots) and
"formula" (psf_os.cost.seconds_formula: 2.6 + 2.69e-4 x circuits x shots); both add shots x the delays. Both rows give
psf-os's own numbers again within 1e-9 (tests), and every recorded `qpu_seconds_model` is given again.

Beside the charged seconds of the 126 recorded jobs (whole seconds, as the device reports them):

| jobs | row | minus charged: median | mean of the absolute gap | range |
|---|---|---|---|---|
| all 126 | model | +1.55 s | 2.84 s | -52.4 .. +16.4 s |
| all 126 | formula | +0.27 s | 1.43 s | -55.4 .. +4.0 s |
| 72 without control flow or delay | model | +1.96 s | 3.03 s | -3.8 .. +13.2 s |
| 72 without control flow or delay | formula | +0.50 s | 1.11 s | -10.2 .. +4.0 s |

The "model" row is above the charged seconds in most jobs, more so with many circuits (its 0.036 s per circuit); as a
limit for refusing an over-long job that leaves a margin. The "formula" row is closer to the charged seconds. Which one
is the rule is the owner's choice; this file does not choose (`DEFAULT = None`).

The largest gap (-52 s) is `ipe-branch-cost-night-2026-11-22`: its device record has no dt (recorded before psf-os
0.3.2), so its delays (4 644 000 dt summed over the circuits) were neither limited nor priced, as psf-os documents. With
the dt of ibm_fez in later records (4e-9 s; an assumption for this record) the delays add 54.8 s: model 114.4 s,
formula 111.4 s, charged 112 s. Its delays are on the top level, so this is not the control-flow gap of section 1.

## Not done

- psf-os is not changed; nothing here is wired into `assemble` or `psf-os cost`.
- No new formula is fitted; the two rows are psf-os's own.
- The rules for loops and branches are proposals for the owner, not decisions.

## Reproduce

```
python -m pytest proto/delays-time -q
python proto/delays-time/compare_delays.py --out proto/delays-time/compare_delays_2026-12-16.txt
python proto/delays-time/compare_records.py --out proto/delays-time/compare_records_2026-12-16.txt --json proto/delays-time/compare_records_2026-12-16.json
```
with psf-os 0.4.1 and psf-verify 0.1.0 importable (compare_records takes about 1.5 minutes here).
