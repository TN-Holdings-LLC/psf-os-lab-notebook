# psf-verify: design draft v0 (home, 2026-12-01)

Design only: nothing is built, nothing is declared. Building starts after paper 12 (the cut of 2026-11-29). The
owner's decisions behind it: the checks are a part of their own (2026-11-29/30), shipped as their own package,
psf-verify (2026-12-01). The licence and the repository were decided on 2026-12-01 (section 6).

## 1. What it is, and what it is not

psf-verify adds checks made of the user's own compiled circuit to the same job, and reads them back from the raw
counts. It answers two questions per job: can this result be read, and how much of the signal did the device keep.

- It works on the circuit **as it will be sent** (physical qubits, the device's gates, after any compiler). It
  never places, routes or translates gates, and it never reads a calibration number.
- It cannot check a job after the fact: the check circuits have to be built before the job and run in it.
- It never corrects a result with a check. Checks are reported beside the result (as in psf-os today).
- What the backend has to do: run each circuit as sent (no pass that cancels a mirror), and return counts per circuit.
  Nothing in it assumes heavy-hex; the tests of v0.1 are all on IBM Heron records.

## 2. The boundary

    psf-os (placement, entrance, device, IBM I/O, registry, loop, feed-forward)
        |  depends on
        v
    psf-verify (check circuits, recount, words, seals)   <- never imports psf-os

- The ring sentinel, the scan and the registry stay in psf-os: they are built on the heavy-hex rule's rings.
- The notebook's procedures stay in the notebook: `reproduce.py`, `tools/procedure_dry.py` (rule 6),
  `tools/check_readme_numbers.py`, `tools/declaration_check.py`, `tools/ruler_nights_side.py`, the prediction
  ledger. They may call psf-verify.
- The independent recount (`tools/ohm_ruler_verify.py`, the home VS) stays **outside** the package on purpose: it is
  the second hand. The package's tests compare against it; the package never imports it.

## 3. Modules of v0.1 (where each comes from)

| module | what | from |
|---|---|---|
| `psf_verify.build.floor` | the compiled circuit with every non-diagonal single-qubit gate removed | psf-os `user2d.floor_of` |
| `psf_verify.build.mirror` | U, a barrier, U^dagger on the same qubits and edge order | psf-os `mirror2d` |
| `psf_verify.build.twin` | the Clifford twin (RZ rounded to multiples of pi/2) | psf-os `twin` |
| `psf_verify.build.rulers` | string mirrors, \|0> mirrors, readout pairs at head and tail | notebook `gpu/ohm_ruler_night3.py`, `night5.py` (build parts) |
| `psf_verify.assent` | the circuit as sent: waits, parked qubits, gate summary and hash | psf-os `compiled`, `gatehash` |
| `psf_verify._sim` | the noiseless walk assent needs (added 2026-12-01h) | psf-os `footprint`, `feedforward` (parts) |
| `psf_verify.recount` | counts to <Z> and shot SE; rulers (a)-(d), (d1), (e), (de), (a'); direction; uniformity | psf-os `user2d.card` (reading part), notebook `night*.py` (score parts) |
| `psf_verify.words` | READS / AGREES / DIFFERS / NOT READ, t-quantile widths, the [OWNER] word rules in one place | notebook `word_ruler`, `word_uniform`, `word`; psf-os card words |
| `psf_verify.seal` | sealed answers (hash, answers by label), declaration hash | notebook `cmd_answers`, sealed-answer files |

Every [OWNER] mark in the source moves with its rule, unchanged.

## 4. The interface (sketch, not final)

```python
from psf_verify import build, recount, seal

plan = build.checks(compiled, kinds=("floor", "mirror", "twin", "rulers"), readout="head+tail")
circuits = plan.circuits          # the user's circuits and the check circuits, each with a label
manifest = plan.manifest          # label -> which check, which qubits, which user circuit
seal.write(answers, plan, out)    # optional: answers sealed before the run

card = recount.card(manifest, counts, answers=None)   # counts: label -> {bitstring: n}
card.words                                            # per cell and ruler, with d, se, width
```

psf-os 0.4's `run2d` and `result2d` then call these instead of their own copies; their output files keep today's
names and fields.

## 5. Release condition: nothing moves in the numbers

psf-verify 0.1.0 and psf-os 0.4.0 are released only when all of these hold:

1. **Same circuits.** For every committed job, the check circuits psf-verify builds are gate-identical
   (`gatehash`) to the ones that were sent.
2. **Same numbers.** Its recount gives every committed score (rulers of nights 3, 5 and 7; user2d cards) to 1e-9,
   with the same words.
3. **Reproduce.** `reproduce.py` with psf-os 0.4 + psf-verify 0.1: every result SAME (99 of 99 on 2026-12-01).
4. **Second hand.** The independent recount agrees on nights 5 and 7.
5. **A stranger's trial.** The workplace VS's empty-environment trial (as on 2026-12-01) passes for psf-verify's
   own Quick start, without psf-os installed.

## 6. Open points

1. **Licence: AGPL-3.0, with the CLA** (decided by the owner, 2026-12-01). The CLA keeps the option of other terms
   later. The CLA text is still to be written; a lawyer's reading is advisable (not legal advice).
2. **Repository: its own**, TN-Holdings-LLC/psf-verify (decided by the owner, 2026-12-01).
3. Readout circuits under twirling (from 2026-12-01: decide in 0.4). Proposal: twirl the readout pairs with the
   same frames as the circuits they read, or record that they are not twirled; the choice goes in the manifest.
4. The t = 1 DIFFERS of 2026-11-30 is not explained by shot noise (`notes/dry7_2026-12-01`, 500 runs: spread / SE
   1.05). It does not block the package; its README states it as a known open point.
5. The name: `psf-verify` was free on PyPI on 2026-12-01 (pypi.org returned 404 for psf-verify, psf_verify,
   psfverify). Registered only at release.
6. Versions: psf-verify 0.1.0 with psf-os 0.4.0; psf-os pins `psf-verify==0.1.*`.

## 7. Order of work (after paper 12)

1. Create the repository (home, VPN ON) with the licence and the CLA.
2. Move the build parts with their tests (condition 5.1).
3. Move recount and words (conditions 5.2 to 5.4).
4. psf-os 0.4 calls psf-verify; README sections (collaboration, CLA); Quick start for psf-verify (condition 5.5).
5. Releases and Zenodo records for both.

## 8. After the first build (workplace 2026-12-01h, psf-verify 9018581; decisions of home, 2026-12-01)

The workplace moved the build parts and assent (no change in the computation; only imports). 146 recorded check
circuits rebuilt gate-identical (rulers of 11-26, 11-27, 11-30; twin 11-13; daily 11-05 fez; os3d-gate 11-07), with
no psf_os installed; the workplace VS's second hand: 9 of 9 identical to the last digit on Linux. Home re-ran the
12 tests against the notebook at 6c04abe1: 12 passed.

1. Mirrors are finished on a Target built from the circuit's own qubits and couplers (`target_of`). An optional
   `target=` argument is added so that psf-os 0.4 can pass its own map-free Target.
2. The finishing level stays an explicit argument (`zero_mirror(..., level=1|0)`); the manifest records it for every
   mirror (`mirror_level`). Kind names would hide the one thing that differs.
3. Rulers need more than the user's circuit (string X positions; string bits, physical qubits and classical bits in
   order). `build.checks` takes them as an explicit ruler specification beside the compiled circuits; psf-os 0.4
   fills it from its cells. Section 4 is to be rewritten with it in the next step.
4. Condition 5.1 applies to records that keep the circuits that were sent. Excluded, with the reason in the README:
   os2d-2026-11-04 (no circuit file in the record) and the three hexagonal mirrors of os3d-gate-2026-11-07 (built by
   psf-os from a logical circuit the record does not hold).
5. `_sim` is in the table above.
6. "Gate-identical" means: same gate names, qubits, classical bits and order, with angles rounded to 10 decimals. The
   last digit of an angle can differ between machines (Windows with numpy 2.4.6: up to 8.9e-16 on three string
   mirrors; cause not measured). The README says so (done in 9018581).
7. Names: `authors` in pyproject stays "TN Holdings" (as on Zenodo and CITATION.cff); the CLA names the legal party,
   TN Holdings LLC. The difference is intended.

## 9. Step 3 (workplace 2026-12-02a, psf-verify 7a36ff4 and the workplace VS's foreign-circuit trial f3b4e08)

`build.checks(compiled, kinds, rulers=RulerSpec, mirror_level, target)` with an explicit ruler specification and a
manifest that records every mirror's finishing level; 27 tests pass with no psf_os installed (home re-ran them against
the notebook: 27 passed). Section 4's rewrite proposed by the workplace is copied word for word to
`psf_verify_design_step3.md` (from psf-verify `docs/design.md` at 7a36ff4). Decisions of home, 2026-12-02:

