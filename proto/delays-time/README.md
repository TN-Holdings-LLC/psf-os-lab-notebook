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

## 3. Demon-shaped circuits (2026-12-16c): pass conditions, written before the comparison

Home's instruction of 2026-12-16c, item 1: both counting rules (max, all) stay; circuits of the demon's form (feed-forward
on a mid-circuit record, a wait inside the conditional) go through psf-os 0.4.1 and the prototype side by side. Tool:
`compare_demon.py` (new). The circuits are `gpu/demon_night.logical` (theta = pi/2, phi = pi, FF arm, roles B, A, C =
1, 2, 3 as the owner fixed on 2026-12-08), unchanged, with waits added, then `gpu/hyp_common.to_device` (the demon's
own basis translation). Device record: the avoid-pays night's (ibm_fez, dt 4e-9 s, min_length 2 dt); 4 000 shots.

| case | the wait added | expected from the prototype (max / all) |
|---|---|---|
| V0 | none (the demon as drafted) | no delay record; nothing over 100 us; nothing off the grid; delays priced 0 s |
| V1 | if B = 1: x on A, then 2 us on A | 500 dt in the job file; 500 dt (2 us) / 500 dt; priced 0.008 s / 0.008 s |
| V2 | if B = 1: x on A, 60 us on C; else: 70 us on C | 15 000 and 17 500 dt in the job file; 17 500 dt (70 us) / 32 500 dt (130 us); over 100 us: 0 / 1 |
| V3 | if B = 1: x on A, then 30 000 dt on A | 30 000 dt (120 us) / same; over 100 us: 1 / 1; priced 0.48 s |
| V4 | if B = 1: x on A, then 1 us on A; and 20 us on C on the top level before the controlled ry | 250 and 5 000 dt in the job file; 5 000 dt (20 us) / same; off grid 0 |

Pass conditions:
- **D1** V0: the prototype gives exactly what psf-os 0.4.1 gives in every column (job file, delay record, limit, grid,
  price), under both rules.
- **D2** V1 to V4: every number in the table above, exactly, under each rule (the job file read after QPY).
- **D3** after `to_device` every added wait is still where it was put (inside the block, or on the top level); if the
  translation moves or drops one, the item stops and that is reported.
- psf-os 0.4.1's column is reported as it comes; it has no condition.
If D1, D2 or D3 fails, the item stops there and the failure is reported, not fixed afterwards.

### Result (run after the conditions above were committed)

`compare_demon_2026-12-16c.txt`: **D1, D2 and D3 PASS** in all five cases. V0 is the very circuit
`demon_night.logical` builds (operations and qubits in order). What psf-os 0.4.1 gives for the same circuits:
V1 holds 2 dt (8 ns) in the job file instead of 500 dt (2 us); V2 and V3 pass the 100 us limit unseen and are priced
0 s (the prototype: V2 130 us under "all", V3 120 us under both, refused); V4's 1 us inside the block becomes 1 dt and
psf-os's grid check refuses it only because 1 is below min_length 2. Under "max" V2 is 70 us and is not refused; the
rule decides it.

## 4. The charge formula as the rule (2026-12-16c): pass conditions, written before the comparison

