# The echo and demon drafts of 2026-12-07 on psf-os 0.4.1 and qiskit 2.6 (workplace, 2026-12-17)

Home's instruction of 2026-12-17 (handover), item 3. The drafts are `prereg/drafts-2026-12-07/echo_night.md` and
`demon_night.md` (not declared; not changed here). Plan F: these nights run on psf-os 0.4.1 (e617126), psf-verify
0.1.0 and qiskit 2.6.x. The device record is the newest fez record in the notebook,
`results/avoid-pays-2026-12-14/fetch_in` (the one the twirl and G and Q try-builds used). Nothing is sent.

The pass conditions below were written and committed before anything was run.

## Pass conditions

- **E1 / D1, try-build.** `gpu/echo_night.py build` with the draft's arguments (`--avoid
  results/edge-scan-2026-12-07/avoid_edges.json --start-at 84`) and `check`: every circuit PASS (50 on the draft's
  defaults); `gpu/demon_night.py build --avoid ...` and `check`: every circuit PASS (8). Any difference from the
  draft's text (chain, qubits, circuit count, seconds) is listed, not fixed in the draft.
- **E2 / D2, rule 6.** `tools/procedure_dry.py` on each draft's device procedure as written, on that fetch_in: no
  line FAIL (lines that reach IBM or need counts are SKIPPED by the tool).
- **Seconds (beside, the owner's rule of 2026-12-16).** The charge formula (2.6 + 2.69e-4 x circuits x shots, plus
  the delays) and the limit as 0.4.2 will test it, formula + the device's margin (ibm_fez 2 s); written beside the
  build line's own seconds.
- **Form B is [OWNER].** For each draft, the procedure lines with the readout job first (`gpu/readout_pre.py build`,
  `check`, submit and collect, score, then a second fetch before the main job, as in the twirl and G and Q drafts of
  2026-12-17) are written to a file here and run through `tools/procedure_dry.py` the same way, with their seconds
  beside. Not written into the drafts.
- **The demon's conditional, one line.** Whether any delay sits inside the FF arm's if_else (the form psf-os 0.4.1
  does not price and 0.4.2 counts by the longest branch): counted on the built circuits with psf-os 0.4.2's
  `delay_per_qubit` beside 0.4.1's `delay_record`.

## Results (run after the conditions above were committed)

| condition | result | file |
|---|---|---|
| E1 echo try-build | chain 84..95 (12 qubits), depths 1 and 3, 50 circuits x 2 000 shots; `check` 50 of 50 PASS: the same chain, count and seconds as the draft says | `try_build_2026-12-17.txt` |
| D1 demon try-build | B, A, C = 1, 2, 3; 8 circuits x 4 000 shots; `check` 8 of 8 PASS, the bit-order rows PASS: as the draft says | `try_build_2026-12-17.txt` |
| E2 / D2 rule 6, as written | echo: 7 lines, PASS 4, FAIL 0, SKIPPED 3; demon: the same | `procedure_dry_2026-12-17.txt` |
| form B, rule 6 (beside) | echo: 13 lines, PASS 7, FAIL 0, SKIPPED 6; demon: the same | `form_B_echo.md`, `form_B_demon.md`, `procedure_dry_2026-12-17.txt` |
| the demon's conditional | 4 of the 8 circuits hold an if_else; no delay inside any block (and none at the top level), so 0.4.1 and 0.4.2 price the same; the echo holds no control flow | `conditional_and_042_2026-12-17.txt` |

Seconds (beside; by the charge formula, and the limit as 0.4.2 will test it with ibm_fez's margin of 2 s):

| job | circuits x shots | formula | formula + 2 s | the builder's max_seconds | psf-os 0.4.1 model |
|---|---|---|---|---|---|
| echo (main) | 50 x 2 000 | 29.5 s | 31.5 s | 120 | 31.8 s |
| demon (main) | 8 x 4 000 | 11.2 s | 13.2 s | 120 | 11.9 s |
| readout job, form B only | 2 x 4 000 | 4.8 s | 6.8 s | 30 | 5.2 s |
| echo night in form B | | 34.3 s | | | |
| demon night in form B | | 16.0 s | | | |

The demon's formula holds neither the mid-circuit measurement's time nor the conditional's (the draft says so; guess,
not measured: small next to 4 000 shots). In form B the readout job's low qubits are beside only: the echo's chain
84..95 and the demon's 1, 2, 3 are fixed by the owner's decisions of 2026-12-08; on the 2026-12-14 readout job rule (e)
marked 25, 81, 83, 102, 113 and 148, none of them on either placement.

Beside: the same two builds made with the psf-os 0.4.2 branch first on the path give the same gate hashes as at 0.4.1
(`conditional_and_042_2026-12-17.txt`). The demon's build line in `try_build_2026-12-17.txt` is from a second build
into a fresh folder (the first log kept only its last lines); its circuits are the ones checked.
