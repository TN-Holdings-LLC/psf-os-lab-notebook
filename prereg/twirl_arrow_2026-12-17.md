# Question 3's mirrors with and without twirling, alternating in one job, on ibm_fez

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d, item 4-2; completed 2026-12-17
by home's instruction of 2026-12-16e, item 2, after the owner's decision 4 (2026-12-16 03:27 CET: run it after the wall
night and before the echo night, at the arrow night's places A and B, s = 2, K = 8 as drafted); put in form B on
2026-12-17 by home's instruction of 2026-12-17, item 2, after the owner's decision 2 (2026-12-16 04:19 CET: a small
readout job first, as form B; beside only); K = 16 at 500 shots and the exact band on 2026-12-17 by home's instruction
of 2026-12-17d, after the owner's decision 1 (2026-12-16 07:08 CET; the second hand's proposal, the same total shots).
Declared by home on 2026-12-17 from `prereg/drafts-2026-12-17/twirl_arrow.md` (kept); run the same day (the owner,
2026-12-17: "today is fine"). Tool: `gpu/twirl_arrow.py` (new) with
`gpu/arrow_night.pair` (unchanged), `gpu/hyp_common.py` and `gpu/newq_common.py`. psf-os 0.4.1, psf-verify 0.1.0,
qiskit 2.6.x (plan F). The record is physics only: "with these circuits, these numbers".

Declared on 2026-12-17 in the notebook commit that adds this file. One change from the draft, a slip of the K = 8
form: "the 8 block values" below reads "the 16 block values" (the tool lists all K). Nothing else is changed.

## Why

Question 3 (the arrow night of 2026-12-09) read BACKWARD FIRST RETURNS MORE at all six places and depths (D -0.030 to
-0.199). Two explanations stand side by side and neither is chosen: the step-wise model (a relaxation and a one-way
phase are both needed) and a coherent Z turn on every CZ. The second was reproduced in the notebook
(`notes/coherent_cz_2026-12-17/`): a fixed turn eps on both qubits of every CZ, no relaxation, gives D < 0, largest at
s = 2, of either sign of eps; twirling (a random Pauli pair before every CZ and its image after) takes most of it away.
This night puts the plain and the twirled circuits in one job, alternating, so that the same device and hour see both.

## Circuits

- The arrow night's mirrors, F = U then U-dagger and B = U-dagger then U, U = s symmetric Trotter steps of the
  transverse-field Ising chain (J = h = 0.25), 12 qubits, compiled by `hyp_common.to_device` (88 CZ at s = 2).
- The twirled copy: a random Pauli pair before every CZ and its image after (X on one qubit becomes X on it and Z on
  the other), the same pairs by CZ index in F and B, then one-qubit gates merged to rz, sx and x. Noise free it is the
  same operation as the plain circuit (check, below).
- s = 2 only (the largest D in the computation and at both places of question 3); **K = 16 twirls; 500 shots per
  circuit**; seed 20261217 (the twirls are fixed by the seed and written in each record). (The owner, 2026-12-16;
  K and shots 2026-12-16 07:08 CET.)
- Per place and per k = 1..16, four circuits in this order: F plain, B plain, F twirled k, B twirled k. The plain
  circuits repeat 16 times, so plain and twirled alternate through the job.
