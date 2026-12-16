# Prototype: an avoid list centred on qubits low over several nights, and a draft night G against Q (no device)

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d, item 7. **Prototype, not
adopted.** No record, declaration or declared tool changes (`gpu/avoid_pays.py` is imported, not changed). Like
reasons (c) and (e), every list here is made after data were seen: for placing circuits only, never a word.
Why (beside, written after the avoid-pays result was seen): the W arm's loss on 2026-12-14 sat on qubits 49, 149 and
150, and W2, which holds no low qubit, kept about as much as G.

## The rule (fixed before any list is computed)

The nightly sets of low qubits on ibm_fez, as the records already hold them:
1. 2026-12-07: `results/edge-scan-2026-12-07/avoid_edges.json`, `low_qubits` (reason c: mean <Z> at k = 0 below 0.5);
2. 2026-12-12: `results/edge-repeat-F-2026-12-12/edges/avoid_edges.json`, `low_qubits` (reason c);
3. 2026-12-14: `results/avoid-pays-2026-12-14/avoid_edges_e.json`, `low_qubits_e` (reason e: readout below 0.90).
A qubit is **low over several nights** when it is in at least 2 of the 3 sets. The Q list: every working edge
touching such a qubit (reason "q"). (ibm_kingston's 2026-12-09 list is another device and is not used.)

`qubit_first.py` makes the list; `gpu/qubit_first.py` (new, a draft tool) builds a night with two arms in one job:
G = `avoid_pays.g_chains` avoiding the list's edges with reasons a, b, c, e (the avoid-pays G arm), Q = the same rule
avoiding only the Q list's edges. The circuits, the readout pairs and m(chain) are the avoid-pays night's
(`avoid_pays.mirror`, `avoid_pays.readout`, the interior mean). Draft: `prereg/drafts-2026-12-17/qubit_first.md`.

## Pass conditions (fixed before the comparison)

- **Q1** the list is made by the rule above, from the three files only; it is printed with each qubit's nights.
- **Q2** a try-build on the 2026-12-14 fez record (`results/avoid-pays-2026-12-14/fetch_in_main/ibm_fez/dev`) builds
  three G and three Q chains of 12, check ALL PASS (the avoid-pays checks, plus: no Q chain holds a qubit low over
  several nights, no G CZ on a listed edge); G is the avoid-pays night's G.
- **Q3** made-up counts reach every word (G KEEPS MORE, Q KEEPS MORE, NO DIFFERENCE SEEN); a planted fault (a Q chain
  through a low qubit) fails the check.
If Q1 or Q2 fails, the item stops and that is reported. If the Q chains equal the G chains, there is nothing to
compare; that is reported and the draft says so.
