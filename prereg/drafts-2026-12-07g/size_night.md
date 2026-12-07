# DRAFT (not declared): does a qubit lose more in a larger register, at the same depth? (question 2)

Workplace Claude, 2026-12-07; author The Architect. Home's instruction g of 2026-12-07 (the owner's decision at
14:53). **Not declared**; the choices marked [OWNER] are open. Tool: the new `gpu/size_night.py` with
`gpu/newq_common.py`; no declared tool is changed. psf-os 0.3.3.

## Circuits

A mirror on a chain of n qubits: 2 symmetric Trotter steps of the transverse-field Ising chain (J = h = 0.25), then the
same steps written backwards with negated angles (`newq_common.tfim_u_dagger`); noise-free every qubit returns to |0>.
An interior qubit (two neighbours) takes the same gates at every n (16 CZ), so its own return is compared across n;
the two end qubits (8 CZ) are left out of the word.

- n = 4, 8, 12, 16 [OWNER], each on two arrangements: the chain scanned from the bottom of the qubit numbers (A; fez
  0..n-1) and from the top (B; fez 140..155 for n = 16).
- **Blocks control:** the n = 16 chain of each arrangement also run cut into blocks of 4 (the bonds between blocks left
  out). As many qubits are driven at once as at n = 16, but each connected system is as large as at n = 4. A loss
  that follows the register's size (more qubits driven at once, crosstalk) shows in the blocks too; one that follows
  the size of one connected system does not.
- The readout pair of each chain (|0...0> and |1...1> prepared and measured at once) in the same job.
- **Placement from tonight's edge scan:** `--edges` takes the edge scan's `score.json`; edges NEGATIVE AT K and the
  top quarter by d are avoided [OWNER: the share]. Arrangement B shares no qubit with A. Filled after tonight's scan;
  the try-builds below use none. On a made-up scan (edge_scan's fake on the fez record; 43 edges dropped) no second
  16-qubit chain was left: the build stops there, and with n = 4, 8, 12 it builds (20 circuits, 24.1 s). [OWNER]: the
  largest n after tonight's scan.
- 26 circuits x 4 000 shots [OWNER]: 2.6 + 0.000269 x 26 x 4 000 = 30.6 s (with the delays' term 30.6 s; psf-os model
  32.0 s). The same count on the 2026-11-23 ibm_kingston record (A 0.., B 80..); two devices [OWNER].

## What each side says, as numbers (written before the data)

- **Existing theory (independent noise per gate).** An interior qubit's return does not depend on n: SAME PER QUBIT
  at every n, in both arrangements and in the blocks. The model's value: (1 + r^16) / 2 = 0.949 to 0.985 at every n
  (r = 0.9932 to 0.9981 from the split night, as in question 1), readout not included. Existing theory with
  crosstalk between neighbours driven at once would give MORE LOSS AT LARGER n, and the same in the blocks.
- **New idea ("size itself matters").** MORE LOSS AT LARGER n in the whole chains, and not in the blocks.
- [OWNER] Which way to bet, written before the data: SAME PER QUBIT, or MORE LOSS AT LARGER n with the blocks like n = 4.

## The reading (fixed before the data; binomial SEs, 2 SE)

- Per arrangement and n > 4: m(n) = the mean over the interior qubits of P(the qubit reads 0); Delta = m(n) - m(4);
  **SAME PER QUBIT** when |Delta| <= 2 SE; **MORE LOSS AT LARGER n** when Delta < -2 SE; **LESS LOSS AT LARGER n** when
  Delta > 2 SE. The SE adds the interior qubits' binomial SEs in quadrature (their correlation is not counted).
- The same word for the blocks circuit (interior = two neighbours inside its block) against n = 4.
- Beside, no word: C = P(all read 0) - the product of the qubits' own P (the correlated part); the readout pair's
  interior mean; the end qubits.

## Pre-run check, dry runs (`notes/drafts_2026-12-07g/try_build.txt`)

Gates, CZ count, time grid, only the chain's qubits and working couplers, noise-free ideal outcome with probability 1:
26 of 26 PASS on the fez record. Planted faults each FAIL: a CZ removed (count, ideal), an extra x (ideal), gates on a
qubit off the chain (qubits, ideal). Made-up counts without extra loss: SAME PER QUBIT everywhere; with 0.004 per added
qubit of the register: MORE LOSS AT LARGER n everywhere, the blocks included (that made-up loss follows the register).

## Device procedure (draft; rule 6 run on the 2026-12-04 fez record)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/size_night.py build OUT/fetch_in/$DEV/dev OUT/size
python gpu/size_night.py check OUT/size OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/size/job ; python -m psf_os collect --job OUT/size/job --wait-min 20
python gpu/size_night.py score OUT/size
```
(With tonight's scan: `--edges RESULTS_EDGE_SCAN/edges/score.json` on the build line.)

## Limits

- The interior SE ignores correlations between qubits; C is shown beside for that reason.
- Chains only (consecutive qubit numbers); a lattice's interior qubits take more gates and are not asked here.
- The blocks separate "driven at once" from "one connected system" only as far as crosstalk acts within a block's
  reach (guess, not measured).