- **Places A and B are the arrow night's chains, as recorded** (`--chains-from
  results/arrow-night-2026-12-09/arrow/job/manifest.json`; the owner, 2026-12-16): A = 50-51-52-53-54-55-59-75-74-73-
  79-93, B = 155-139-135-134-133-119-113-114-115-99-95-94. They are not chosen again. The build stops if a qubit of
  either chain is marked failed, or a bond is not a working coupler, in the night's device record.
- Beside, the place not changed: which bonds and qubits of the chains today's lists name (`--beside-list`). On the
  2026-12-14 record: the 2026-12-12 list (51 edges) names none on A or B; the 2026-12-14 list names, on B, bonds
  113-114 and 113-119 by reason (e) alone, through qubit 113 (readout below 0.90 that night); nothing on A.
- **The small readout job first (form B; beside only).** `gpu/readout_pre.py` (2 circuits on every working qubit)
  runs before the main job; its shares are printed beside each place's qubits by `score --readout` and are used for
  no word, no place and no circuit. No main job when the readout job did not run or was not collected; a second fetch
  reads the queue again before the main job, which is built on the first fetch's record.
- Seconds: the readout job 2 circuits x 4 000 shots, 2.6 + 0.000269 x 2 x 4 000 = 4.8 s (psf-os model 5.2 s); the main
  job 128 circuits x 500 shots, 2.6 + 0.000269 x 128 x 500 = 19.8 s (psf-os model 3 + 0.036 x 128 + 0.00027 x 128 x 500
  = 24.9 s); together 24.6 s. With ibm_fez's margin of 2 s (the owner's decision 1 of 2026-12-16 04:19 CET;
  `proto/delays-time/margins.json`): 6.8 s and 21.8 s.

## Check

The gate set, 88 CZ per circuit, only the chain's qubits and working couplers, no CZ on an avoided edge, the time grid,
the ideal return P(all 0) = 1 for every circuit, the plain pair's gates and length equal (the arrow night's checks), and
each twirled circuit acting as its plain circuit (the same state up to a phase from |0...0> and from three random
product states). Beside: the twirled circuits are 72 dt shorter than the plain ones on the 2026-12-14 record (one-qubit
gates merged); the CZ are the same.

## What the computation says, as numbers (written before the data)

Exact values, no relaxation, s = 2, question 3's own compiled circuits (12 qubits). Plain: a state vector with
rz(eps) on both qubits right after every CZ (`notes/coherent_cz_2026-12-17/out_2026-12-16.json`). Twirled: the mean
over every Pauli pair around every CZ, which is the channel rho -> c^4 rho + c^2 s^2 (Z_a rho Z_a + Z_b rho Z_b) +
s^4 Z_a Z_b rho Z_a Z_b after every CZ (c = cos(eps / 2), s = sin(eps / 2)), run as a density matrix
(`notes/coherent_cz_2026-12-17/exact_twirl.py`, `exact_twirl_2026-12-17.txt`; the second hand gives the same,
`notes/workplace_vs_2026-12-17c/`):

| Z turn on both qubits of every CZ | D plain | D twirled (exact mean over the twirls) |
|---|---|---|
| 0.05 | -0.0775 (-0.077465) | -0.0029 (-0.002883) |
| 0.1 | -0.1128 (-0.112768) | -0.0093 (-0.009349) |

The device's own plain D at s = 2 on 2026-12-09: -0.099 (A), -0.199 (B).

- **Coherent Z turn on every CZ.** Plain D below 0 at both places; twirled D near 0: twirling takes away most of the
  plain D (about 0.96 of it at 0.05 and 0.92 at 0.1 in the computation; the exact twirled D is small but not 0).
- **Step-wise model (relaxation and a one-way phase).** A twirl around the CZ does not touch a phase that sits in the
  steps' one-qubit part or in the waiting, so the twirled D stays near the plain D (guess, not measured: this model
  was not run with twirls).
- The expected spread with K = 16 blocks of 500 shots (guess, not measured): shot noise alone about
  sqrt(2 x 0.25 / 500) / sqrt(16) = 0.008 for each D; the twirls' own spread adds, under the CZ-wise model, one twirl's
  D spread / sqrt(16): 0.0206 / 4 = 0.005 at 0.05 and 0.0677 / 4 = 0.017 at 0.1 (one twirl's spread from the second
  hand, `notes/workplace_vs_2026-12-17c/out_twirl.txt`). With K = 8 that part was 0.007 and 0.024, and |D_twirled|
  passed its own 2 SE in about 11 % of sets even when the model held (the second hand); K = 16 halves the variance.

## The reading (fixed before the data)

Per place: D_plain and D_twirled = P_F(all 0) - P_B(all 0), each the mean over the 16 blocks, SE = the spread of the 16
block values / sqrt(16); SE of the difference = the two SEs added in quadrature.

- **TW-1**: **PLAIN D NEGATIVE** when D_plain < -2 SE; **PLAIN D NOT NEGATIVE** otherwise.
- **TW-2** (read only when TW-1 says PLAIN D NEGATIVE): **TWIRL SHRINKS D TO NEAR 0** when D_twirled - D_plain > 2 SE
  of the difference and |D_twirled| <= 2 SE; **TWIRL SHRINKS D, NOT TO 0** when the difference is over 2 SE and
  |D_twirled| > 2 SE; **TWIRL DOES NOT SHRINK D** otherwise. When TW-1 says PLAIN D NOT NEGATIVE, TW-2 is NOT READ.
- Beside, no word: P_F and P_B of each arm; the 16 block values; whether the words agree at A and B.
- Made-up counts (never a result) reach every word: `notes/drafts_2026-12-17/fake_scores.txt`.

## Device procedure

The lines up to the small readout job's score are part 1; the second fetch reads the queue again before the main job
(part 2). The main job is built on the first fetch's device record, the one the readout job ran on.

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
python gpu/twirl_arrow.py build OUT/fetch_in/$DEV/dev OUT/twirl --chains-from results/arrow-night-2026-12-09/arrow/job/manifest.json --beside-list results/edge-repeat-F-2026-12-12/edges/avoid_edges.json --beside-list results/avoid-pays-2026-12-14/avoid_edges_e.json --steps 2 --k 16 --shots 500 --seed 20261217
python gpu/twirl_arrow.py check OUT/twirl OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/twirl/job ; python -m psf_os collect --job OUT/twirl/job --wait-min 20
python gpu/twirl_arrow.py score OUT/twirl --readout OUT/pre/readout.json
```

No run of either job when ibm_fez shows 4 or more pending jobs at its fetch (at most 3: run). No main job when the small
readout job did not run or was not collected. Run script draft: `notes/drafts_2026-12-17/run_twirl_arrow.sh` (form B).
Rule 6: `notes/drafts_2026-12-17/procedure_dry_twirl.txt`. Score also writes `score_exact.json` beside `score.json`
(the owner's decision 3; the same numbers unrounded, with the word rule).

## Limits

- One evolution, one depth, one device, one night. A word on the twirl says how D moved with twirling on these
  circuits; it does not name the device's error.
- The twirled circuits are shorter (72 dt on the 2026-12-14 record); a D that follows the length would also move
  (guess, not measured).
- Twirling also turns other coherent errors around the CZ into random ones; TW-2 cannot say which coherent error it
  removed.
