# Drafts for 2026-12-17 (workplace, 2026-12-16; author The Architect)

Home's instruction of 2026-12-16d, item 4-2: the twirl night's declaration draft `prereg/drafts-2026-12-17/twirl_arrow.md`
and its tool `gpu/twirl_arrow.py` (new; `gpu/arrow_night.py` unchanged). Nothing is sent from the workplace.

| file | what it is |
|---|---|
| `try_build.txt` | (2026-12-17 d, K = 16 x 500 shots, the arrow night's chains) build and check on the 2026-12-14 fez record: 128 circuits x 500 shots, 19.8 s by the formula (model 24.9 s); 128 / 128 PASS; the twirled circuits are 72 dt shorter; beside: the 2026-12-14 list names bonds 113-114 and 113-119 (reason e) on B |
| `fake_scores.txt` | made-up counts (never a result) reaching every word: SHRINKS TO NEAR 0, SHRINKS NOT TO 0, DOES NOT SHRINK, NOT READ |
| `planted_fault.txt` | the image after the CZ made wrong on purpose: the check fails every twirled circuit (ideal return and same operation), 8 of 16 PASS |
| `run_twirl_arrow.sh` | the twirl run script draft, form B since 2026-12-17 b (readout job first, second fetch, no main job unless the readout job was collected) |
| `dry_run_script.txt` | the twirl run script run dry on the 2026-12-14 fez fetch_in (both jobs built and checked, stops before sending) |
| `procedure_dry_twirl.txt` | rule 6 (2026-12-17 b, form B): the twirl draft's device procedure word for word on the 2026-12-14 fetch_in |
| `try_build_qubit_first.txt` | (2026-12-17) the G and Q main job on the 2026-12-14 first fetch's record: 18 / 18 PASS, 22.0 s |
| `procedure_dry_qubit_first.txt` | rule 6 (2026-12-17) for the G and Q draft in form B: PASS 7, FAIL 0, SKIPPED 6 (no --put needed; why in its first line) |
| `run_qubit_first.sh` | the G and Q run script draft, in the form of the wall's B (readout job first, second fetch, no main job unless the readout job was collected) |
| `dry_run_qubit_first.txt` | that script run dry (both jobs built and checked, stops before sending) |
