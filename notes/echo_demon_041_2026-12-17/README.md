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
