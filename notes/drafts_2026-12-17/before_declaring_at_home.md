# Before declaring at home: the wall (form B), twirl, G/Q, echo and demon nights, one page

Workplace Claude, 2026-12-17; author The Architect. Home's instruction of 2026-12-17, item 4. Nothing here is declared;
this is the list of what home does, in order, just before declaring each night. Order of nights (the owner,
2026-12-16): wall (form B) -> twirl -> G and Q -> echo -> demon. All five run on psf-os 0.4.1 (e617126 or the
release 5343b0f), psf-verify 0.1.0, qiskit 2.6.x.

## Once, before the first of the three: the new home environment

From `notes/drafts_2026-12-16/VSクロードへの指示_0.4.1環境.md` (the VS instruction), its section 4 and 5:
1. `python -c "import psf_os, psf_verify.assent, qiskit; print(psf_os.__version__, qiskit.__version__)"` gives
   `0.4.1 2.6.x` (psf-os and psf-verify on PYTHONPATH, not `pip install -e`).
2. `python reproduce.py --psf-os <psf-os 0.4.1> avoid-pays-2026-12-14-pre avoid-pays-2026-12-14-list avoid-pays-2026-12-14 edge-repeat-F-2026-12-12 size-night-2026-12-11`:
   5 of 5 SAME (all: 114 of 114 and `--gate-hash` 4 of 4, about 9 minutes).
3. The saved IBM account by its name only (`list(S.saved_accounts().keys())`; the key is never printed), and the
   device list (reads the queue, sends nothing).
4. Write which qiskit-ibm-runtime went in (0.49.0, else 0.52.1) into the night's `versions.txt` note.

## For each night

