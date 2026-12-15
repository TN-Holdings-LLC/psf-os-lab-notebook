# Every record re-scored with psf-os 0.4.1, and with 0.3.3 beside it (workplace, 2026-12-15)

Home's instruction of 2026-12-15, item 1 (plan F: before the nights move to psf-os 0.4.1). Nothing in `results/` is
changed. Both runs on the workplace's cloud workspace, the same day, the same notebook (branch work-2026-12-15 on
home's main bfd74b4a, with the three avoid-pays entries added):

| run | Python | qiskit | psf-os | psf-verify | command | re-scores | gate rebuilds |
|---|---|---|---|---|---|---|---|
| `reproduce_psfos_041.txt` | 3.13.18 | 2.6.2 | 0.4.1 (e617126, from home's zip; the same files as the workplace's clone at e617126) | 0.1.0 | `python reproduce.py --psf-os <0.4.1> --gate-hash` | **114 of 114 SAME** | **4 of 4 GATES SAME** |
| `reproduce_psfos_033.txt` | 3.13.18 | 2.6.2 | 0.3.3 (e652257) | not used | `python reproduce.py --psf-os <0.3.3> --gate-hash` | **114 of 114 SAME** | **4 of 4 GATES SAME** |

- **DIFFERENT: none. FAILED: none.** Every entry gives the same word in both runs (the per-entry lists are identical).
- 114 = the 111 of 2026-12-14 and the three avoid-pays entries added today (`avoid-pays-2026-12-14-pre`, `-list`,
  `-pays` scored by `tools/rescore_avoid_pays.py`, the declaration's three score lines; the list's `source` field is
  put back, so it is left out of the comparison).
- What this covers: the scorers of every record and the rebuild of the four run2d results' circuits. It does not
  rebuild the other nights' circuits under 0.4.1; for the first 0.4.1 night that is the try-build in
  `notes/drafts_2026-12-15/` (the wall: the same gates under 0.4.1 and 0.3.3).
- Run time: about 9 minutes each (the two ran side by side).
