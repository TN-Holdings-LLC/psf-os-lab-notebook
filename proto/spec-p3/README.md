# Priority 3: the rules made explicit, with the spec draft (no device)

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d, items 9 to 14. **Prototypes and
draft text, not adopted.** psf-os, records, declarations and declared tools are not changed. The spec draft
(`notes/spec_draft_2026-12-14/spec.md`, a draft note) gets the owner's decisions of 2026-12-14 written in where they
belong and the proposals marked as proposals; new test vectors go in `vectors_p3.py` here (the 31 vectors of
`vectors.py` are left as they are).

| # | what | done here |
|---|---|---|
| 9 | (b) rounds half to even (decision 4, as now) | spec text; a vector: share 0.25 of 174 edges gives round(43.5) = 44 |
| 10 | count keys with two or more classical registers | a proposed rule in the spec (marked: the owner chooses); vectors showing both readings |
| 11 | R5: over the bound and refused, told apart by the exception's type | `r5_errors.py` (a wrapper) and tests |
| 12 | `psf-os cost --avoid` without reasons | `cost_avoid.py`: each circuit checked against its own record's listed edges; the 2026-12-14 W arm |
| 13 | R2 counts the CZ as written | spec text; `min_cz.py` gives the least CZ of a two-qubit block by KAK (Qiskit's Weyl decomposition), beside |
| 14 | tools writing paths | `paths.py` (`where`: notebook-relative, else OUT/name) and tests; the readout prototype already uses the same rule |

## Pass conditions (fixed before the comparison)

- **P9** the new vector: `tools/avoid_edges.py`'s (b) count on 174 scored edges at share 0.25 is 44, and on 170 is 42.
- **P10** with two registers (a: 2 bits, b: 2 bits), a known circuit's counts read by the proposed rule give each
  clbit its own value (checked on Aer's `join_data().get_counts()`); the other reading is shown as it reads.
- **P11** `r5_errors.simulate` raises `BoundExceeded` (a ValueError) for psf-os's two bounds (active qubits, branch
  work) and `Unsupported` (a ValueError) for a measurement inside a conditional block; every other result is
  psf-os's own.
- **P12** on the avoid-pays job of 2026-12-14, `psf-os cost --avoid avoid_edges_e.json` (one list for the job) is
  reported as it is; `cost_avoid.py` (each circuit against its own record's `listed`) gives no FAIL on any circuit;
  a G circuit with a CZ moved onto a listed edge (planted) fails.
- **P13** `min_cz` gives 0 for a block of two CZ in a row, 1 for one CZ, 2 for an rzz written with 2 CZ at an angle of
  pi/2 ... (whatever KAK says; printed beside), and 3 for a random two-qubit unitary.
- **P14** `where` never returns an absolute path (tests).
If a condition fails, that item stops and is reported; the others go on.
