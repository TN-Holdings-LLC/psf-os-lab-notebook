# After the 2026-12-02 releases: the plan for psf-os 0.4.1 and psf-verify 0.2 (draft)

Workplace Claude, 2026-12-03 (home's instruction 2026-12-02i, "tomorrow", and 2026-12-03, item 2). Author The Architect.
A plan, not a declaration: nothing here changes a released computation. Every item is to be tried first on dry runs or
tests, and goes in only if they show it does what it says; the order is the order in which the items can be checked.
psf-verify 0.1.0 (471e79d, doi:10.5281/zenodo.24746207) and psf-os 0.4.0 (62c5678, doi:10.5281/zenodo.24746814) are
the starting points.

## 1. The twin's shape

- **Mark a twin that equals its start.** Beside `twin_flat` (the exact answer all +1), a manifest field `twin_initial`:
  the twin's exact answer equals the input state's pattern (for the Neel start, the alternating pattern). Such a twin
  measures how much of the starting state is kept, not how the signal travels (README, Limits). Check first: on the
  notebook's records, how many twins are flat or initial (the twin-2026-11-13 hub and xx jobs, the e2e example).
- **A twin that carries the dynamics' shape.** Mix in a random Clifford frame (a layer of random Paulis or
  single-qubit Cliffords before and after, compiled into the circuit's own gates) so that the rounded circuit does not
  collapse to the identity. Measure first, on dry runs over the notebook's compiled circuits: the share of twins that
  stay not flat and not initial with the frame, and the change in the twin's own error (the frame adds gates). The
  twin keeps the same schedule as the user circuit only if the frame is absorbed into existing one-qubit gates; that
  is the condition to test.

## 2. A versioned record schema

- One JSON schema, with a version, for a job's record: the cells (any JSON value per entry, as `cells` of build.checks),
  the strings, the readout layout (which clbit reads which physical qubit), `edges` as **physical CZ pairs** of the
  circuit as sent, the register names, the environment's versions.
- psf-verify reads only that schema; a new job is checked against it when written (the writer refuses an incomplete
  record). The independent checks (`tools/independent_recount.py`) read the same names.
- Old records keep their own meaning: the daily 11-05 record's edges are logical numbers and the 3D lattices' edges
  are the logical lattice's, not physical couplers (found on 2026-12-02). They are read through a schema version 0
  adapter, never rewritten.
- Check first: write the schema from what score3, score5 and card_of actually read, and run the release condition 2
  recount through it.

## 3. PyPI

- psf-verify first (psf-os 0.4 depends on it; "two clones" is the first wall a new user meets). The steps: a PyPI
  project under the owner's account, a trusted publisher or an API token kept by the owner, the wheel built with
  `SOURCE_DATE_EPOCH` as for the 0.1.0 release, `twine check`, and an upload done by the owner at home. The workplace
  never handles the account or the key.
- Then psf-os can depend on `psf-verify>=0.1,<0.2` from PyPI and its Quick start drops the clone.
- Check first: a TestPyPI upload by the owner, and an install from it in an empty environment.

## 4. What the card is asked to read

- A way for the user to pass the quantity they care about (a weight per qubit, a ZZ pair list, a staggered sign),
  computed raw from the counts beside the checks.
- The card's first lines: MSE, r and the kept share; M (the plain mean of <Z>) after them, with its caveat (it stays
  near 0 on alternating patterns whatever the shrink).
- From the POC (2026-12-03): `POC/run_poc.py` already writes a headline column beside an essential one; the card
  itself could carry the same pairing, so that every consumer (not only the POC report) shows it.
- Check first: the e2e example and the notebook's twin-2026-11-13 cards rewritten through the new card, every number
  the same.

## 5. Choosing the rulers from the user's circuit

- A function that makes a RulerSpec from a compiled circuit (which |0> mirrors, which string mirrors and readout
  circuits, on which qubits), shared with psf-os 0.4.1's entrance (the part deferred from 0.4.0).
