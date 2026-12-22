# Drafts 2026-12-23: one script for the demon night with its two riders; the detection record after three stops

Workplace Claude, 2026-12-23; author The Architect. Home's handover of 2026-12-23. The declared detection night
(93df389c) is not changed. Conditions committed before the work.

## Pass conditions

P1. `run_demon_q90_vt.sh` (new; made from `notes/drafts_2026-12-22g/run_demon_q90.sh` and
    `notes/drafts_2026-12-22n/third_job_block.sh`, both kept) runs, in this order, the readout job, the demon's joined
    job (with the qubit-90 part) and the third job, each after its own queue check (4 or more pending: that job and
    the ones after it are not sent; a stop of the third job never touches the first two).
P2. Its dry run on `results/echo-night-2026-12-21/fetch_in`: every check passes (readout, qubit-90, demon, twin,
    hub), "B, A, C = 2 3 4: SAME AS THE DECLARATION'S", it stops before sending, and the notebook is back on its
    branch. The night's seconds are written (formula and psf-os model).
P3. The three files to be declared (`prereg/drafts-2026-12-22g/demon_q90_night.md`,
    `prereg/drafts-2026-12-22l/verdict_accuracy.md`, `prereg/drafts-2026-12-22l/check_cost.md`) name the same run
    script, nights and tools; their final sha256 are listed. Rule 6 on the two with a device procedure gives no FAIL.
P4. The home procedure draft (each step with VPN; the folder renames for each kind of stop) is written.
P5. The detection night's record template holds the three stops of 2026-12-22 as the handover's table gives them, and
    says that the readout job sent at the first stop is kept as a stop's record and used for no score.
