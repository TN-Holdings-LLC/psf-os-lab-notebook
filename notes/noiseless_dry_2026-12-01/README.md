# Noiseless dry runs of the seventh night's circuits (2026-12-01, workplace VS; beside record)

Home's item A of 2026-12-01: how often the rulers say DIFFERS when there is no noise at all, so that the t = 1
DIFFERS of 2026-11-30 (A1, A2: (c), (d), (e) about +0.01) and two nights' differences can be read against what shot
noise alone gives. Beside only: no verdict, no change to any declaration, tool or record. For paper 12's limits and
the sixth night's beside note.

## What was run

- The circuits as sent on 2026-11-30 (`results/ohm-ruler7-night-2026-11-30/or7/job/circuits.qpy`, 175, design
  build5, ibm_kingston), sampled with no noise on Aer's matrix-product state, 1000 shots, 20 runs that differ only in
  the shot seed (20262201 + 1000 k, k = 1..20). The ring sentinel (40 qubits) is given all-zero counts, as in every
  dry run. Scored by `gpu/ohm_ruler_night5.py score5` with the night's answers, tau 0.3.
- On a CPU pod (16 vCPU, one thread a run, 20 runs together): qiskit 2.5.2, qiskit-aer 0.18.0, numpy 2.4.6,
  psf-os 0.3.3. A run took about 1310 s there (35 s on the desk PC, where Aer used every core; the desk is no longer
  used for such runs). The heaviest circuit was timed first (1.50 s, matrix-product state).
- Files: `runA.sh` (the pod script), `vs_dry5_twirl.py` (the sampler, `nf`: no noise), `noiseless_tables.py`
  (the tables), `tables.md`. The scores and raw counts of the 20 runs are in the hand-off ZIP
  (`noiseless_runs_2026-12-01.tgz`), not here: their many decimals trip the leak check.

## What it shows (tables.md)

- **t = 3 and t = 4: as shot noise gives.** DIFFERS by the t quantile in 5.0% of the cells (24 of 480 at each t,
  counted rulers); the spread of d over the runs is 0.75 to 1.25 times its mean SE.
- **t = 1: more than shot noise gives.** DIFFERS by the t quantile in 10.0% (36 of 360), by 2 SE in 18.3%. In A1
  and A2 the spread of d over the runs is 1.50 and 1.34 times the mean SE (A0: 0.77): there the SE is smaller than
  the spread. With 20 runs the ratio itself is uncertain by about 16%.
- The mean d is within 0.002 of zero in every cell: no bias, only a too small SE at t = 1 in A1 and A2.
- Without noise every mirror reads 1 (rho = 1), so every ruler of a cell reads the same d and the same word; the
  DIFFERS come in whole cells. The reference's shot noise is not the cause: the mirrors carry none here, and it is in
  the SE already (m_se for (c), (d); extra_var for (e), (de)).
- **Two runs at a time** (analysis D's counting over the counted rulers (a), (b), (c), (d), (d1), (e), (de), (a')):
  72 of 660 (10.9%) with p < 0.05, the median difference over its shot error 0.73. Per pair the count is 0 to 20 of
  66, because a cell's rulers move together. This is the noise-only yardstick for two nights' tables.
- The night itself (2026-11-30): t = 1, 8 of 18 counted rulers DIFFER; t = 3, 20 of 24; t = 4, 8 of 24.

## A guess, not measured

- Where the t = 1 SE may come short: the window's pair values are taken from the same circuit's shots and are
  correlated, while the SE treats them as independent; at t = 1 the window barely shrinks and the correlation weighs
  more. This has not been measured; a check would compare, on these runs, the SE with the spread of the pair values'
  sum over runs.