1. Classical registers: check circuits built for a user's circuit take the user's register name; the circuits rebuilt
   from the records keep the names they were sent with (gate-identity is not touched).
2. Fractional gates (rzz, rx at arbitrary angles): not handled in psf-verify 0.1. `build.checks` stops with a plain
   message (which gate, and that the circuit has to be compiled without fractional gates). Taken up after 0.4.
3. A twin whose exact answers are all +1 (flat) says nothing about the transfer; the manifest marks it (`twin_flat`),
   and the reading reports it beside.

## 10. Readback and the end-to-end example (workplace 2026-12-02b; psf-verify 579301b)

step3b (register names, `UnsupportedGates` for fractional and other gates, `twin_flat`), the readback (recount, words,
seal; seven [OWNER] marks moved with their rules) and the workplace VS's `examples/e2e_qiskit_fakefez.py`. Re-read from
raw counts alone, psf-verify gives every number (1e-9) and word of scores3 / scores5 / qubits.csv of 11-25, 11-26,
11-27, 11-30 and 12-01, the twin cards of 11-13 and the os2d scores of 11-04; for 12-01 it agrees with the home VS's
independent output on every value. 43 tests (home re-ran them against the notebook: 43 passed). Decisions of home,
2026-12-02:

1. score4 (11-26's scores4.json and its qubits.csv) moves too, so that every ruler night with a readout pair is
   covered.
2. The manifest gains the couplers (`edges`, the user's CZ pairs) and the cell (arm, t, pair) of each check circuit;
   card then lists flagged couplers, and score3 / score5 can be folded into card in a later step.
3. The ring sentinel's verdict stays in psf-os (it is built on heavy-hex rings, section 2); card takes its value.
4. 11-24's scoring (night.py `cmd_score` and its tables 1 and 2) does not move: one night, read by its own tool in the
   notebook.
5. card accepts answers as an array in classical-bit order, and computes the twin's exact answers itself when
   `twin_answers` is not given (the twin is Clifford).
6. The user's verdict (READS, r) is shown only when the user gives exact answers; without them, card shows the checks
   alone. The README says that a plain mean of Z can be small for patterns such as an alternating start, whatever the
   shrink.
7. The example fixes Aer's seed, and the Quick start says that the last digits can differ between machines.

## 11. Ready for release except condition 3 (workplace 2026-12-02c; psf-verify 861fc67, README f9f71d9)

step4 (score4; edges and cells in the manifest; card takes a Plan, answers as a dict or an array, builds the twin's
answers itself, gives the user's verdict only with answers), the public entries (`__all__`, docs/api.md with eight
examples), version 0.1.0 (sdist and wheel, twine check passed), CHANGELOG, CITATION.cff, the CI workflow (runs when
pushed) and the README's release-condition table. 69 tests (home re-ran them against the notebook: 69 passed).
Conditions 1, 2, 4 (11-27, 11-30 and 12-01 agree with the home VS's independent checks) and 5 (from the wheel alone on
Python 3.11 and 3.13) hold; 3 waits for psf-os 0.4. Decisions of home, 2026-12-02: the README's wording 2 until the CLA
is in force (issues first, no pull request merged; f9f71d9); the Quick start as it is; "3 - Alpha"; the lower bounds numpy
2.4 and qiskit 2.6 (the oldest tried); the synthesis paper's PDF metadata is filled only in a later version; records
that wrote edges with logical numbers (daily 11-05) are compared after mapping, as now.

## 12. Condition 3 and the night of the releases (2026-12-02d)

psf-os 0.4.0 (d9dd4e0): psf-os depends on psf-verify 0.1 and its check modules keep their names and call psf-verify
inside (31 functions compared by syntax tree first: all the same). With psf-os 0.4.0 and psf-verify 0.1.0 installed as
their Quick starts say, `reproduce.py --gate-hash` gave 100 of 100 SAME and the rebuilt gates the same in 4 of 4 (the
workplace VS's POD); psf-os's tests 366 passed, 21 skipped (not slow), at the workplace and again at home. Adding the
rulers to a user's job through psf-os's entrance moves to 0.4.1. psf-verify's Quick start installs from GitHub (not
on PyPI yet); its README marks condition 3 as passed (5a44635), and its sdist and wheel are built at home from that
commit. The owner releases psf-verify 0.1.0, psf-os 0.4.0 and paper 12 on the night of 2026-12-02, in that order;
psf-verify is linked to Zenodo through GitHub.

## 13. psf-verify's history rewritten before it went public (home, 2026-12-02)

Before the repository was made public, home found one commit (the workplace VS's `examples/e2e_qiskit_fakefez.py`)
whose committer was the workplace machine's own git identity instead of The Architect. As that commit had never been
pushed (GitHub held 42eacf0), the history after 42eacf0 was rewritten locally to The Architect, with every tree and
every date unchanged; nothing was force-pushed. The hashes named in sections 8 to 12 and in the workplace's reports
after 42eacf0 map as follows (old -> new): 7a36ff4 -> 05e462c, f2a614a -> 2201803, 579301b -> 6803ff8,
16ab869 -> ca09939, f9f71d9 -> 0dbb4a3, 861fc67 -> 71f86cd, b4c9362 -> 696bada, 5a44635 -> 77f1566,
4e5870e -> 471e79d (the release commit; the same tree and commit time, so the wheel built from 4e5870e is the same).

## 14. Released (the owner, 2026-12-02 evening CET)

psf-verify 0.1.0: GitHub release v0.1.0 at 471e79d (the repository made public; CI green, 1 min 35 s), Zenodo
10.5281/zenodo.24746207. psf-os 0.4.0: GitHub release v0.4.0 at 62c5678, Zenodo 10.5281/zenodo.24746814 (a new
version under 10.5281/zenodo.24211404). Paper 12: Zenodo 10.5281/zenodo.24746946 (all versions 24746945). The DOIs were
written into CITATION.cff (psf-verify 339b063, psf-os 6f3f127) and the arXiv metadata the same evening.
