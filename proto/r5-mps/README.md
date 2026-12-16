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
