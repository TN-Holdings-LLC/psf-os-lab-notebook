# Prototype: R5's noiseless branching simulation on matrix product states (no device)

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d, item 8. **Prototype, not
adopted.** psf-os is not changed. R5 (waiting in |0>, "park") decides with `psf_os.footprint._simulate`, a branching
state-vector simulation bounded at 14 active qubits and 2^20 branch-amplitudes. A chain with short-range gates holds
little entanglement, so a matrix product state (Vidal 2003) carries it at a cost that grows with the chain's length
and not as 2^n.

`mps_sim.py`: `simulate(qc, stops)` with the same inputs and outputs as `footprint._simulate` (branches of
(probability, state, classical bits), and the branch lists at the given instruction indices), the state being an MPS
(exact: singular values are dropped only below 1e-14 of the largest); `reduced(state, k)` the one-qubit reduced
density matrix; `dense(state)` for comparison. Gates on more than two qubits are refused.

## Pass conditions (fixed before the comparison)

- **M1 (all of psf-os's R5 tests)**: with `footprint._simulate` wrapped so that every call also runs `mps_sim.simulate`
  and compares, psf-os's `tests/test_footprint.py`, `tests/test_park_default.py` and `tests/test_park_likely.py` pass
  as before, and in every call: the same number of branches, in the same order, with the same classical bits; every
  branch probability within 1e-9; every state the same up to a phase (overlap within 1e-9 of 1); the same at every stop.
- **M2 (the spec's R5 vectors)**: `notes/spec_draft_2026-12-14/vectors.py`'s three R5 cases give the same decisions
  with the MPS simulation in place of `_simulate`.
- **M3 (made-up circuits)**: 200 seeded random circuits (seed 1217) on chains of 2 to 14 qubits, with one-qubit gates,
  nearest-neighbour CZ, mid-circuit measurements, resets and if_else blocks: as M1 for every circuit, and the
  `_decide_always` and `_decide_likely` plans equal (P(|1>) within 1e-9).
- **M4 (beyond 14)**: chains of 20, 24 and 30 qubits (two symmetric Trotter steps of the transverse-field Ising chain,
  a mid-circuit measurement of the middle qubit, an if_else x on its neighbour, two more steps): the MPS simulation
  runs (largest bond and seconds printed) and its decisions are printed; there is no state vector to compare with,
  so the check is the noiseless distribution's total (1 within 1e-9) and, on 14 qubits, the same circuit against
  `_simulate` (as M1). Times for M1 to M4 are printed, no condition.
If M1, M2 or M3 fails, the item stops and that is reported.

## Result (run after the conditions above were committed; `compare_2026-12-16.txt`)

How the runs went, in order: the first full run did not finish in 10 minutes. The made-up circuits (M3) and the
chains (M4) ended by measuring every qubit, which branches up to 2^n ways in both simulations; they now end with one
measurement (the conditions did not say how they end). The second run reached M2 and failed it in the harness:
swapping `_simulate` alone leaves footprint's deciding functions reading `.data` of a state vector; M2 now swaps
footprint's deciding functions (`_decide_always`, `_decide_likely`, `exact_distribution`) for the MPS ones, which is
what "the MPS simulation in place" means. The conditions and the made-up circuits' seed were not changed. Last, the
one psf-os test that needs the notebook (`TOQB_DIR`) was given it, so all 27 run.

- **M1 PASS**: psf-os's R5 tests 27 passed; 189 calls of `_simulate`, 185 compared with no mismatch (branches, bits,
  probabilities, states and every stop); 4 calls are psf-os's own bound being tested (above 14 qubits), not compared.
  Time in the simulations: state vector 0.44 s, MPS 0.43 s.
- **M2 PASS**: the spec's 31 vectors agree, the three R5 cases among them.
- **M3 PASS**: 200 made-up circuits on 2 to 14 qubits (42 of 12 or more), all within psf-os's bounds, no difference
  in branches, states or either rule's plan.
- **M4 PASS**: chains of 14, 20, 24 and 30 qubits run in 0.05 to 0.11 s with the largest bond 16; total probability 1;
  on 14 the same as `_simulate`. psf-os's `_simulate` refuses the chain of 20 ("20 active qubits: above 14").
- Beside: the bound that matters on long chains becomes the number of branches (each mid-circuit measurement can
  double it), not the number of qubits.

Decision for the owner: whether a later psf-os uses the MPS simulation for R5 above 14 qubits (or for all), and which
bound replaces "14 active qubits" (a bond size, a branch count, or both).
