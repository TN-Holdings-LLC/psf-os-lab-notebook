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

## Added on 2026-12-03 (the workplace's and the workplace VS's lists of improvements, merged; home's order)

Nothing here changes the DD night's declaration, its run script or its tools: the night runs as drafted. The order is
home's (instruction 2026-12-03c). Each item, as above, is checked before it goes in.

### A. First, in psf-os 0.4.1 (little work, much use)

1. **The author's check before a commit.** A pre-commit hook that stops a commit whose author or committer is not The
   Architect, the same file in psf-os, psf-verify and the lab notebook. (On 2026-12-02 a rebase on the workplace
   machine wrote that machine's git identity into one psf-verify commit; the same day a home psf-os commit carried Claude's
   name. Counting names before a take-home catches both, but only after the commit.) Check first: the hook refuses
   both cases and passes a normal commit, on Linux and on Windows' Git.
2. **Runs that continue where they stopped.** One shared part for dry_dd.py and reproduce.py: each circuit's (or
   result's) output written as soon as it exists, existing outputs skipped on a rerun, progress printed every minute.
   (The FakeFez run of 2026-12-03 was lost to a container restart; reproduce stopped twice on 2026-12-02.) Check first:
   a run killed half-way and restarted gives the same files as one uninterrupted run.
3. **The take-home script as one tool.** Prerequisites checked, then the names counted (as the workplace's pack script
   now does), the folder rounded up, the leak check, SHA256SUMS. Check first: it reproduces a past take-home's
   contents and refuses a planted foreign identity and a planted local path.
4. **Checks that are checked: planted faults as fixed tests.** For every tool that writes into circuits, the faults
   that its check must catch, kept as tests: an X turned into SX, a lengthened delay, a 1 dt delay, a pulse on a qubit
   the circuit does not use. (On 2026-12-03 the first DD build's fault was invisible to a state comparison; only the
   same-qubits check found it.) Check first: each planted fault makes check FAIL, and the clean build passes.
5. **One shared check for every rewrite, in psf-verify.** The five checks of the DD tool (gates; the same unitary up to
   one-qubit identities between the same events; the rewrite fits the waits; the time grid; the same qubits) as one
   psf-verify function. Parking and DD go through it, and so does any later rewrite. Check first: it gives the DD
   tool's results on the 350 circuits and catches the four planted faults of item 4.

### B. In 0.4.1 or psf-verify 0.2, once home has fixed the design

