# Why a circuit stops reading, from the nine batch nights (home, 2026-12-28)

**Beside, not declared, no word.** Written while the declared count stands at 15 of 30 on ibm_fez and 12 of 30 on
ibm_kingston; it changes nothing in that count. It reads only the committed `vt/verdict_scores.json` of the nine batch
nights (no raw count reopened, no calibration number). Table: `decay_fit_table.txt` (its header says how each column is made).

## What reads and what does not

- On every night, the user circuit's shrink A.r at 4, 8 and 12 steps lies close to **r = f x q^steps**, with f near 1
  (0.94 to 1.01) and **q, the shrink per step, 0.907 to 0.926 on ibm_fez and 0.958 to 0.968 on ibm_kingston.**
- A pure shrink reads while r >= 1 - 1/sqrt(2) = 0.293. So the steps where this circuit stops reading are
  s* = ln(0.293 / f) / ln q: **12 to 16 steps on ibm_fez, 28 to 36 on ibm_kingston.** ibm_fez's 12 steps sit at that
  edge, which is why A there went once to DOES NOT READ (2026-12-24, s* 12.2) and otherwise read with little room.
- What does not read, then, is a circuit deeper than its device's s* for that circuit's pattern; why it does not read
  is the per-step shrink compounding.

## The twin measures q

- The twin's q is the user circuit's within 0.008 on every night (ibm_fez 0.914 to 0.921, ibm_kingston 0.965 to 0.970).
- The twin's steps 4 and 8 alone, extrapolated to 12, land within -0.02 to +0.05 of A.r at 12 on ibm_fez and +0.01 to
  +0.04 on ibm_kingston. So the twin at two depths may say, before the user circuit's answer is known, how many steps
  of this pattern the device reads on that night. Not tested as a declared rule.

## Why the mirror reads low (a guess, not measured: 推測（測っていない）)

- The mirror's q is lower than the user circuit's on every night by 2.7 to 4.3 percent per step (mirror q / A q
  0.957 to 0.973), on both devices. Over 12 steps that is the factor 0.6 to 0.7 seen on 2026-12-27.
- A mechanism that would do this: the user circuit is read in Z at the end. An error during the circuit that, carried
  to the end, commutes with the final Z measurement (a phase error there, for instance) leaves the user circuit's <Z>
  as it was; the mirror runs U-dagger after U, which turns such errors into flips that its return to |0> does see. The
  mirror then counts errors the user circuit's reading never feels. The twin keeps the user circuit's schedule and is
  read in Z the same way, so it would feel the same share; that fits it tracking A.
- This is testable without a device: a noisy simulation of the same pattern with only errors the final Z cannot see,
  only errors it can, and both, comparing the per-step shrink of the user circuit, the twin and the mirror. Asked of
  the home VS on 2026-12-28 (exploratory, on the home PC; nothing sent to IBM).

## What this does not do

- No rule changes for the coming nights of the declarations in f5bd0062; the words come on 30 circuits per device.
- If the guess holds, a next declaration could (a) state a readable-depth prediction from the twin at two depths and
  count how often it is right, and (b) either correct the mirror for the errors the final Z cannot see or not use the
  mirror for circuits read in Z; each fixed before its own nights' data, these nine nights beside as retrospective only.

## The simulation (home VS, 2026-12-28 evening; exploratory; `sim_mirror/`)

The guess above was put to a noisy simulation of the same pattern (the XX chain of `gpu/ff_xx.py`, theta = pi/4,
N = 12 and 14, steps 4, 8, 12; floor by the records' `floor_of`; mirror U, barrier, U-dagger; twin by `psf_os.twin`;
errors after each CZ on both qubits: Z only, X/Y only, or two-qubit depolarizing, p = 0.005, 0.01, 0.02; no readout
error; 20 000 shots; N = 14 by density matrix). Its predictions were fixed in its instruction before running:

- P1, Z errors only make the mirror's q fall below the user circuit's (mirror q / A q < 0.98): **held 8 of 9** (the
  one miss, 0.985, is p = 0.02 by trajectories, where the 12-step mirror is near 0; by density matrix 0.951). With Z
  errors only the floor reads 1.000 everywhere: the mirror does pick up errors the user circuit's Z reading cannot see.
- P2, X/Y errors only keep the mirror's q with the user circuit's (>= 0.98): **held 0 of 9** (0.86 to 0.96).
- P3, the twin's q within 0.98 to 1.02 of the user circuit's under every noise: **held 8 of 9 at N = 12, 4 of 9 at
  N = 14** (largest 1.055).

So the guess explains part of the mirror's strictness but not all of it: under every kind of error tried the mirror's
q falls 2 to 14 percent per step below the user circuit's, as on the devices (2.7 to 4.3 percent). A guess, not
measured: the mirror, U then U-dagger, counts every error as a failure to return, a quantity close to a fidelity,
while the user circuit's <Z> pattern loses only part of what each error does; the twin, with the user circuit's
schedule and read the same way, follows the user circuit within a few percent. The devices' ratios lie inside the
simulated range at p = 0.005 to 0.01; that is set beside, not a reading of the devices' kind of error.

## First-order sensitivities (home VS, 2026-12-28 later; exploratory; `sensitivity/`)

Exact first-order sensitivity of A's r, the twin's r and the mirror's s to one Pauli error at each place (state vector,
no shots), same circuits; amplitude damping added by density matrix at N = 12. What it did differently from its
instruction is at the top of its report (the mirror's s is not linear in <Z>, so it used a linearised first order for
kappa and shows the instruction's definition beside). Predictions fixed before running:

- Q1, first-order kappa = S_A / S_mirror within 10 percent of the simulation's ln q_A / ln q_mirror: **2 of 6**.
- Q2, S_twin / S_A within 0.9 to 1.1: **0 of 6**.
- Q3, the mirror more sensitive than A for every kind of error (kappa < 1): **6 of 6**; 2 to 8 times.

What it shows: the twin's sensitivity is constant per step (about 7.4), and exponentiated it gives the simulation's
twin q within 0.005 for Z and X/Y. A's is not proportional to steps (at 12 steps the exact pattern is small and A's r
leans on its shape), and the simulated A does not shrink in proportion to p: A's shrink is not predicted at first
order. A guess, not measured: the twin follows A not because their first-order sensitivities agree, but because A's
higher-order loss and the twin's first-order loss come out alike for this pattern. Amplitude damping (N = 12): the floor
stays 1.000, the mirror falls behind A (0.975, 0.962 per step), the twin follows A (1.000, 1.003). The devices'
ln q_A / ln q_mirror (ibm_fez 0.65 to 0.78, ibm_kingston 0.45 to 0.53) cannot be read as a kind of error: in the model
the ratio moves more with N than with the kind of error.