Home's instruction of 2026-12-16c, item 2, against the owner's decision 2 of 2026-12-14 ("the rule is the charge
formula, 2.6 + 0.000269 x circuits x shots"; `qpu_seconds_model` stays beside). Tool: `refusal_edges.py` (new), on the
126 recorded jobs of section 2 (`compare_records_2026-12-16.json`, read only).

The limit a job was built against (`max_seconds`) is not written in the manifests; the builders' defaults are 60 s
(`psf_os.job.assemble`, `feedforward`, `grid3d`), 120 s (`gpu/hyp_common.assemble`) and 160 s (`psf_os.entrance`).
So the edges are listed at each of 60, 120 and 160 s.

Expected before looking: model - formula = 0.4 + 0.036 x circuits + 1e-6 x circuits x shots (the delays' term is the
same in both), which is above 0 for every job; so with the formula as the rule **no job is refused that the model let
through**, and a job can only move from refused to let through.

Pass conditions:
- **E1** for every one of the 126 jobs, model - formula equals 0.4 + 0.036 x circuits + 1e-6 x circuits x shots within
  1e-9 s (the reason for every change is then the formula itself);
- **E2** no job with formula > its model;
- listed, no condition: per limit, the jobs with formula <= limit < model (would be let through only under the formula),
  and the jobs with formula <= limit < charged (the formula lets through a job whose charged seconds were over the limit).
If E1 or E2 fails, the item stops and that is reported.

### Result (run after the conditions above were committed)

`refusal_edges_2026-12-16c.txt`: **E1 and E2 PASS**. model - formula is 0.48 to 13.35 s over the 126 jobs, so with the
formula as the rule no recorded job would be refused that the model let through.

- At 60 s, three jobs would be let through only under the formula (`device-d5a-2026-10-28/job_A` 54.25 / 61.75,
  charged 55; `ff-night2-2026-11-17/apps2` and `os3d-heisB-2026-11-08/fez` 58.55 / 61.03, charged 59). In all three the
  charged seconds stayed under 60. (They ran, so they were built against a limit above 60 s; the limit is not recorded.)
- At 120 s and 160 s nothing changes.
- One job is let through at 60 s although charged 112 s: `ipe-branch-cost-night-2026-11-22`, under both rows; its
  record has no dt, so its delays were not priced (section 2). Not a difference between the rows.
- Beside: 53 of the 126 jobs were charged more than the formula (the formula sits near the middle of the charged
  seconds; the model above it). The largest gaps after the ipe job are the 148-circuit jobs of 2026-11-08/09 on
  ibm_marrakesh and ibm_kingston (formula 161.85 s, charged 165 to 172 s). As a limit the formula leaves no margin;
  whether the rule needs one is the owner's choice.

## 5. The margin for the limit (2026-12-17): conditions, written before the computation

Home's instruction of 2026-12-16e, item 1, after the owner's decision 2 (2026-12-16 03:27 CET): the estimate stays
the formula; the limit adds the largest amount by which a recorded job's charged seconds exceeded the formula. Tool:
`margin.py` (new), on the 126 jobs of `compare_records_2026-12-16.json` (read only).

Fixed before computing:
- Two groups. **Priced**: the record has a dt, or the job holds no delay (the formula, with psf-os's delays' term,
  covers everything the job holds). **Unpriced**: the record has no dt and the job holds delays (psf-os before 0.3.2
  neither limited nor priced them; `ipe-branch-cost-night-2026-11-22` is one). They are counted apart; the margin comes
  from the priced group only.
- The margin proposed: the largest (charged - formula) over the priced group, rounded up to the next whole second.
- Listed: the five largest (charged - formula) in each group, with circuits, shots, charged, formula; and, at limits
  60, 120 and 160 s, the jobs whose verdict differs between "formula + margin <= limit" and "model <= limit", and
  between "formula + margin" and "formula" alone.
- **F1** check: every priced job has formula + margin >= charged (by construction; a failure means the computation is
  wrong and stops the item).

### Result (run after the conditions above were committed; `margin_2026-12-17.txt`, `.json`)

- 126 jobs: priced 122, unpriced 4 (`ipe-branch-cost-night-2026-11-22` +55.44 s with 4 644 000 dt of delays unpriced;
  `timing-night-2026-11-18` tmA +3.13 s and tmB +2.59 s; `parallel-night-2026-11-18` +0.96 s).
- Largest charged - formula over the priced jobs: **+10.15 s** (`lc3d-2026-11-09`, ibm_marrakesh, 148 x 4 000); then
  +8.15 s (`os3d-heisE-2026-11-08`, marrakesh), +3.15 s (kingston), +1.82 s and +1.82 s (the balanced nights).
  **Margin proposed: 11 s. F1 PASS.**
- With formula + 11 s as the limit's test: at 60 s, 10 recorded jobs would be refused that the formula alone lets
  through (7 of them the model lets through too); among them four Ohm ruler nights charged 48 or 49 s. At 120 s
  nothing changes; at 160 s one (`utility-depth-2026-11-11`, charged 146 s, formula + 11 = 161.01).
- Beside (after the computation, by the device name in each manifest; `margin_by_device_2026-12-17.txt`): the largest
  excess is +1.34 s on ibm_fez (39 priced jobs), +3.15 s on ibm_kingston (14), +10.15 s on ibm_marrakesh (64). The
  11 s comes from marrakesh's 148-circuit jobs; the coming nights are on ibm_fez. Whether the margin is one number for
  every device or per device is the owner's choice.

## 6. Margins per device (2026-12-17 b): conditions, written before the computation

Home's instruction of 2026-12-17, item 1, after the owner's decision 1 (2026-12-16 04:19 CET): the limit's margin is
per device, fez 2 s, kingston 4 s, marrakesh 11 s, and 11 s for a device with no record. Tool: `margin_device.py`
(new), which reads the records themselves (every `results/**/job` with charged seconds, its manifest's device name, dt
and circuits), so that it can be run again after each night.

Fixed before computing:
- Per device, over its priced jobs (section 5's groups): margin = the largest (charged - formula), rounded up to the
  next whole second, and never below 1 s. A device with no priced job takes the largest margin of all devices.
- **H1**: on the records as of today the tool gives fez 2, kingston 4, marrakesh 11 (the owner's numbers), and 11 for
  a device with no record.
- **H2**: every priced job has formula + its device's margin >= charged.
- Listed: at 60, 120 and 160 s, the jobs whose verdict under "formula + device margin <= limit" differs from the model
  and from the formula alone (and from section 5's single 11 s).
- The update after each night: run `margin_device.py --write proto/delays-time/margins.json`; if a device's margin
  would rise, the tool says so and the new value is written beside the old one for the owner, never into a declared
  night's run (a declaration names the margins file at its commit).
If H1 or H2 fails, the item stops and that is reported.

### Result (run after the conditions above were committed; `margin_device_2026-12-17.txt`, `margins.json`)

- **H1 PASS**: from the records, fez 2 s (largest excess +1.34 s over 39 priced jobs), kingston 4 s (+3.15 s, 14),
  marrakesh 11 s (+10.15 s, 64); a device with no record 11 s. Beside: 5 jobs of 2026-10-28 have no device name in
  their manifests; the rule gives that group 1 s (+0.97 s). A coming night always names its device, so the group only
  shows in this list.
- **H2 PASS**.
- Changes at 60 s: against the formula alone, three jobs would be refused (two marrakesh, charged 59 and 55; one fez,
  `os3d-heisB-2026-11-08`, formula + 2 = 60.55, charged 59). Against section 5's single 11 s, seven jobs are let
  through again (the fez and kingston Ohm ruler nights among them). Against the model: two. At 120 s nothing changes; at
  160 s one fez job is let through again compared with the single 11 s (`utility-depth-2026-11-11`, 152.01).
- Beside: `ipe-branch-cost-night-2026-11-22` (fez, unpriced: its record has no dt) is let through at 60 s by the fez
  margin although charged 112 s; its delays were never priced (psf-os before 0.3.2). Records since 0.3.2 carry dt, so
  their delays are priced in the formula itself.
- The update after each night: `python proto/delays-time/margin_device.py --write proto/delays-time/margins.json`
  (1.5 minutes here). A rise is kept beside as "proposed" for the owner; a declaration names `margins.json` at its commit.
