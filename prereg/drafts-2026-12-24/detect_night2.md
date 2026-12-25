# DRAFT (not declared): the second detection night (form B)

Workplace Claude, 2026-12-24; author The Architect. Home's instruction of 2026-12-24b; the owner's decisions of the
same morning: couplers read per edge by the arms' difference over its SE, the line set by a drift check on made-up
numbers; the two readout kinds at three strengths. In the form of `prereg/detect_night_2026-12-22.md` (declared
93df389c; its record `results/detect-night-2026-12-22/`, run 2026-12-23). **The readings below were formed after the
first night's data were seen** (the home VS's note of 2026-12-23); the first night's words are not changed by them.
**Not declared.** The open choices were decided by the owner on 2026-12-24 (home's instruction of 2026-12-24c; each
marked "decided 2026-12-24" below); one open mark was added on 2026-12-25 when the tool was written (section
3b: readout0's delays), and decided on 2026-12-25: none is left. Tool: `gpu/detect_night2.py`, **to be written** after the
tool fixes that follow the demon night (decided 2026-12-24, 6).

**Left before this can be declared:** (2026-12-25, workplace: items 1 to 4 done, `notes/drafts_2026-12-25/detect_night2/`)
1. Done: `gpu/detect_night2.py` (build, check, fake, score), written after the four tool fixes of 2026-12-25.
2. Done: rule 6 on the 2026-12-24 record: PASS 7, FAIL 0, SKIPPED 6, NOT REACHED 0.
3. Done: section 3b below and `prereg/drafts-2026-12-24/detect_night2_expected.json` (the draw and the 34 circuits'
   sha256 on the 2026-12-24 record).
4. Done: the seconds from the try-build (section 3).
5. Done 2026-12-25b: the run script `notes/drafts_2026-12-25b/run_detect2.sh` (the first night's with the tool's name,
   the expected file and the folder's name changed); its dry run on the 2026-12-24 record stops before sending with
   both jobs built and checked and the plan the same as the expected lists. Left: the owner's declaration.

## 1. Question

As on 2026-12-22: when a fault with a known place is put on the device, do the rules flag that place, how often do
they flag places where nothing was put, and does the flag land on the right place? New on this night: the coupler
rule reads each edge against itself in the other arm (no rank, no fixed number), and the readout rules are asked at
three strengths, so that the night gives where a weak fault is missed. Each number is written beside "doing nothing"
(a run of the same circuits with no per-site check flags no site: 0 and 0). The reference is not Qiskit, nor any
compiler's quality. No calibration number is read, here or in the pre-check.

## 2. What changes from the first night, and why

| | first night (2026-12-22) | this night |
|---|---|---|
| coupler rule | reasons a or b (top quarter by d, 43 of 173 per arm) | z = (d_P - d_C) / sqrt(SE_P^2 + SE_C^2) > 4 (section 4) |
| coupler sites eligible | not flagged in arm C | every edge (the rule is already a difference) |
| rotation plant | rx(0.8) on 12 qubits | rx(0.4), rx(0.8), rx(1.2) on 8 qubits each |
| delay plant | 10 000 dt on 12 qubits | 5 000, 10 000, 20 000 dt on 8 qubits each |
| d in the rule | rounded to 4 decimals | unrounded (`score_raw.json`) |

Why (after the first night's data, the VS's note): a fixed number of top edges lets a planted edge that rises push
another out and removes planted edges already near the top; 5 of 12 planted edges left the count that way, and 110-111
rose from d 0.0005 to 0.146 and still fell at the line (44th, tied). One strength gives one point, not where a fault
is missed. The rounding of d to 4 decimals could change a flag at a tie.

## 3. The job (one job, 34 circuits, as the first night)

Arm C (clean) and arm P (planted), the same circuits apart from the plants.
- Scan part (15 circuits per arm): `gpu/edge_scan.py`'s circuits, k = 0, 4, 16, spacing 1, every working edge once
  per k. Arm C is `edge_scan.circuit` itself.
- Readout part (2 circuits per arm): `gpu/readout_pre.py`'s readout0 and readout1 on every working qubit; in both
  every qubit carries a delay placed while it is in |0> in arm C (and for unplanted qubits in arm P), of the length of
  its strength for the delay qubits and 10 000 dt for the others, so both arms are equally long; in readout0 the delay
  comes first, before any rx (decided 2026-12-25: delays in both readout circuits, as on the first night).

Plants:

| kind | sites | what is planted in arm P | ideal operation | rule |
|---|---|---|---|---|
| coupler | 12 edges, no two sharing a qubit | each scan CZ of the edge played 3 times (barriers between) | unchanged (CZ^3 = CZ) | section 4, z > 4 |
| rotation | 24 qubits: 8 at rx(0.4), 8 at rx(0.8), 8 at rx(1.2) | rx just before readout0's measurement | P(1) = 0.039, 0.152, 0.318 | rule e, share P(0 \| \|0>) below 0.90 |
| delay | 24 other qubits: 8 at 5 000, 8 at 10 000, 8 at 20 000 dt (20, 40, 80 us) | readout1's delay moved from before the x to after it | unchanged | rule e, share P(1 \| \|1>) below 0.90 |

**Sites per strength: 8.** Reason: with circuits' sites as the unit and p = (x + 0.5) / (n + 1), the SE of a rate
that finds every site (x = n) falls below 0.1 from n = 7 (n = 7: 0.092; n = 8: 0.081); 8 makes the three strengths
equal and keeps 48 of the 155 working qubits planted, 107 left for false alarms (decided 2026-12-24, 2: 8 per
strength, 24 per kind, 48 in all).

**The draw.** By `random.Random(20261224)` from the night's own device record (the first night's rule, a new seed):
the working edges that touch no failed qubit as (smaller, larger), sorted, shuffled, and the first 12 sharing no
qubit; then the working qubits sorted and shuffled with the same generator: the first 8 rx(0.4), the next 8 rx(0.8),
the next 8 rx(1.2), then 8 at 5 000, 8 at 10 000, 8 at 20 000 dt. The draft's list on the 2026-12-23 record will be
written here when the tool exists (section 3b of the first night's form). The seed 20261224 (decided 2026-12-24, 3).

**3b. The draw on the 2026-12-24 record** (`results/demon-q90-vt-night-2026-12-24/fetch_in/ibm_fez/dev`; the 34
circuits' sha256 in `prereg/drafts-2026-12-24/detect_night2_expected.json`; a night on a newer record draws again,
and `tools/compare_detect_plan.py` writes any difference beside, no word):
- coupler edges: 33-39, 51-52, 57-67, 62-63, 64-65, 83-84, 88-89, 91-98, 93-94, 102-103, 113-119, 126-127;
- rx(0.4): 7, 16, 56, 66, 85, 96, 107, 146; rx(0.8): 46, 52, 55, 62, 71, 120, 128, 139; rx(1.2): 37, 58, 64, 108,
  110, 111, 136, 141;
- 5 000 dt: 1, 6, 38, 100, 114, 115, 133, 138; 10 000 dt: 22, 24, 29, 63, 75, 86, 122, 144; 20 000 dt: 0, 3, 30, 59,
  88, 125, 129, 137.
- readout0 carries the same delays as readout1 (decided 2026-12-25, as on the first night); the sites did not change,
  the two readout0 circuits' sha256 did (remade 2026-12-25b).

Shots 4 000. **Seconds (the try-build on the 2026-12-24 record, 2026-12-25b, delays in both readout circuits):**
formula 2.6 + 2.69e-4 x 34 x 4 000 = 39.2 s; with the delays' term 40.6 s (1.4 s); 42.6 s with fez's 2 s margin;
psf-os model 42.4 s. With the readout job (4.8 s + 2 s), about 49.4 s for the night. Below the tools' 120 s limit per job and inside the open plan's allowance. (Before the try-build this
paragraph guessed the delays' term at about 1.6 s and the night at about 49.6 s.)

## 4. Reading (written before any data)

**Couplers.** Each arm's scan is scored by `gpu/edge_scan.py` (k = 0 against k = 16, both ends averaged), unrounded
(`score_raw.json`). Per edge, z = (d_P - d_C) / sqrt(SE_P^2 + SE_C^2). **FLAGGED** when z > 4. Every edge is
eligible: detection rate = planted edges flagged / 12; false-alarm rate = unplanted edges flagged / unplanted edges;
location-hit rate = flagged planted edges / all flagged edges.
- **The line 4:** the rule of the pre-check (`notes/drafts_2026-12-24b/README.md`, B2, fixed before it ran): the
  smallest of 2, 3, 4 SE whose made-up false-alarm rate stays at or below 1 % with a drift between the arms up to
  +0.01 in d. 3 SE gave 1.5 % at +0.005 and 3.7 % at +0.01; 4 SE gave 0.2 % and 0.6 %. The cost, on made-up effects:
  an effect of 0.04 in d was found at 1.00 by 3 SE and 0.78 by 4 SE. The line is 4 (decided 2026-12-24, 1: the line
  the rule chose); the couplers read at 3 SE are set beside, no word.

**Readout kinds.** As the first night: each arm's readout scored by `gpu/readout_pre.py` at 0.90; only new flags (in
P, not in C) are read; eligible sites are those not flagged in C. Rates per kind and, for detection, per strength.

SE over sites: p = (x + 0.5) / (n + 1), SE = sqrt(p (1 - p) / n), as the first night.

Words, 2 SE:
- DN-1, per kind (couplers; rotation and delay pooled over strengths): FLAGS PLANTED SITES when detection rate -
  false-alarm rate > 2 SE (the two SEs in quadrature); otherwise NOT SHOWN.
- DN-1s, per readout kind and strength: FLAGS AT THIS STRENGTH when that strength's detection rate - the kind's
  false-alarm rate > 2 SE; otherwise NOT SHOWN AT THIS STRENGTH.
- DN-2, per kind: FALSE ALARMS SEEN when the false-alarm rate > 2 SE; otherwise NO FALSE ALARM SEEN.
- DN-3, per kind: LANDS ON PLANTED SITES when location-hit rate - 2 SE > 0.5; otherwise LOCATION NOT SHOWN; NO NEW FLAG
  when there is no new flag.

Beside, no word: each rate's x of n; the couplers read by the first night's rule (reasons a or b), for comparison;
z for every planted edge, and for 39-53 if it is drawn again (on the first night it went the other way, -4.1 SE); the
couplers at 3 SE (the same counts and SEs, no word); the readout kinds read by the arms' difference over its SE
(> 3), the VS's proposal; the readout shares of the planted sites from the small readout job.

**Why the readout words stay on the 0.90 rule (decided 2026-12-24, 5):** the night is to show the strength of the rule
in use now (rule e, a share below 0.90, as `gpu/readout_pre.py` and the avoid lists apply it; psf-verify 0.1.1 itself
holds no readout-share rule). On the pre-check's made-up numbers (never a result), the 0.90 rule found 0 of 24 rx(0.4) sites
and the arms' difference over its SE (> 3) found 24 of 24, with no false alarm on 321 unplanted eligible qubits; that
reading is therefore set beside, every count written, and gives no word.

## 5. Predictions (decided 2026-12-24, 4: as drafted; each 推測（測っていない）, a guess, not measured)

- Rotation: NOT SHOWN AT THIS STRENGTH at rx(0.4) (its share would stay above 0.90 on most qubits); FLAGS AT THIS
  STRENGTH at rx(0.8) and rx(1.2). 推測（測っていない）.
- Delay: FLAGS AT THIS STRENGTH at 10 000 and 20 000 dt; no prediction at 5 000 dt. 推測（測っていない）.
- Couplers: FLAGS PLANTED SITES; NO FALSE ALARM SEEN. 推測（測っていない）.

## 6. Pre-check (made-up numbers, never a result)

`notes/drafts_2026-12-24b/precheck_detect2.py`: a statistical model (every parameter in the file; no device number;
the record gives only which edges and qubits exist), three seeds. Conditions committed before it ran (B0 to B3).

| scenario | coupler false-flag rate, 2 / 3 / 4 SE |
|---|---|
| strength 0, no drift | 0.025 / 0.002 / 0.000 |
| drift +0.005 | 0.095 / 0.015 / 0.002 |
| drift +0.01 | 0.242 / 0.037 / 0.006 |
| drift +0.02 (beside) | 0.634 / 0.294 / 0.066 |
| slope 0 to +0.02 (beside) | 0.263 / 0.087 / 0.015 |

| made-up coupler effect in d | 0.01 | 0.02 | 0.04 | 0.08 |
|---|---|---|---|---|
| detection at 3 SE | 0.00 | 0.33 | 1.00 | 1.00 |
| detection at 4 SE | 0.00 | 0.06 | 0.78 | 1.00 |

| readout, 0.90 rule (beside: arms' difference > 3 SE) | strength 1 | strength 2 | strength 3 | false alarm |
|---|---|---|---|---|
| rotation rx(0.4), rx(0.8), rx(1.2) | 0 of 24 (24) | 24 of 24 (24) | 24 of 24 (24) | 0 of 321 (0) |
| delay 5 000, 10 000, 20 000 dt | 22 of 24 (24) | 24 of 24 (24) | 24 of 24 (24) | 0 of 321 (0) |

B1 PASS (strength 0: 0.2 % at 3 SE); B2: 4 SE; B3 PASS (detection rises with the effect for couplers and both readout
kinds). What it shows, inside the made-up model only: drift between the arms, not shot noise, sets the coupler line;
the model's drift is in units of d, and what matters is its size against the SE of z, which this model may place
smaller than the device does.

## Device procedure (form B, as the first night; to be run through rule 6 when the tool exists)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/readout_pre.py build OUT/fetch_in/$DEV/dev OUT/pre
python gpu/readout_pre.py check OUT/pre OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/pre/job ; python -m psf_os collect --job OUT/pre/job --wait-min 20
python gpu/readout_pre.py score OUT/pre
python gpu/daily_fetch.py OUT/fetch_in_main
python gpu/ohm_ruler_dd.py queue OUT/fetch_in_main/queue.json $DEV --max-pending 3
python gpu/detect_night2.py build OUT/fetch_in/$DEV/dev OUT/detect
python gpu/detect_night2.py check OUT/detect OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/detect/job ; python -m psf_os collect --job OUT/detect/job --wait-min 20
python gpu/detect_night2.py score OUT/detect
```

The run script would be the first night's (`notes/drafts_2026-12-22/run_detect.sh`) with the tool's name changed, the
plan comparison against this draft's lists, `PSFVERIFY` given and the 041 environment (the first night's lessons).

## 7. Limits

One device, one night, one set of sites. The rates are of these rules on these plants at these strengths. The faults
are planted: finding them does not show that the rules find the faults that arise on the device by themselves. The
rules do not abstain, so the abstention rate is 0 by construction. The coupler line was set on made-up drift, not on
the device's; a drift larger than the pre-check's would raise the false alarms, which DN-2 then reads.
**The 4 SE line misses weak plants more often than 3 SE would:** on the pre-check's made-up effects, an effect of 0.04
in d was found at 1.00 by 3 SE and 0.78 by 4 SE, and an effect of 0.02 at 0.33 and 0.06 (inside the made-up model
only; the device's effect of a tripled CZ is not known before the night). The 0.90 readout rule did not find rx(0.4)
on the made-up numbers; a NOT SHOWN AT THIS STRENGTH there is a statement about that rule, not about the plant.
