# The three question drafts of 2026-12-07 g (not declared)

Home's instruction g of 2026-12-07 (the owner's decision at 14:53): the workplace's three questions as drafts.

- `prereg/drafts-2026-12-07g/return_night.md`, `gpu/return_night.py`: does a chain return to its start more than the
  exact evolution says (starts with half the qubits in |1>, and a |00...0> copy)?
- `prereg/drafts-2026-12-07g/size_night.md`, `gpu/size_night.py`: does an interior qubit lose more in a larger
  register at the same depth (two arrangements, a blocks control, placement from the edge scan)?
- `prereg/drafts-2026-12-07g/arrow_night.md`, `gpu/arrow_night.py`: does "forward, then back" return as well as
  "back, then forward" (real Hamiltonian, the same middle populations, the same gates and length)?
- `gpu/newq_common.py`: the symmetric Trotter step, U-dagger written out, chains, lengths, the model numbers.
- `try_build.txt`: try-builds on the fez (2026-12-04) and kingston (2026-11-23) records, dry runs of score on
  made-up counts (never a result), the --edges input on a made-up edge scan, planted faults.
- `plant_faults.py`: the planted faults. `procedure_dry_workplace.txt`: rule 6 on the three device procedures.