6. **The run script made from the declaration.** A tool beside procedure_dry.py that writes the run script from the
   declaration's device procedure, with one way to stop (`if ! ...; then echo STOP; exit 1; fi`); rule 6 then also
   checks that the script equals what the tool makes. (On 2026-12-03 the workplace VS found that, under set -e and
   pipefail, a failing pipeline ended the script before its STOP line, a pattern also in home's 11-27 form.)
7. **The ring sentinel kept as built.** The sentinel's circuits built once, saved as QPY and reused, and a test that
   its gate hashes are equal across machines. (On 2026-12-03 its RZ angles differed between three machines with the
   same library versions: pi/4 on 12-01's night, 0.658 at the workplace, another value on the VS's POD.)
8. **A map of the waits in the manifest.** Per qubit, the idle windows (length and place) from the device record's
   instruction lengths only; no error number is read. (The DD night's preparation found 514 thousand dt of waits in
   175 circuits, mostly inside the light cone.)
9. **DD as a setting of the entrance, and the queue rule in submit.** `dd: "xx"` in the manifest, off by default, the
   sequence written into the circuits (SamplerV2's own DD stays off); submit refuses when the device shows more pending
   jobs than a set number and writes that number into submission.json.
10. **The reading table inside the declaration, read by the tools.** A small structured table (what is compared, by
    which ruler, with what width) that score reads to write the words, so that the declaration and the tool cannot
    disagree. (The DD tool's DQ words were written into the tool by hand from the draft.)
11. **FakeFez dry runs with the waits written as delays in both arms.** Aer adds no noise to a wait that is not a
    delay, so in the DD night's FakeFez reference the no-DD arm's waits were noise-free and the comparison could not
    show what DD does. In the simulator's dry runs only, the no-DD arm is also scheduled as late as possible with its
    waits written as delays; the circuits sent to the device do not change. Not needed before the DD night (the
    reference decides nothing).

### C. Later (guesses until measured)

12. **A function hash beside the gate hash**: a hash of what a circuit does (for example its exact <Z> per qubit, or a
    canonical form), so that two builds that differ only in an equivalent decomposition are seen as equal.
13. **Faster simulation**: circuits reduced to the qubits they use with the noise model's qubit numbers mapped to
    them (the t = 4 circuits took over 180 s each on full width), and Aer's thread count taken from the container's
    cgroup limit rather than the machine's CPU count.
14. **Per-night lock file and the CPU in versions.txt**: one file that pins every package version of a night's run,
    and the CPU model written beside the versions (the sentinel's angles depend on the machine).

### D. The simulator (reference only)

The workplace's and the workplace VS's lists of 2026-12-03, merged in home's form (instruction 2026-12-03d). A
simulator decides nothing in a declaration: it is a dry run or a reference. Nothing here changes a declaration, a run
script or a tool already used for a record.

**D1. Lighter noise-free runs (little work, first).**
- The probabilities are made once and each seed's shots are drawn from them (multinomial). Aer's `save_statevector`
  or `save_probabilities` is used; `qiskit.quantum_info.Statevector` is not used in the notebook's tools (on
  2026-12-03 it did not finish a 22-qubit comparison in 15 minutes; Aer did it in a few).
- A DD copy, which check has found to act as its original, takes its original's counts in a noise-free run.
- The circuits go to Aer in one run, with the thread count taken from the container's CPU limit (cgroup); counts only,
  not `memory=True`.
- Each seed writes its counts only, not a copy of the whole build (dry7 copied about 96 MB per seed).
- Check first: the new runs' counts have the same distribution as the old runs' (within shot noise). They are not
  equal digit for digit (Aer's seed and numpy's multinomial are different generators), so the reproduction of past
  records keeps the old runs, and the new runs are used for future dry runs only.

**D2. Counts made by calculation for circuits whose answer is fixed** (the |0> mirrors, the string mirrors, the
readout circuits). Only after the check that the noise-free simulation also made (that a mirror really returns its
start) has moved to a structural check (U U-dagger is the identity, on psf-verify's side): the check is moved, never
dropped.

**D3. Noisy runs on the qubits the circuit uses.** Reduced to at most 22 qubits, with the noise model's qubit numbers
mapped to them; a density matrix at 12 qubits or fewer (exact expectations, no shot noise). The noise model is the one
FakeFez carries, handed to Aer as it is; no model is built from the day's calibration error numbers (the rule). Check
first: on one small circuit, the full-width matrix-product-state run and the reduced run give the same expectations.

**D4. Clifford circuits by Aer's stabilizer method.** Without noise, as they are. With noise, careful: FakeFez's
noise holds relaxation, which is not a Pauli channel, and Aer's stabilizer method cannot take it as it is; a Pauli
approximation is a different model and is written as such where used.

**D5. The full-width FakeFez reference for DD is not run** until B-11 (the waits written as delays in both arms) and
D3 are done. Whether FakeFez is heavier than the device is seen by comparing one run with the device's records (the raw
W and the like), never by reading calibration numbers. (On 2026-12-03 the reference at t = 3 gave raw W ratios of
0.55 to 1.07 without DD, where the device's 12-01 night gave 0.060 to 0.255: heavier there, on that one comparison.)

### E. Hints from history (2026-12-04)

Home's instruction 2026-12-04i; the owner's decision of 2026-12-04 14:53 (home's plan as written). The aim: an
operating layer, compiler and checker that learn from their own records and keep reviewing their own rules under
conditions fixed in advance. They never rewrite themselves: they measure; when a declared condition is met they say
so; a person decides and declares again.

Where the hints come from (one line each):

- The Apollo Guidance Computer's Executive (1960s): a small scheduler with priorities; the 1202 alarms on Apollo 11's
  landing were overload, met by dropping the low-priority jobs and restarting the important ones.
- SAGE's marginal checking (1950s): voltages varied on purpose to find weakening vacuum tubes before they failed.
- Hamming's codes (1950): error correction invented because relay machines were unreliable, not after they were not.
- IBM System/360 (1964): an instruction set fixed as a contract, apart from how each machine implemented it.
- Fortran (1957): accepted once its compiler was shown to produce code nearly as fast as code written by hand: the
  cost of the layer was measured and shown.
- SPEC (1988): benchmark results published under run rules and full disclosure.

**The principle: a review condition for every rule made for today's weak machines.** Each of these rules gets a
condition, measurable from the project's own records, under which it is to be looked at again. The conditions below
are proposals [OWNER]: the owner decides them. When a condition is met, a tool reports it and nothing else; the rule
changes only by a new declaration.

| rule | proposed review condition [OWNER] |
|---|---|
| refuse what cannot be placed by formula | the cost of routing, read from records that already hold a Qiskit arm (TOQB d5a, d6 and the like; E-7), falls below a share fixed in advance (for example: the routed arm's kept signal within 2 SE of the formula arm's on the same night, at most of the sizes, on two devices) |
| read no calibration map | declared runs that already gave an arm the day's map (TOQB d6's special condition at n = 20, where it came within error) show that arm within error of the map-free one on a share of sizes and nights fixed in advance; computed from those records only (no error number is read for the review; the rule stays until a declaration changes it) |
| order fixed by formula | the formula's schedule and a searched one differ in the rulers by less than a fixed width on several nights |
| a dead path expires after 7 days | E-1's series shows low runs that come back within 7 days on a fixed share, or none that do (on 2026-12-04: none came back over 9 days; see E-1) |

Items (the numbers of the workplace's list):

- **E-1 Health series** (started 2026-12-04): `tools/health_series.py`, `results/health-series-fez-2026-12-04`. Per
  physical qubit and night, the t = 4 |0> mirror over the arms and the readout ruler e_q where measured; runs of low
  nights; whether a low run came back, and within 7 days. On five ibm_fez nights (11-24 to 12-03, copy drow 4):
  101, 102 and 104 low on all five, 103 on the last four, none came back; the other 18 never low; no qubit low on one
  night only.
- **E-2 The shape of the errors** (psf-verify 0.2 candidate): per night and qubit, a short summary of the cards'
  shrink and rest (a bent pattern, not only a smaller one), and errors that sit on particular couplers: material for
  whoever chooses an error-correcting code (guess, not measured, how useful).
- **E-3 The contract "the circuit as sent", as a versioned specification**, with conformance tests: the gate set,
  the time grid, no pass that cancels a mirror, refuse what cannot be placed. Run on the outputs of several compilers
  (the three of psf-verify's `POC/examples/three_compilers.py`).
- **E-4 The cost of checking, in every report** (started 2026-12-04, psf-verify `POC/run_poc.py`): the circuits the
  checks add (and how many times the user's circuits they are), the shots, the seconds by 2.6 + 0.000269 x circuits x
  shots, with and without the checks.
- **E-5 Run rules and a disclosure template** (a document): declaration before the data, raw counts, the headline
  beside the essential number, written so that others can use it.
- **E-6 A stress sentinel** (after draft 1's night): draft 1's part B (CZ pairs on an edge at a fixed length) carried to
  the whole chip, to find weakening couplers before they fail.
  - 2026-12-07: drafted as `prereg/drafts-2026-12-07/edge_scan.md` with `gpu/edge_scan.py` (every working coupler,
    5 circuits per k on the fez record). The path to use its table in psf-os (a bad edge avoided like a dead path of
    the scan, listed with an expiry, read from the project's own circuits) is written here only; the boundary stays:
    psf-verify does not place circuits, psf-os does.
- **E-7 No new night.** Comparing formula and search is settled and not tested again (the owner's decision). The
  review condition for "refuse" is computed only from records that already hold a Qiskit arm (TOQB d5a, d6 and the
  like): the cost of routing, never a verdict.
- **E-8 Fewer circuits by a declared priority instead of no run** (a reserve step: when the queue or time rule would
  stop a night, run a smaller job made of the circuits of the highest declared priority). It changes how declarations
  are written, so the owner decides first.

**Decided by the owner, 2026-12-04, 07:13 CET (home's proposal):**
- The review conditions stay proposals [OWNER] for now: their numbers and widths are set after E-7 has computed the
  cost of routing from the existing records (no line drawn before the data).
- E-8 is not taken up now (the queue rule stopped one night, and raising the limit settled it).
- The seven-day expiry of dead paths is kept as it is; the health series is recorded only. It is one device (ibm_fez)
  over nine days; the rule is looked at again if ibm_kingston shows the same shape.

**Decided by the owner, 2026-12-07 (01:26 CET; home's proposals on the workplace's 12-07a and 12-07b):**
- The edge scan is declared with spacing 1, k = 0, 4, 16, 4 000 shots and one prediction (ES-1: 102-103 falls and is
  negative at k = 16): `prereg/edge_scan_2026-12-07.md`.
- The three hypothesis drafts: the echo adds the steps pi/2 and pi; the demon waits for the order of its bits to be checked
  on the feed-forward night's raw counts before it is declared (done 2026-12-07: one classical register, as on the
  feed-forward nights; the rightmost character is c[0]); the wall goes to depth 3 first.
- psf-verify 0.2 candidate: **the check circuits as templates, only their angles rebound** (the workplace VS's
  iteration time, 2026-12-07: the checks' build is about 97 % of one iteration, 167 to 487 ms at 12 to 24 qubits;
  the twin's `Clifford.from_circuit` builds about 2 350 nested circuits per call). The sample `report.json` is
  rebuilt with `run_poc.py` (with the cost row; a simulator's last digits change with the machine). No `--sim` timing
  on the pod: in a real loop the device runs the circuits, so the build time is the number that matters.

### F. Qiskit versions (2026-12-07, home's instruction f; a proposal only)

**As it is now.**
- The device nights run on psf-os 0.3.3 with qiskit 2.5.2, fixed as written in each night's `versions.txt` (for
  example `results/split-2026-12-04/versions.txt`: Python 3.12.13, qiskit 2.5.2, qiskit-aer 0.17.2).
- The published psf-os 0.4 and psf-verify 0.1 (2026-12-02) need qiskit 2.6 or later (psf-verify's `pyproject.toml`:
  `qiskit>=2.6`).
- The workplace's try-builds of the drafts and its re-scores run on qiskit 2.6.2 with psf-os 0.3.3. The re-scores of
  2026-12-07 there (the DD night and the split night, `reproduce.py`) gave the records' numbers.
- QPY files written by qiskit 2.6.2 are format 18, which qiskit 2.5.2 cannot read (the workplace VS, return 26,
  on the demon draft's circuits). A night's QPY written on 2.5.2 is read by 2.6.2; the other way round is not.

**[OWNER] Proposal.** Move the environment to qiskit 2.6.x on the night the device tests move to psf-os 0.4. Before
that night, re-score the same records with psf-os 0.4 (`reproduce.py --psf-os` at the 0.4 checkout, every entry, with
`--gate-hash`) and check that the numbers are the same; the move waits if any entry differs. Until then the nights
stay on psf-os 0.3.3 and qiskit 2.5.2, and a QPY meant for the night's machine is written on 2.5.2.

### G. A candidate for psf-verify 0.2: the mirror ruler in both orders (2026-12-10, home's instruction, item 4)

Question 3 (2026-12-09, `results/arrow-night-2026-12-09`) ran U then U-dagger and U-dagger then U on the same chain
with the same CZ count, gate counts and length, and P(all 0) differed by up to 0.20 (place B, s = 2). A mirror
ruler that runs one order alone carries that difference inside its reading. Candidate: the mirror ruler runs both
orders (U then U-dagger, and U-dagger then U) in the same job and reports them side by side, with their mean and
their difference (2 SE) beside the mirror's usual reading. Cost: twice the mirror circuits. Not designed yet; for the
0.2 plan.

## F. Decision (owner, 2026-12-10 13:55 CET)

The nights move to psf-os 0.4.1 with qiskit 2.6.x from the next group of new declarations (the wall, the echo and the
demon, or the swap-network check, whichever is declared first). The group now under way (the size question, the
arrow-phase test, the edge scan again on ibm_fez, avoid-pays) stays on psf-os 0.3.3 (e652257) with qiskit 2.5.2, as
declared. Before the first 0.4.1 night: a home try-build and rule 6 in a fresh environment with psf-os 0.4.1 and
psf-verify 0.1.0, the run script's version checks changed to 0.4.1, and the versions written into the declaration.
