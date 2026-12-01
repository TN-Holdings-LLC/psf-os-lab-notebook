# The seventh night's job without noise, 20 shot seeds (workplace Claude, 2026-12-01; a beside record)

Home's instruction A of 2026-12-01: run the seventh night's design without noise, changing only the shot seed, to see
how often each ruler's word is DIFFERS from shot noise alone, and how many (cell, ruler) two such runs set beyond the
shot error when read as two nights (the "guide for noise alone" of the side-by-side counting). Nothing here changes a
design, a declaration or a tool; no verdict is made from it. It is read beside: in paper 12's limits and as a note
beside the sixth night's draft.

## What was run

- The job: `build5` on the 11-30 ibm_kingston record (`results/ohm-ruler7-night-2026-11-30/fetch_in/ibm_kingston/dev`)
  with the sealed 9-pair answers and `--pairs-t 1:7 3:7 4:9`: 175 circuits, check5 ALL PASS, the answers by label
  sha256 aeeef7ef... (the night's own file). The 171 user and readout circuits equal the circuits sent on 11-30 gate by
  gate; the four sentinel pubs (2 to 5) differ and are not sampled (more than 28 qubits, as every dry run).
- The counts: `notes/ohm_ruler3_2026-11-25/dry3.py` (unchanged), Aer statevector, **no noise**, `--seed 1` to `20`
  (the simulator's seed per circuit is seed + 10007 x pub). Then `score5 --tau 0.3`.
- The heaviest circuit, timed first: pub 96, 22 qubits after compaction, 2,951 operations, **1.7 s** for 1000 shots on
  the workplace's cloud workspace (2 CPUs); the job holds 69 circuits of 22 qubits, 51 of 16 and 51 of 4. One run
  (sample and score) took 54 to 82 s; the 20 runs, about 20 minutes.
- `run20.sh` (the runs), `dry7_noise_free.py` (the counting, below), `dry7.json` (its output, to 3 decimals), `resample_t1.py` (section 4), `scores_dry7.tar.gz`
  (each run's scores3.json, scores5.json, qubits.csv and score.txt). The raw counts travel in the take-home ZIP.

## What noise-free means for the rulers

Without noise every mirror returns its start and every readout circuit its string, with no scatter: every ruler is
exactly 1, its own SE terms are 0 (the mirror term m_se of (c) and (d), the readout term extra_var of (e) and (de)),
and every ruler's d is the raw W's difference from the exact W, with the raw W's shot SE. **The eight basic rulers
therefore give the same d, SE and word in each cell** (and so do their tau versions). These runs test the raw W's shot
noise against the t quantile and the counting; they say nothing of the rulers' own noise.

## 1. DIFFERS from shot noise alone (3 arms x 20 seeds = 60 cells per t; the same for every ruler)

| t | DIFFERS, t quantile | DIFFERS, 2 SE | NOT READ |
|---|---|---|---|
| 1 | 3 of 60 (5 %) | 7 of 60 (12 %) | 0 |
| 3 | 3 of 60 (5 %) | 4 of 60 (7 %) | 0 |
| 4 | 4 of 60 (7 %) | 4 of 60 (7 %) | 0 |

- The t-quantile word is DIFFERS in 5 to 7 % of the cells, near the 5 % the rule is built for (with 60 cells, 3 is the
  expected count; 4 is within its scatter). The 2 SE word is DIFFERS more often at t = 1 (K = 7: 2 SE is narrower
  than the t width 2.447 SE), as the declarations say by keeping it beside.
- Per run: at t = 1, no run had more than one cell DIFFERS (17 runs none, 3 runs one); at t >= 3, 14 runs none, 5 one,
  1 two.
- The d at t = 1 over the 60 cells: mean near 0, SD about 0.004, the largest below +0.010.

## 2. Two runs read as two nights (tools/ruler_nights_side.py, side-summary-2026-12-01: analysis D's chi2, the eight basic rulers only, 66 rows)

| pairs | (cell, ruler) beyond the shot error, p < 0.05 (of 66) | cells with any (of 9) | median ratio |
|---|---|---|---|
| s1-s2, s3-s4, ..., s19-s20 (10 disjoint pairs) | 0, 14, 0, 0, 8, 0, 8, 0, 6, 0 | 0, 2, 0, 0, 1, 0, 1, 0, 1, 0 | 0.34 to 1.12 |
| all 190 pairs of the 20 runs (not independent) | mean 4.2; none in 102 of 190; at most 22 | mean 0.58; 0 in 102, 1 in 69, 2 in 16, 3 in 3 | median 0.69 |

- **The rows come in blocks**: in a cell all counted rulers share the raw W's shot noise, so when a cell is beyond, 6
  to 8 rows are beyond together. "66 rows x 5 % = about 3" is therefore a poor guide; the guide is per cell, about 0.6
  of the 9 cells per pair from shot noise alone, and no row at all in about half the pairs.
- On a device each ruler also carries its own mirror or readout noise, so the blocks may split into fewer rows each
  (guess, not measured).
- Beside: the two kingston nights (11-27 and 11-30) gave 0 of 66 (the side-by-side table of 2026-12-01), within this range.

## 3. Against the seventh night's t = 1 words

On 11-30, at t = 1, (c) and (d) differed in two cells (A1 and A2; d +0.009 to +0.011, widths 0.009 to 0.010), with the
raw W itself above the exact value beyond 2 SE there (+0.015, +0.016). In the 20 noise-free runs no run had two t = 1
cells DIFFER, and no t = 1 d reached +0.010 in 60 cells. The raw W's shot noise is already in every ruler's SE (and,
on a device, the mirrors' and the readout's shot noise in m_se and extra_var), so the 11-30 pattern is not what shot
noise alone readily gives; its cause is to be looked for elsewhere (guess, not measured: a device effect at t = 1 that
the rulers do not carry). Nothing here judges the 11-30 words.

## 4. t = 1 again, 500 shot seeds (added the same day)

The workplace VS ran the same check on its own (20 noise-free runs of the circuits as sent, Aer MPS, other seeds;
branch `noiseless-dry-2026-12-01`) and found at t = 1 the SD of d over the runs larger than the SE in A1 and A2 (1.50
and 1.34; here 0.88 and 1.08), with DIFFERS in 10 % of the t = 1 cells. With 20 runs that ratio is known to about
+-0.16, so the two sets disagree by about their scatter. To settle it, `resample_t1.py` sampled only the t = 1 pubs
(51 of them; ruler (d), no noise) again for 500 seeds, the other pubs keeping one run's counts:

| cell | SD of d over 500 runs / mean SE | DIFFERS, t quantile |
|---|---|---|
| A0 t = 1 | 1.05 (+-0.03) | 17 of 500 (3.4 %) |
| A1 t = 1 | 1.06 (+-0.03) | 20 of 500 (4.0 %) |
| A2 t = 1 | 1.05 (+-0.03) | 25 of 500 (5.0 %) |

- 62 of 1500 t = 1 cells DIFFER (4.1 %). The SD of d / se over the 1500 cells is 1.17, close to the 1.22 of a t
  distribution with 6 degrees of freedom (K = 7 pairs), as it should be when se is estimated from 7 pairs.
- So the t = 1 SE is not short from shot noise alone, to a few per cent; the VS's 1.50 and 1.34 lie within what 20 runs
  give. The pooled 40 runs (the VS's and the workplace's) give 1.20 and 1.21 in A1 and A2. The 11-30 t = 1 pattern
  (section 3) stays unexplained by shot noise.

## Limits

- No noise of any kind: the rulers' own scatter, which on a device widens their SE, is absent; the per-cell blocks are
  the noise-free extreme.
- One device's placement (kingston, copy drow 0) and one design; 20 seeds (60 cells per t), so a share of 5 % is
  known to about +-3 %.
- The 190 pairs share runs and are not independent; the 10 disjoint pairs are.
