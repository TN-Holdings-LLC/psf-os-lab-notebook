## Placement of the demon part (the rule of `notes/drafts_2026-12-22g/README.md`, committed before it was run)

On the first fetch's device record:

1. List every ordered triple (B, A, C) of three different qubits with A coupled to B and to C by working couplers, and
   none of the three a failed qubit.
2. Drop a triple when
   - any of its qubits is on the low list of the 2026-12-21 readout job (`results/echo-night-2026-12-21/pre/readout.json`,
     smaller share below 0.90: 1, 65, 83, 102, 113, 148), or was not measured by that job;
   - B-A or A-C is on the avoid list of 2026-12-12 (`results/edge-repeat-F-2026-12-12/edges/avoid_edges.json`) or of
     2026-12-18 (`results/avoid-pays-2026-12-18/avoid_edges_e.json`), whatever the reason (59 edges together);
   - any of its qubits is a qubit of the qubit-90 part (its chain; that part is built first).
3. Take the first triple left in the order of (B, A, C) as numbers.