| step | wall (form B) | twirl | G and Q | echo (form B; added 2026-12-17 f) | demon (form B; added 2026-12-17 f) |
|---|---|---|---|---|---|
| draft | `prereg/drafts-2026-12-16/wall_night_B.md` | `prereg/drafts-2026-12-17/twirl_arrow.md` | `prereg/drafts-2026-12-17/qubit_first.md` | `prereg/drafts-2026-12-07/echo_night.md` | `prereg/drafts-2026-12-07/demon_night.md` |
| the declaration file (copy the draft to) | `prereg/wall_night_<DATE>.md` | `prereg/twirl_arrow_<DATE>.md` | `prereg/qubit_first_<DATE>.md` | `prereg/echo_night_<DATE>.md` | `prereg/demon_night_<DATE>.md` |
| fill in | line 7's sentence "the date and the commit are left blank ([DATE], [COMMIT])" becomes the date; [COMMIT] in "Declared at [COMMIT]" (line 12-13) | "Declared on [DATE] at notebook commit [COMMIT]" (line 11); take out "Not declared" | the same (line 9) | take out "**Not declared**" (line 3) and write there the date and the notebook commit (the draft has no [DATE] or [COMMIT] field) | the same (lines 4 to 5, "**Not declared**" across the line break) |
| also check in the file | the [OWNER] points section is read and either kept as written or removed (the form is B) | the places are `--chains-from results/arrow-night-2026-12-09/arrow/job/manifest.json` | G's list `results/avoid-pays-2026-12-14/avoid_edges_e.json`, Q's `proto/avoid-qubit-first/q_list_2026-12-16.json` | the [OWNER] points (length, shots, prediction) kept or removed; the earlier one-job procedure below the form B block removed | the [OWNER] points (steps, shots, prediction) kept or removed; the earlier one-job procedure removed |
| tool at the declaring commit | `gpu/wall_night.py`, `gpu/readout_pre.py` | `gpu/twirl_arrow.py`, `gpu/readout_pre.py` | `gpu/qubit_first.py`, `gpu/avoid_pays.py`, `gpu/readout_pre.py` | `gpu/echo_night.py`, `gpu/hyp_common.py`, `gpu/readout_pre.py` | `gpu/demon_night.py`, `gpu/hyp_common.py`, `gpu/readout_pre.py` |
| seconds (formula; with fez's 2 s) | 4.8 + 9.1 s (6.8, 11.1) | 4.8 + 19.8 s (6.8, 21.8); 128 circuits x 500 shots (psf-os model 24.9 s) | 4.8 + 22.0 s (6.8, 24.0) | 4.8 + 29.5 s (6.8, 31.5); 50 circuits x 2 000 shots | 4.8 + 11.2 s (6.8, 13.2); 8 circuits x 4 000 shots, without the mid-circuit measurement's and the conditional's time |

Then, for each night, from the notebook's root on the home PC, with the new environment:

1. **Try-build on the latest recorded fez record** (nothing sent; a scratch OUT):
   - wall: `python gpu/wall_night.py build <fetch_in>/ibm_fez/dev OUT/wall --avoid results/edge-scan-2026-12-07/avoid_edges.json --start-at 84` and `check`
   - twirl: `python gpu/twirl_arrow.py build <fetch_in>/ibm_fez/dev OUT/twirl --chains-from results/arrow-night-2026-12-09/arrow/job/manifest.json --beside-list results/edge-repeat-F-2026-12-12/edges/avoid_edges.json --beside-list results/avoid-pays-2026-12-14/avoid_edges_e.json --steps 2 --k 16 --shots 500 --seed 20261217`
   - G and Q: `python gpu/qubit_first.py build <fetch_in>/ibm_fez/dev OUT/qf --list results/avoid-pays-2026-12-14/avoid_edges_e.json --q-list proto/avoid-qubit-first/q_list_2026-12-16.json`
   - echo: `python gpu/echo_night.py build <fetch_in>/ibm_fez/dev OUT/echo --avoid results/edge-scan-2026-12-07/avoid_edges.json --start-at 84`
   - demon: `python gpu/demon_night.py build <fetch_in>/ibm_fez/dev OUT/demon --avoid results/edge-scan-2026-12-07/avoid_edges.json`
   - each ends "check ALL PASS"; the wall's answers' sha256 is written down (754ec3432b96480f... on the 2026-12-14 record).
2. **Rule 6** on the declaration file (each line of its device procedure, without the device):
   `python tools/procedure_dry.py prereg/<file>.md --fetch-in results/avoid-pays-2026-12-14/fetch_in --answers /dev/null`
   expected PASS 7, FAIL 0, SKIPPED 6 for all five (form B: 13 lines). No `--put` is needed.
3. **Commit the declaration** (VPN ON for the GitHub step as usual), and note the commit: that is DECL.
4. **Copy the run script out of the notebook** (it moves the notebook to DECL and back): from
   `notes/drafts_2026-12-16/run_wall_B.sh`, `notes/drafts_2026-12-17/run_twirl_arrow.sh`,
   `notes/drafts_2026-12-17/run_qubit_first.sh`, `notes/drafts_2026-12-17f/run_echo.sh`, `notes/drafts_2026-12-17f/run_demon.sh` to the PC's night folder, for example
   `~/psf_zero_project/run_<night>_<DATE>.sh`.
5. **Run it dry once at DECL** (stops before sending; nothing reaches IBM):
   `NB=<notebook> PSFOS=<psf-os 0.4.1> OUT_ROOT=<scratch> DECL=<commit> DRY_FETCH_IN=results/avoid-pays-2026-12-14/fetch_in bash run_<night>_<DATE>.sh`
   ending "DRY RUN: stopped before sending. Both jobs built and checked" and "notebook back at ...".
6. **The night:** the same command without DRY_FETCH_IN (VPN OFF), CONFIRM=1 (Enter before each job). The script
   stops by itself when ibm_fez shows 4 or more pending jobs at either fetch, when a check fails, or when the readout
   job was not collected.

## What the workplace checked on 2026-12-16/17 (on the 2026-12-14 record, psf-os 0.4.1, qiskit 2.6.2)

| | try-build | rule 6 | run script dry |
|---|---|---|---|
| wall B | 6 / 6 PASS, answers 754ec343... (`notes/drafts_2026-12-16/try_build_AB.txt`) | PASS 7, FAIL 0, SKIPPED 6 | stopped before sending (`dry_run_scripts.txt`) |
| twirl (form B, K = 16 x 500) | 128 / 128 PASS (`try_build.txt`) | PASS 7, FAIL 0, SKIPPED 6 (`procedure_dry_twirl.txt`) | stopped before sending (`dry_run_script.txt`) |
| G and Q (form B) | 18 / 18 PASS (`try_build_qubit_first.txt`) | PASS 7, FAIL 0, SKIPPED 6 (`procedure_dry_qubit_first.txt`) | stopped before sending (`dry_run_qubit_first.txt`) |
| echo (form B; 2026-12-17 f) | 50 / 50 PASS, the readout job 2 / 2 (`notes/drafts_2026-12-17f/try_build_2026-12-17f.txt`) | PASS 7, FAIL 0, SKIPPED 6 (`notes/drafts_2026-12-17f/procedure_dry_2026-12-17f.txt`) | stopped before sending (`notes/drafts_2026-12-17f/dry_run_scripts_2026-12-17f.txt`) |
| demon (form B; 2026-12-17 f) | 8 / 8 PASS, bit-order rows PASS (the same file) | PASS 7, FAIL 0, SKIPPED 6 (the same file) | stopped before sending (the same file) |

Not checked at the workplace: a send, the qiskit check's stop (2.6.x is all the workplace has), and the home PC's paths.
