# Does a qubit lose more in a larger register, at the same depth? (question 2), declared 2026-12-07

Drafted by the workplace on 2026-12-07 (home's instruction g; `prereg/drafts-2026-12-07g/size_night.md`) and declared by home on 2026-12-07 with the
owner's choices (2026-12-07 13:01 CET: the four points; 13:04 CET: chains may bend, the same avoided edges for the
three questions). The bet: MORE LOSS AT LARGER n, the blocks like n = 4 (owner 13:01 CET). Tool: `gpu/size_night.py` with `gpu/newq_common.py` (path_scan, avoided_check and bad_edges_from's
record of the dropped edges added at declaration; the draft's chain_scan kept). psf-os 0.3.3 (e652257). Device:
ibm_fez; ibm_kingston only by a second declaration, after the three questions have run on ibm_fez (owner 13:01 CET).
Planned order of the nights: question 3 (arrow), question 1 (return), question 2 (size), one per night.

## Circuits

A mirror on a chain of n qubits: 2 symmetric Trotter steps of the transverse-field Ising chain (J = h = 0.25), then the
same steps written backwards with negated angles; noise-free every qubit returns to |0>. An interior qubit (two
neighbours on the chain) takes the same gates at every n (16 CZ), so its own return is compared across n; the two end
qubits are left out of the word.

- n = 4, 8, 12, 16 (owner 13:01 CET: 16 since it builds on the 2026-12-07 record), each on two arrangements A and B.
  In each arrangement the smaller n are the first n qubits of the n = 16 chain (the same place).
- **Blocks control:** the n = 16 chain of each arrangement also run cut into blocks of 4 (the bonds between blocks left
  out): as many qubits driven at once as at n = 16, each connected system as large as at n = 4.
- The readout pair of each chain (|0...0> and |1...1>) in the same job.
- 26 circuits x 4 000 shots: 2.6 + 0.000269 x 26 x 4 000 = 30.6 s (with the delays' term 30.6 s; psf-os model 32.0 s).

**Placement (the owner's decisions of 2026-12-07, 13:01 and 13:04 CET).** The edges avoided are those of the edge scan
of 2026-12-07 (`results/edge-scan-2026-12-07/edges/score.json`): NEGATIVE AT K (27-28, 63-64, 102-103) and the top
quarter by d (`--drop-top 0.25`; 43 edges in all, the three NEGATIVE AT K among them). A chain may bend: it is a simple
path of working qubits on working couplers that avoids those edges (`newq_common.path_scan`, a depth-first search in
a fixed order: A from the bottom of the qubit numbers, B from the top, B sharing no qubit with A). The same device
record and the same score always give the same path; the night's own device record decides which qubits work. The
qubits seen beside the edge scan's words (57, 82, 20, 49, 149 below 0.5 at k = 0; 83 on 82-83) are not a rule here:
the run script prints which of them, if any, are on a chain, and the owner reads the chains before the job is sent
(no data is seen then). `check` adds one item: no CZ on an avoided edge. On the 2026-12-07 record: A = 50-51-52-53-54-55-59-75-74-73-79-93-92-91-90-89, B =
155-139-135-134-133-119-113-112-111-110-109-118-129-130-131-138; none of the qubits seen beside.

## What each side says, as numbers (written before the data)

- **Existing theory (independent noise per gate).** An interior qubit's return does not depend on n: SAME PER QUBIT
  at every n, in both arrangements and in the blocks. The model's value: (1 + r^16) / 2 = 0.949 to 0.985 at every n
  (r = 0.9932 to 0.9981 from the split night), readout not included. Existing theory with crosstalk between
  neighbours driven at once would give MORE LOSS AT LARGER n, and the same in the blocks.
- **New idea ("size itself matters").** MORE LOSS AT LARGER n in the whole chains, and not in the blocks.

## Predictions

**S-1 (the owner's bet): at n = 16, MORE LOSS AT LARGER n in both arrangements, and SAME PER QUBIT for the blocks
circuit in both arrangements.** It holds when the four words come out so; it fails otherwise. No prediction at n = 8
and 12 (their words are read and shown).

## The reading (fixed before the data; binomial SEs, 2 SE)

- Per arrangement and n > 4: m(n) = the mean over the interior qubits of P(the qubit reads 0); Delta = m(n) - m(4);
  **SAME PER QUBIT** when |Delta| <= 2 SE; **MORE LOSS AT LARGER n** when Delta < -2 SE; **LESS LOSS AT LARGER n** when
  Delta > 2 SE. The SE adds the interior qubits' binomial SEs in quadrature (their correlation is not counted).
- The same word for the blocks circuit (interior = two neighbours inside its block) against n = 4.
- Beside, no word: C = P(all read 0) - the product of the qubits' own P (the correlated part); the readout pair's
  interior mean; the end qubits.

## Device procedure

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/size_night.py build OUT/fetch_in/$DEV/dev OUT/size --edges results/edge-scan-2026-12-07/edges/score.json --drop-top 0.25 --shots 4000
python gpu/size_night.py check OUT/size OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/size/job ; python -m psf_os collect --job OUT/size/job --wait-min 20
python gpu/size_night.py score OUT/size
```

No run when ibm_fez shows 4 or more pending jobs at the fetch (at most 3: run), as on the split night. Try-builds,
planted faults, dry runs of score on made-up counts and rule 6: `notes/newq_decl_2026-12-07/`.

## Limits

- The interior SE ignores correlations between qubits; C is shown beside for that reason.
- Chains only; a lattice's interior qubits take more gates and are not asked here.
- The blocks separate "driven at once" from "one connected system" only as far as crosstalk acts within a block's
  reach (guess, not measured).
- The smaller n sit at the start of the n = 16 path; the n = 4 reference is one place, not an average over places.
