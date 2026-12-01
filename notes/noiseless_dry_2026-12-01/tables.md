# Noiseless dry runs of the seventh night's sent circuits: 20 runs (shot seeds only differ)

Aer matrix-product state, no noise, the circuits as sent on 2026-11-30 (or7, 175); the ring sentinel (40
qubits) given all-zero counts as in every dry run; scored by score5 with the night's answers, tau 0.3.

## 1. DIFFERS share per ruler and t (runs x cells; t quantile / 2 SE)

| ruler | t | cells | DIFFERS (t) | DIFFERS (2 SE) | counted |
|---|---|---|---|---|---|
| a | 3 | 60 | 3 (5%) | 4 (7%) | yes |
| a | 4 | 60 | 3 (5%) | 5 (8%) | yes |
| a_prime | 3 | 60 | 3 (5%) | 4 (7%) | yes |
| a_prime | 4 | 60 | 3 (5%) | 5 (8%) | yes |
| b | 1 | 60 | 6 (10%) | 11 (18%) | yes |
| b | 3 | 60 | 3 (5%) | 4 (7%) | yes |
| b | 4 | 60 | 3 (5%) | 5 (8%) | yes |
| b_out | 1 | 60 | 6 (10%) | 11 (18%) |  |
| b_out | 3 | 60 | 3 (5%) | 4 (7%) |  |
| b_out | 4 | 60 | 3 (5%) | 5 (8%) |  |
| b_tau | 1 | 60 | 6 (10%) | 11 (18%) |  |
| b_tau | 3 | 60 | 3 (5%) | 4 (7%) |  |
| b_tau | 4 | 60 | 3 (5%) | 5 (8%) |  |
| c | 1 | 60 | 6 (10%) | 11 (18%) | yes |
| c | 3 | 60 | 3 (5%) | 4 (7%) | yes |
| c | 4 | 60 | 3 (5%) | 5 (8%) | yes |
| c_tau | 1 | 60 | 6 (10%) | 11 (18%) |  |
| c_tau | 3 | 60 | 3 (5%) | 4 (7%) |  |
| c_tau | 4 | 60 | 3 (5%) | 5 (8%) |  |
| d | 1 | 60 | 6 (10%) | 11 (18%) | yes |
| d | 3 | 60 | 3 (5%) | 4 (7%) | yes |
| d | 4 | 60 | 3 (5%) | 5 (8%) | yes |
| d1 | 1 | 60 | 6 (10%) | 11 (18%) | yes |
| d1 | 3 | 60 | 3 (5%) | 4 (7%) | yes |
| d1 | 4 | 60 | 3 (5%) | 5 (8%) | yes |
| d1_tau | 1 | 60 | 6 (10%) | 11 (18%) |  |
| d1_tau | 3 | 60 | 3 (5%) | 4 (7%) |  |
| d1_tau | 4 | 60 | 3 (5%) | 5 (8%) |  |
| d_tau | 1 | 60 | 6 (10%) | 11 (18%) |  |
| d_tau | 3 | 60 | 3 (5%) | 4 (7%) |  |
| d_tau | 4 | 60 | 3 (5%) | 5 (8%) |  |
| de | 1 | 60 | 6 (10%) | 11 (18%) | yes |
| de | 3 | 60 | 3 (5%) | 4 (7%) | yes |
| de | 4 | 60 | 3 (5%) | 5 (8%) | yes |
| e | 1 | 60 | 6 (10%) | 11 (18%) | yes |
| e | 3 | 60 | 3 (5%) | 4 (7%) | yes |
| e | 4 | 60 | 3 (5%) | 5 (8%) | yes |

Counted rulers together:

- t = 1: 36 of 360 DIFFERS by the t quantile (10.0%), 66 by 2 SE (18.3%)
- t = 3: 24 of 480 DIFFERS by the t quantile (5.0%), 32 by 2 SE (6.7%)
- t = 4: 24 of 480 DIFFERS by the t quantile (5.0%), 40 by 2 SE (8.3%)

## 2. Two runs at a time (analysis D's counting over the counted rulers)

| pair | (cell, ruler) | p < 0.05 | median difference / shot error |
|---|---|---|---|
| runs 1-2 | 66 | 8 | 0.63 |
| runs 3-4 | 66 | 12 | 1.13 |
| runs 5-6 | 66 | 0 | 1.13 |
| runs 7-8 | 66 | 12 | 0.47 |
| runs 9-10 | 66 | 0 | 0.91 |
| runs 11-12 | 66 | 6 | 0.19 |
| runs 13-14 | 66 | 6 | 0.82 |
| runs 15-16 | 66 | 20 | 1.00 |
| runs 17-18 | 66 | 0 | 0.65 |
| runs 19-20 | 66 | 8 | 0.52 |

Over every pair: 72 of 660 (10.9%) with p < 0.05; median 0.73 (with only shot noise, about 5% and 0.67 are expected for a correct SE).

## 3. The night itself (2026-11-30, kingston), counted rulers

- t = 1: 8 of 18 DIFFERS by the t quantile
- t = 3: 20 of 24 DIFFERS by the t quantile
- t = 4: 8 of 24 DIFFERS by the t quantile

## 4. Per cell, ruler (d): the spread of d over the runs against its SE

| cell | mean d | SD of d over runs | mean SE | SD / SE |
|---|---|---|---|---|
| A0_t1_L | -0.001 | 0.003 | 0.004 | 0.77 |
| A1_t1_L | -0.001 | 0.005 | 0.003 | 1.50 |
| A2_t1_L | +0.001 | 0.005 | 0.003 | 1.34 |
| A0_t3_L | +0.002 | 0.007 | 0.005 | 1.25 |
| A1_t3_L | +0.001 | 0.004 | 0.005 | 0.83 |
| A2_t3_L | -0.002 | 0.005 | 0.005 | 1.11 |
| A0_t4_L | +0.000 | 0.006 | 0.006 | 1.03 |
| A1_t4_L | +0.000 | 0.006 | 0.005 | 1.05 |
| A2_t4_L | +0.000 | 0.004 | 0.005 | 0.75 |