- Check first: on the ruler nights' circuits, the function gives the RulerSpec those nights used (146 circuits rebuilt
  gate-identical, release condition 1).

## 6. Fractional-angle gates

- psf-verify 0.1 stops at rzz, rx and rzx (`UnsupportedGates`). First the mirror alone: the inverse angle folded into
  the range the device accepts (for rzz, the device's angle range), so that U-dagger stays in the device's gates.
- The twin only after a rounding rule for rzz is fixed (to what Clifford angle, and how the rounding error is
  reported).
- Check first: on FakeFez with fractional gates enabled, the mirror of a compiled rzz circuit returns |0> without noise
  (state vector), and the device's target accepts every gate of it.

## 7. The DIFFERS that noise alone gives

- Beside the card and the ruler tables: how many DIFFERS words shot noise alone would give for that many cells, from
  dry runs of the same job (the notebook's dry7: 5 to 7 % per cell; the 500-seed rerun at t = 1: 3.4 to 4.0 %), and the
  note that the rulers of one cell share the raw counts' noise, so they DIFFER together.
- Check first: the guide recomputed from dry runs of one more job (the sixth night's), against dry7's.

## 8. Named settings in place of version names

- psf-os switches defaults by version strings (`parks_by_default("0.3.1")`, the paired loop on the device from 0.3.3);
  bumping the version to 0.4.0 broke a test for that reason. Replace each with a named setting written into the
  manifest (`parking: "default-0.3.1"`, `paired: true`), the version kept for the record only.
- Check first: reproduce.py gives every committed result SAME with the named settings (100 of 100).

## 9. Where the ring sentinel's scoring lives

Two options, for home to choose:
- (a) move `sentinel.verdict` into psf-verify as a whole-device check (a ring of the device's own couplers, built from
  the circuit as sent), so that the card is complete without psf-os;
- (b) take the sentinel out of the card and report it in psf-os's own job report, the card holding only checks made of
  the user's circuit.
- Check first, for (a): the sentinel's status recomputed by psf-verify on every committed record equals psf-os's.

## 10. Reproduction

- `reproduce.py` resumable: one result per step with its state on disk, so that a run stopped half-way (the
  workplace's two-CPU run on 2026-12-02 stopped twice) continues where it stopped.
- A small subset that needs no notebook checkout runs in GitHub's tests; the full run stays at home and on a POD.
- A "reproduction bundle" per release on Zenodo: the folders and the old tools that release's reproduction reads, and
  nothing else. Records name the **sha256 before compression** as the reference (gzip headers carry times).
- Check first: the subset's run time on GitHub's runners (guess, not measured: a few minutes), and the bundle's size.

## Found on 2026-12-03 (the POC and the DD night's preparation)

- **Any compiler's output takes the same checks.** `POC/examples/three_compilers.py` (psf-verify branch
  poc-2026-12-03): one circuit compiled by Qiskit 2.6.2, TKET (pytket 2.18.5) and BQSKit 1.2.1 for the same 16-qubit
  line of FakeFez with CZ, RZ, SX, X; all three outputs stayed in psf-verify 0.1's gate set and took the checks
  unchanged. BQSKit synthesises numerically: its output's exact <Z> differed from the circuit's by up to 7e-8 (the
  others by 3e-15); a report should say which compiler made the circuit and how close it is.
- **Delays pass.** psf-verify 0.1's build.checks accepts circuits with delays (the DD night's circuits): the floor, the
  mirror and the twin carry the delays. Whether a mirror should keep a DD sequence in both halves is a question for
  item 6's mirror rules.
- **The first DD build put pulses on qubits the circuit does not use** (a qubit that only a barrier crosses had idle
  "windows" between barriers); caught by sampling (the DD copies needed more qubits than their originals) and fixed
  the same morning, with a check that a DD copy acts on the same qubits as its original. A tool that writes into
  circuits needs that check as a rule (an item for psf-verify's mirror and twin builders too: they act only on the
  user circuit's own qubits, which test_plan covers).
