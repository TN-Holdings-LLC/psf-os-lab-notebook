# DRAFT (not declared): the detection night (form B), 2026-12-21

Workplace Claude, 2026-12-21; author The Architect. Home's instruction of 2026-12-21, item 1; the owner's choice of
form B (2026-12-18). Tool: `gpu/detect_night.py`. Pre-check and its pass conditions: `notes/drafts_2026-12-21/`.
Points marked [OWNER] are open.

## 1. Question

When a fault with a known place is put on the device, do the tools this notebook already uses flag that place, how
often do they flag places where nothing was put, and does the flag land on the right place? Each number is written
beside "doing nothing": running the circuits without these checks flags no site, so its detection rate is 0 and its
false-alarm rate is 0.

What this night is and is not:

- It measures the sensitivity and the false alarms of three existing rules on the real device's noise, with an
  answer key fixed before the job (the plan file).
- The faults are planted. The night does not show that real faults are missed by any other flow, and it does not
  compare quality with any other tool. The standard transpile-and-run flow chooses a layout from numbers reported by
  the provider and does not by itself run per-site checks at job time; on this night's plants it flags nothing (0 and
  0). That sentence describes what the flow does; it is not a measurement of it.
- No calibration number is read, here or in the pre-check.

## 2. How this differs from 2026-12-14's planted faults

`notes/drafts_2026-12-14/plant14.py` changed stored circuits and counts on disk to see that the build checks of the
avoid-pays draft stop on them: a check of the tools, with no device. Here the plants are circuits that run on the
device, and what is read is whether the device's counts, through the tools' rules, point at the planted places.

## 3. The job (one job, 34 circuits)

Two arms in one job, the same circuits apart from the plants: arm C (clean) and arm P (planted).

- Scan part (15 circuits per arm): `gpu/edge_scan.py`'s circuits, k = 0, 4, 16, spacing 1, every working edge once
  per k (173 edges on fez's record of 2026-12-20). Arm C is `edge_scan.circuit` itself (the check compares them).
- Readout part (2 circuits per arm): `gpu/readout_pre.py`'s readout0 and readout1 on every working qubit, with one
  delay of the same length on every qubit, placed while the qubit is in |0> (so both arms are equally long).

Plants, sites chosen by `random.Random(20261221)` from the device record's working edges and qubits [OWNER: seed,
counts, strengths]:

| kind | sites | what is planted in arm P | ideal operation | rule that reads it |
|---|---|---|---|---|
| coupler | 12 edges, no two sharing a qubit | each scan CZ of the edge played 2r + 1 = 3 times (barriers between) | unchanged (CZ^3 = CZ) | `tools/avoid_edges.py` reasons a (NEGATIVE AT K) or b (top quarter by d) |
| rotation | 12 qubits | rx(0.8) just before readout0's measurement | P(1) = sin^2(0.4) = 0.152 | rule e, share P(0 \| \|0>) below 0.90 |
| delay | 12 other qubits | readout1's delay of 10 000 dt (40 us) moved from before the x to after it | unchanged | rule e, share P(1 \| \|1>) below 0.90 |

Shots 4 000 [OWNER]. Seconds: formula 2.6 + 2.69e-4 x 34 x 4 000 = 39.2 s, with the delays' term 40.0 s, with
fez's 2 s margin 42.0 s (psf-os model 41.7 s). Inside the open plan's 10 min a month. At 2 000 shots: about 21 s
plus the margin (the false alarms of reason b, which ranks edges, would grow; see 6).

The run script exports `OPENBLAS_CORETYPE=Haswell`, checks the kernel and stops on any other, as every run script
since 2026-12-18.

## 4. Reading (written before any data)

Per kind, each arm is scored by its tool unchanged (edge scan score, avoid_edges with drop-top 0.25, readout_pre
score at 0.90). A site's flag in arm C is the device's own flag. Only new flags (in P, not in C) are read:

