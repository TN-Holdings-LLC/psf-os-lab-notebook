# The owner's decisions of 2026-12-18 (01:31 CET) into the drafts and run scripts (workplace, 2026-12-18 c)

Home's instruction of 2026-12-18 c. The decisions (the plan's last line, 4a81960e): (1) home and the workplace build the
same bytes with `OPENBLAS_CORETYPE=Haswell`; (2) the deep wall's prediction "CHAINS DIFFER (+) at t = 4 and 5"; (3)
twirl 2 at K = 32 x 250 shots with TW-3a and TW-3b as words; (4) the avoid-pays repeat runs as declared, first. No
declaration, record or declared tool is changed. psf-os 0.4.1 (e617126), psf-verify 0.1.0, qiskit 2.6.2, numpy 2.5.5.

The pass conditions below were written and committed before anything was changed or run.

## Pass conditions

- **H1, run scripts.** `notes/drafts_2026-12-18/run_wall_repeat.sh` and `run_avoid_pays_repeat.sh` export
  `OPENBLAS_CORETYPE=Haswell` before their first Python line, print the OpenBLAS kernel numpy reports (the
  `corename.py` way) and stop before anything is built if it reports a kernel other than Haswell (a machine where it
  cannot be read goes on, and says so); `versions.txt` gets `openblas_coretype: Haswell` and the kernel as read.
- **H2, dry runs.** Both scripts run dry at the commit that holds the changes (the 2026-12-17 fetch_in; the avoid-pays
  stand-in as before): both jobs built and checked, stopped before sending, the notebook put back; the dry wall build's
  `answers.json` sha256 begins **4b3bdf1de4232f50** (home's).
- **H3, `wall_repeat.md`.** Its answers paragraph gives one value, 4b3bdf1de4232f50 with the Haswell kernel, and the
  workplace's 754ec3432b96480f beside, as the value with the SkylakeX kernel. Rule 6 again on both repeat drafts, with
  `OPENBLAS_CORETYPE=Haswell`: no line FAIL.
- **H4, deep wall and twirl 2.** `deep_wall.md` places the prediction with its one-sentence ground and loses its
  [OWNER] marks; `twirl_arrow2.md` is at K = 32 x 250 shots (28.4 s; 30.4 s with fez's margin) with TW-3a and TW-3b as
  words, the K = 32 beside line kept, [OWNER] marks removed. With the Haswell kernel: deep wall 12 of 12 PASS (its
  answers' sha256 written), twirl 2 at K = 32 x 250 384 of 384 PASS with identity = twirled in length, rule 6 no FAIL
  on both. Run scripts for the two (in the form of the repeat scripts, with the Haswell export) run dry.
- **H5 (beside).** The echo and demon run scripts of 2026-12-17 f get the same Haswell lines, so that every coming night
  builds with the same kernel; each runs dry.

## Results (run after the conditions above were committed)

| condition | result | file |
|---|---|---|
| H1 run scripts | `run_wall_repeat.sh` and `run_avoid_pays_repeat.sh` export `OPENBLAS_CORETYPE=Haswell` right after PYTHONPATH (before the first Python line), read the kernel numpy reports and stop if it is not Haswell ("could not be read" goes on and says so); `versions.txt` gets `openblas_coretype:` and `openblas_kernel:`. A copy exporting SkylakeX stops before anything is built. **PASS** | the scripts; `dry_run_scripts_2026-12-18c.txt` |
| H2 dry runs | both stopped before sending at DECL 0838a12c, the kernel line "Haswell", the notebook put back; the dry wall build's answers sha256 **4b3bdf1de4232f50** (home's). **PASS** | `dry_run_scripts_2026-12-18c.txt` |
| H3 `wall_repeat.md` | the answers paragraph: 4b3bdf1de4232f50 with the Haswell kernel, set by the run script; 754ec3432b96480f beside as the SkylakeX value. Rule 6: PASS 7, FAIL 0, SKIPPED 6 (avoid-pays repeat: PASS 7, FAIL 0, SKIPPED 7). **PASS** | the draft; `procedure_dry_2026-12-18c.txt` |
| H4 deep wall, twirl 2 | `deep_wall.md`: DW-1 "at t = 4 and at t = 5, WQ-1 reads CHAINS DIFFER (+)" with its ground (0.86 and 0.84 of the exact d on 2026-12-17); answers with the Haswell kernel 18938eb3187e3646 (beside, SkylakeX 412e1fb34af16a57); 12 of 12 PASS. `twirl_arrow2.md`: K = 32 x 250 (28.4 s, 30.4 s with the margin), TW-3a and TW-3b as words (the tool prints them as words now), the K = 32 beside line kept; 384 of 384 PASS, identity = twirled in length on 128 of 128; the same gate hash as the SkylakeX build (6e18686a2a25ac59). No [OWNER] mark left in either. Rule 6 PASS 7, FAIL 0, SKIPPED 6 on both. New run scripts `run_deep_wall.sh`, `run_twirl_arrow2.sh` run dry. **PASS** | the drafts; `try_build_2026-12-18c.txt`; `dry_run_scripts_2026-12-18c.txt` |
| H5 echo, demon | the same Haswell lines, and the machine line, in `notes/drafts_2026-12-17f/run_echo.sh` and `run_demon.sh`; both run dry. **PASS** | `dry_run_scripts_2026-12-18c.txt` |

Correction to a line written today in `twirl_arrow2.md` before it was committed: with K = 32 only place A's first 16
blocks repeat the K = 16 draws; place B's are new (the draws run place by place). The draft says so.
