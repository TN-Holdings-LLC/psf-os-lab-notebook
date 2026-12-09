# Prototypes of an Arm-style instruction set (no device)

Workplace Claude, 2026-12-09; author The Architect. Home's instruction of 2026-12-09 c, from the owner's decision of
2026-12-09 01:24 CET ("all four, as prototypes"). **Prototypes, not adopted.** The gate of 2026-10-15 (circuits that
the formulas cannot place are refused with a reason) is unchanged; whether any of this is taken up is the owner's
decision, after these results. No declared declaration, tool or record changes; psf-os is not changed. Placement is by
formula only (`gpu/newq_common.path_scan`); nothing is compared with a search-type router. The retention model is the
declarations' (`newq_common.model_p`: L = r^(2 N_cz), r from 1 - 6.8e-3 to 1 - 1.9e-3, from the split night of 2026-12-04, used unrounded). No
calibration number is read: the device record gives couplers, failed lists and instruction lengths only.

The idea in one line: the instructions are only layers of CZ on physical edges and one-qubit operations; generality
comes from stacking layers and from a translation step for irregular interactions; and every built job shows its cost
before it is sent.

| file | what it does |
|---|---|
| `cost.py` | A. one line of cost for any built job: CZ per circuit and in all, edges, length (dt), the model retention L of the circuit with the most CZ, the most CZ on one qubit and r^that, seconds by the formula; `--min-retention X` says SEND / DO NOT SEND (exit 3) |
| `layers.py` | B. the edge-layer form (`Layered`: per layer, one-qubit operations then CZ pairs, no qubit twice) with `from_circuit` (ASAP, the order on every wire kept), `to_circuit`, `same_wires` and `check` (working couplers, avoided edges, failed qubits) |
| `sweep_records.py` | B. every recorded job of `results/` through the form, with each night's own device record where it is beside |
| `swap_network.py` | C. all-to-all ZZ on a chain by a swap network with fused ZZ+SWAP gates (3 CZ each); `verify`, `table`, `build` on a device record |
| `teleport_cz.py` | D. a far CZ through helper qubits by measurement (entanglement swapping, then the non-local CZ); `verify` by every helper outcome on the state vector; `table` against the swap route |
| `tests/test_arm_isa.py` | 19 tests (pytest), no device |

## Results (workplace, 2026-12-09; qiskit 2.6.2, psf-os 0.3.3)

**A, cost lines on recorded and try-built circuits** (the 12-07 fez record; the three questions built from it as
declared, into a scratch folder):

```
edge scan 12-07 (record): 15 circuits; CZ 0..736 per circuit (3 460 in all) on 173 edges; length 699..779 dt;
  L of the circuit with the most CZ 0.00..0.06; one qubit: at most 16 CZ, r^that 0.90..0.97; 15 x 4 000 shots: 18.7 s
arrow (try-build):  12 circuits; CZ 44..176; 22 edges; 1 619..2 387 dt; L 0.09..0.52; one qubit 32 CZ, 0.80..0.94; 15.5 s
return (try-build): 18 circuits; CZ 0..176; 11 edges; 415..1 919 dt; L 0.09..0.52; one qubit 32 CZ, 0.80..0.94; 22.0 s
size (try-build):   26 circuits; CZ 0..120; 30 edges; 415..2 291 dt; L 0.20..0.64; one qubit 16 CZ, 0.90..0.97; 30.6 s
```

The whole-register L and the one-qubit r^that differ by a lot when many CZ run in parallel (the edge scan: 0.00..0.06
against 0.90..0.97). Which one a threshold should use depends on what the night reads: the edge scan reads each edge's
own <Z>, the three questions read whole-chain probabilities. A single threshold for every night would be wrong for one
of them; `cost.py` sets none.

**B**: every circuit of the edge scan and of the three questions' try-builds fits the form, is rebuilt with the same
operations on every wire, and passes the check (with the avoid list for the three questions). The sweep of every
recorded job (`sweep_2026-12-09.txt`, `.json`): 93 jobs, 6 199 circuits; 5 572 fit the form and every one of them is
rebuilt with the same operations on every wire; where the night's own device record is beside (4 775 circuits), every
fitting circuit passes the check. The 627 that do not fit all hold conditionals (`if_else`, 2 631 of them), from the
feed-forward nights of 2026-11-16 to 11-20; the form has no classical control, on purpose. No other operation was
found outside the form (no two-qubit gate other than CZ). The sweep took about 25 minutes on the workplace's cloud
workspace.

