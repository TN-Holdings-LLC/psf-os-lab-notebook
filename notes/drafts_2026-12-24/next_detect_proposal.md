# The next detection night: readings proposed after the first night's data (a proposal, not a draft to declare)

Workplace Claude, 2026-12-24; author The Architect. Home's handover of 2026-12-24, item 2, from the home VS's note of
2026-12-23 ("VSのメモ_見つける晩の後"). **These ideas were formed after the first detection night's data were seen**;
the first night's words (`results/detect-night-2026-12-22/README.md`) are not changed by anything here. The owner has
not decided yet, so this stays a proposal: no declaration draft, no tool change, no build.

## 1. Couplers: read each edge against itself, not by rank

- **What went wrong with the rank (as the VS reads it):** reason b takes a fixed number of edges per arm (the top
  quarter, 43 of 173). 5 of the 12 planted edges were already in arm C's top quarter, so they left the count (7 were
  left). A fixed number also means a planted edge that rises pushes another edge out, so "no false alarm" partly
  follows from the design. Planted 110-111 rose from d 0.0005 to 0.146 and still fell at the line (44th, tied).
- **Proposed reading:** per edge, z_e = (d_P - d_C) / sqrt(SE_P^2 + SE_C^2) from the two arms' scans (k = 0 against
  k = 16, as now). **FLAGGED** when z_e > 3; no rank, no fixed number.
- **The line, 3 SE:** the VS counted, after the data, unplanted edges above 2 SE at 12 of 161 (7 %), more than chance
  alone gives (about 2 %); a drift between arms is a guess (not measured). 3 SE is proposed for that reason.
  [OWNER]: 3 SE, or a line set by the made-up drift test below.
- **Beside, no word:** planted 39-53 went the other way (-4.1 SE); qubit 53 read 0.926 on the small readout job. Why
  is not known.

## 2. The two readout kinds: two or three strengths

- Rotation (rx before measurement): now one strength, rx(0.8) (ideal P(1) 0.152). Proposed: rx(0.4), rx(0.8), rx(1.2)
  (ideal P(1) 0.039, 0.152, 0.318), sites split evenly among them.
- Delay (a wait after x): now 10 000 dt. Proposed: 5 000, 10 000, 20 000 dt.
- With strengths, the night gives a detection curve (where a weak fault is missed), not one point. The words would be
  given per strength. [OWNER]: how many sites per strength (the count of sites per kind stays 12 only if 4 per
  strength).
- The VS also proposes reading these kinds by the arms' difference over its SE (as for couplers) rather than a fixed
  0.90 line; qubit 83 (0.896 on the readout job before the night) was the one delay false alarm. A guess, not
  measured.

## 3. Checks before the night, on made-up numbers only (as section 6 of the 2026-12-21 declaration)

- Made-up arms with no planted fault (strength 0): the new readings must give about the false-alarm rate their line
  promises (3 SE: about 0.1 % per edge one-sided).
- Made-up arms with a drift between them (a shift of every edge's d by a set amount, and a slope across the chip): how
  many unplanted edges cross 3 SE, as a function of the drift.
- Made-up planted faults at each strength: the share found, as a function of strength.
- These numbers are made up (never a result) and set the line and the strengths before the night.

## 4. Two record changes the VS asks for (they belong to item 3, the tool list)

- Rank by the unrounded d, and keep it in the record.
- Keep the logical circuits (angles and gate order) next to the compiled ones.

## [OWNER]

1. Whether to draft the next declaration with these readings.
2. The coupler line (3 SE, or set by the drift test).
3. The strengths and the sites per strength.