- eligible planted sites: planted sites not flagged in C; eligible unplanted sites: the other sites not flagged in C;
- detection rate = eligible planted sites flagged in P / eligible planted sites;
- false-alarm rate = eligible unplanted sites flagged in P / eligible unplanted sites;
- location-hit rate = new flags on planted sites / all new flags (for the readout kinds the flag must be on the
  planted qubit and on the planted share; for the coupler kind on the planted edge, not on an edge beside it).

SE over sites, each site one unit (its 0/1 flag carries the shot noise and the site-to-site spread):
SE = sqrt(p(1 - p) / n) with p = (x + 0.5) / (n + 1), so that 0 of n and n of n keep a non-zero SE. This form is
fixed now (the lesson of 2026-12-20: an SE from shots alone is too small when sites differ).

Words, 2 SE:

- DN-1, per kind: FLAGS PLANTED SITES when detection rate - false-alarm rate > 2 SE (the two SEs in quadrature);
  otherwise NOT SHOWN.
- DN-2, per kind: FALSE ALARMS SEEN when the false-alarm rate > 2 SE; otherwise NO FALSE ALARM SEEN.
- DN-3, per kind: LANDS ON PLANTED SITES when location-hit rate - 2 SE > 0.5 [OWNER: 0.5]; otherwise LOCATION NOT
  SHOWN; NO NEW FLAG when there is no new flag.

Beside, no word: each rate's numbers (x of n), the clean arm's own flags per kind and how many planted sites they
include, and the coupler false alarms on edges next to a planted edge.

## 5. Predictions [OWNER]

Proposed, each 推測 (not measured) and to be fixed or dropped by the owner before the night:

- DN-1: FLAGS PLANTED SITES for all three kinds.
- DN-2: NO FALSE ALARM SEEN for the rotation and delay kinds; no prediction for the coupler kind (reason b ranks
  edges, and an edge near the cut can change sides between the arms by shot noise alone).
- DN-3: no prediction.

## 6. Pre-check (made-up counts, never a result)

`notes/drafts_2026-12-21/sim_detect.py`: this desk's own simple noise model (invented relaxation, readout, gate and
CZ errors, written in the file; no device number, no fake backend), three noise seeds, three scenarios. Pass
conditions were committed before any run (`notes/drafts_2026-12-21/README.md`, P1 to P6); all passed. The 9 score
files are in `notes/drafts_2026-12-21/sim/`.

| scenario | coupler | rotation | delay |
|---|---|---|---|
| default | FLAGS 3 of 3 (detection 0.62 to 0.80); false alarm 0 to 4 of ~120; LANDS 1 of 3 | FLAGS 3 of 3 (12 of 12); no false alarm; LANDS 3 of 3 | FLAGS 3 of 3; no false alarm; LANDS 3 of 3 |
| zero (strength 0) | NOT SHOWN 3 of 3; FALSE ALARMS SEEN 2 of 3 (6 of ~120) | NOT SHOWN 3 of 3; NO NEW FLAG | NOT SHOWN 3 of 3; NO NEW FLAG |
| drift (readout worse in arm P for a fifth of the qubits) | FLAGS 3 of 3 | FLAGS 3 of 3; FALSE ALARMS SEEN 3 of 3 | FLAGS 3 of 3; FALSE ALARMS SEEN 3 of 3 |

What the pre-check shows about the draft (inside the made-up model only): the readout kinds separate cleanly; the
coupler kind's false alarms come from reason b's ranking, up to about 5 % of unplanted edges even with nothing
planted, and they pull its location-hit rate to about 0.67. Neither is tuned here; both are for the owner.

## 7. Open points [OWNER]

1. Device and day (fez as the recent nights?), and whether this night comes before or after the echo night.
2. Plant counts (12, 12, 12), strengths (r = 1, rx 0.8, 40 us), seed.
3. Shots: 4 000 (42 s with margin) or 2 000 (about 23 s).
4. The location threshold 0.5 of DN-3.
5. The predictions of 5.
6. Whether reason a alone (no ranking) should be read beside reason b for the coupler kind, as a number without a
   word, to show the ranking's share of the false alarms.