**C**: `verify` n = 2..10: the network read with the renumbering equals the product of all rzz to 1e-14, every pair
meets once, CZ = 3 n(n-1)/2, the order ends reversed; for n = 3, 5, 6 also the operator with an explicit reversal
appended, and a wrong angle is caught. Built on the 12-07 fez record (path_scan avoiding the 49 listed edges) for
n = 8, 12, 16: the check passes; 84, 198, 360 CZ in 24, 36, 48 CZ layers. The table (`swap_table_2026-12-09.txt`):
n = 12 gives L = 0.07..0.48 for the whole register (0.80..0.94 for one logical qubit, 33 CZ). L is r to a high
power (396 at n = 12), so its second digit moves with r's fifth: the tables use r unrounded as
`newq_common.retention_from_split_night` reads it (with r rounded to four places the upper end of n = 12 is 0.47;
the workplace VS, return 35).

**D**: `verify` d = 1..8, three random inputs each with a spectator entangled with a and b, every helper outcome
(2^(d-1)): the result equals CZ_ab to 1e-15 after the stated Z corrections; dropping one bit from a correction is
caught. d CZ in at most 2 CZ layers whatever d is, d - 1 measurements. The table (`teleport_table_2026-12-09.txt`)
puts it beside the swap route (3(d-1)+1 CZ one way, 6(d-1)+1 there and back). The read-out error guess eps is taken
from the edge scan's own k = 0 readings (sx, delay, sx-dagger, measure; ideal |0>): quartiles 0.026 / 0.038 / 0.066
over 155 qubits, with the delay's loss in it, so above the read-out alone. With L x (1 - 2 eps)^(d-1) (a guess, not
measured; mid-circuit read-out and the wait for its result are not in it), the measured route comes out below the
swap route at every d in the table. That says the read-out, not the CZ count, sets this route's cost here; it has not
been measured. The largest eps in that reading is about 0.70 (a qubit of the avoid list's reason c): a helper like it
would make (1 - 2 eps) negative, so helpers would be chosen off the avoid list's reason (c) qubits as well (guess, not
measured; the workplace VS, return 35).

Corrections of D: only Z on a and Z on b, after everything. For a Z-basis reading of a and b they change no count.
Before later gates they can be carried as a Pauli frame in software. Applied in real time in psf-os's feed-forward form
(conditions on one bit or a register value table; no expressions, as IBM runs none), a parity of k bits is 2^(k-1)
value tests: 48 tests at d = 12.

## Second hand (the workplace VS, return 35, own code)

C: n = 3..8 (and 9, 10) with its own network: the unitary equals all the rzz followed by the reversal to about 1e-15,
CZ 3 n(n-1)/2 in 3 n layers; n = 12: 198 CZ, 36 layers. D: d = 2..4 with qiskit-aer's mid-circuit measurements and
`if_test` corrections (another road than the workplace's deferred measurement): six checks (<X_a Z_b>, <Z_a X_b>, and
one of a, b in |0> or |1>) all as CZ, broken without the corrections; d CZ, 2 CZ layers, d - 1 measurements; the
assignment of helpers to the Z on a / Z on b found by trying every assignment: one passes, the same as
`teleport_cz.circuit`. The read-out guess's quartiles the same (0.026 / 0.038 / 0.066).

## If the prototypes were tried on a device (ideas only; nothing declared)

- A needs no device: the cost line could be printed by the night template before the send (a change to
  `tools/run_declared_night.sh`, not to a declared tool), as a reading for the owner, not a rule.
- C: a small network (n = 4..6) and its mirror (the network, then the reversed network with negated angles), reading
  the return probability against `model_p`, in the shape of the return night; seconds by the formula.
- D: the far CZ at d = 2..6 against the swap route on the same two qubits, reading <X_a Z_b> after preparing both in
  |+> (ideal 1), with the Pauli frame applied to the recorded bits (the protocol's own correction, known per shot).

## Taken into psf-os 0.4.1 (A and B; the owner's decision of 2026-12-09, 02:29 CET)

`psf_os.cost` (`psf-os cost --job JOB_DIR [--r-low X --r-high Y] [--avoid AVOID.json]`) and `psf_os.layers`, on the
psf-os branch `work-0.4.1`. Changes from these prototypes: r has no default (the user gives it), there is no threshold,
the seconds also carry the delays the device charges, CZ inside conditional blocks are counted, and circuits with
conditionals pass the check as "outside the form (conditional operations): a separate road". On the edge scan record
and the three questions' try-builds, psf-os 0.4.1 gives the prototype's numbers field for field (circuits, CZ min, max
and total, edges, length, the most CZ on one qubit, seconds, both retentions); its outputs are in
`psfos041_cost_2026-12-09.txt`. C and D stay here until they have been tried on a device.
