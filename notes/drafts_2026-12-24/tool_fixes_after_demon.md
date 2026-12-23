# Tools to fix after the demon night: the list and the proposed changes (draft; nothing applied)

Workplace Claude, 2026-12-24; author The Architect. Home's handover of 2026-12-24, item 3. As decided, each tool is
fixed after the demon night, one at a time, each with a check that no other output changes by a single byte. Nothing
below is applied today.

| # | tool | change | the byte-for-byte check before it goes in |
|---|---|---|---|
| 1 | `gpu/hyp_common.py` | couplers undirected: `working_pairs(dev)` in `chain_of`, `chain_avoiding`, `common_checks` (`notes/drafts_2026-12-23/hyp_common_undirected.patch`) | done on 2026-12-23 on the 12-21 record: echo, wall, demon (both placements), qubit-90 builds the same bytes; to be repeated on the newest record when it goes in |
| 2 | `gpu/edge_scan.py` (score) | rank by the unrounded d; keep `d_raw` and `se_raw` in each row beside the rounded `d` and `se`; state the tie rule (equal unrounded d: the edge with the smaller (a, b) first, as `tools/avoid_edges.py` already orders) | rescoring every committed edge-scan record must give the same rounded rows in the same order; the new fields are an addition, so `score.json` changes: see the note below |
| 3 | `tools/avoid_edges.py` | read `d_raw` when the rows hold it, else `d` (the records before the change) | the avoid lists of 12-07, 12-09, 12-12, 12-14, 12-18 rebuilt the same bytes from their scans |
| 4 | the night tools that build circuits (`gpu/hyp_common.py` `write_records`, psf-os user2d builds through `gpu/ffxx91.py`) | keep the logical circuit (before `to_device`) as `runs/<name>_logical.qpy`, with its sha256 in the run record | all compiled `.qpy`, `answers.json` and `check.json` the same bytes; only new files are added |
| 5 | the VS's own compare code (not a notebook tool) | count entries and accept None (missing values) | for the VS to do; listed so the two sides agree |

## Note on 2 and 3 (why a byte check alone does not fit)

Adding `d_raw` changes `score.json` of every edge scan rescored after the change, so the `reproduce.py` entries of
the past scans (12-07, 12-09, 12-12, and the detection night's two arms) would read DIFFERENT. Two ways, for the owner:
- (a) write the unrounded values into a new file (`score_raw.json`) and leave `score.json` exactly as it is; the
  ranking reads `score_raw.json` where it exists. Then every past entry stays SAME, and the byte check holds.
- (b) change `score.json` and pin the past entries to the tool's old revision (`reproduce.py` entries take a revision
  as their fifth field).

Proposed: (a), since it keeps every record's rescoring as it is.

## Note on 1: the other tools that ask psf-os the same way

`gpu/edge_scan.py` (line 47, used by the detection night), `gpu/split1014.py`, `gpu/avoid_pays.py`,
`gpu/newq_common.py`, `gpu/twirl_arrow.py`, `gpu/twirl_arrow2.py`, `gpu/weekend_shared_night.py`. On psf-os's records
(couplers and failed couplers as sorted pairs) nothing changes; a change to each would carry its own byte check.

## [OWNER]

1. The order of the fixes (proposed: 1, then 2 with 3 by way (a), then 4).
2. Way (a) or (b) for the unrounded values.
