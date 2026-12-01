# psf-verify: design draft v0 (home, 2026-12-01)

Design only: nothing is built, nothing is declared. Building starts after paper 12 (the cut of 2026-11-29). The
owner's decisions behind it: the checks are a part of their own (2026-11-29/30), shipped as their own package,
psf-verify (2026-12-01). Open points are marked **[OPEN]** and are the owner's to decide before building.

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

1. **[OPEN] Licence.** AGPL-3.0 with the CLA (keeps the option of other terms; some companies avoid AGPL), or a
   permissive licence such as Apache-2.0 (easier to adopt; harder to sell later). To be decided with the CLA;
   a lawyer's reading is advisable (not legal advice).
2. **[OPEN] Repository.** Its own GitHub repository (TN-Holdings-LLC/psf-verify), or a second package folder inside
   psf-os. Its own repository keeps the licence and the README apart.
3. Readout circuits under twirling (from 2026-12-01: decide in 0.4). Proposal: twirl the readout pairs with the
   same frames as the circuits they read, or record that they are not twirled; the choice goes in the manifest.
4. The t = 1 DIFFERS of 2026-11-30 is not explained by shot noise (`notes/dry7_2026-12-01`, 500 runs: spread / SE
   1.05). It does not block the package; its README states it as a known open point.
5. The name: `psf-verify` was free on PyPI on 2026-12-01 (pypi.org returned 404 for psf-verify, psf_verify,
   psfverify). Registered only at release.
6. Versions: psf-verify 0.1.0 with psf-os 0.4.0; psf-os pins `psf-verify==0.1.*`.

## 7. Order of work (after paper 12)

1. The owner decides 6.1 and 6.2.
2. Move the build parts with their tests (condition 5.1).
3. Move recount and words (conditions 5.2 to 5.4).
4. psf-os 0.4 calls psf-verify; README sections (collaboration, CLA); Quick start for psf-verify (condition 5.5).
5. Releases and Zenodo records for both.
