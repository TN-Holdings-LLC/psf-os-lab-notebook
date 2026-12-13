# Does a qubit lose more in a larger register, at the same depth? (question 2), ibm_fez, 2026-12-11: 26 circuits in one job

Declaration: `prereg/size_night_2026-12-07.md` (declared in 161f419c). Run script: home's `run_newq_night.sh size`
(the declaration's device procedure); log: `run_log.txt`; words: `score.txt` and `size/score.json`.

- Fetch 12:01:48 CET: pending ibm_marrakesh 0, **ibm_fez 3**, ibm_kingston 0 (`queue.txt`; at most 3: run).
- Build: A = 50-51-52-53-54-55-59-75-74-73-79-93-92-91-90-89, B = 155-139-135-134-133-119-113-112-111-110-109-118-129-130-131-138,
  the same as the declaration's try-build on the 2026-12-07 record (43 avoided edges); none of the qubits seen beside
  the edge scan (`watch.txt`); n = 4, 8, 12, 16, the blocks of 4 and the readout pairs; check 26 of 26 PASS. The owner
  read the chains and sent.
- Job dcdtgi5orb1c738t1pr0 on ibm_fez, created 12:02:32 CET, finished 12:03:07 CET; 26 circuits x 4 000 shots.
  **Charged 29 s** (`size/job/raw_counts.json`, metrics; formula 30.6 s; psf-os model 32.0 s).
- psf-os 0.3.3 (e652257), qiskit 2.5.2, qiskit-ibm-runtime 0.49.0 (`versions.txt`). Home reran `size_night.py score`
  on a copy of `size/`: the same `score.json` and `score.txt`, byte for byte. The `.qpy` files under `size/runs/` are
  stored gzipped (`gzip -n`), as on the return night; `size/job/circuits.qpy` as sent.

## The words (declared; binomial SEs, 2 SE)

| | A: interior mean | A: Delta vs n = 4 | A: word | B: interior mean | B: Delta vs n = 4 | B: word |
|---|---|---|---|---|---|---|
| n = 4 | 0.9420 (0.0026) | reference | | 0.9607 (0.0022) | reference | |
| n = 8 | 0.9265 | -0.0155 (0.0031) | MORE LOSS AT LARGER n | 0.9192 | -0.0416 (0.0028) | MORE LOSS AT LARGER n |
| n = 12 | 0.9167 | -0.0253 (0.0029) | MORE LOSS AT LARGER n | 0.9138 | -0.0470 (0.0026) | MORE LOSS AT LARGER n |
| n = 16 | 0.8744 | -0.0676 (0.0029) | MORE LOSS AT LARGER n | 0.8941 | -0.0666 (0.0025) | MORE LOSS AT LARGER n |
| n = 16 in blocks of 4 | 0.8840 | -0.0580 (0.0031) | MORE LOSS AT LARGER n | 0.9391 | -0.0216 (0.0025) | MORE LOSS AT LARGER n |

**S-1 (at n = 16, MORE LOSS AT LARGER n in both arrangements, and SAME PER QUBIT for the blocks in both): fails.** The two
whole chains read MORE LOSS AT LARGER n as the bet said; the blocks read MORE LOSS AT LARGER n in both arrangements, not
SAME PER QUBIT. By the declaration's table, these four words are what "existing theory with crosstalk between
neighbours driven at once" said.

## Beside (no word; the declared beside items, then items read after the data)

Declared beside items: the correlated part C is positive everywhere (+0.011 to +0.054; the qubits fail together a
little more than independently). The readout pair's interior mean is 0.96 to 0.98 everywhere except A at n = 16 (|0>:
0.947) and A's blocks (|0>: 0.919), which come from one qubit (next item). End qubits: `size/score.json`.

Read after the data (not declared; they change no word):

- **Qubit 90 (A, chain position 14) read about half 0 and half 1 that night**, also with nothing done to it: P(0) = 0.529
  in A's n = 16 readout circuit, 0.503 in the n = 16 mirror, 0.515 in the blocks (P(1) = 0.913 when prepared in 1). The
  night's device record counted it as working (the declaration lets that record decide). It sits inside A at n = 16
  and inside A's last block, so it pulls down both A words at n = 16. Without it (not declared): A n = 16 interior
  0.9029, Delta -0.0391 (0.0029); A blocks 0.9367, Delta -0.0053 (0.0030).
- **The declared mean is over different qubits at different n.** The interior of n = 4 is chain positions 1-2; the
  interior of n = 16 is positions 1-14; the blocks' interior is positions 1, 2, 5, 6, 9, 10, 13, 14. So each Delta mixes
  "larger n" with "other qubits, of other quality" (B's blocks contain 113 and 131, weaker qubits: 0.850 and 0.901 in the
  blocks; their own readout of |0> 0.925 and 0.924). The declaration's sentence "an interior qubit takes the same gates
  at every n, so its own return is compared across n" holds per qubit, not for the mean as written.
- **The same qubits, followed across n** (positions 1-2, the n = 4 interior), Delta against n = 4:

  | | n = 8 | n = 12 | n = 16 | blocks |
  |---|---|---|---|---|
  | A | -0.0072 (0.0038) | -0.0080 (0.0038) | -0.0135 (0.0039) | -0.0082 (0.0038) |
  | B | -0.0119 (0.0033) | -0.0363 (0.0037) | -0.0653 (0.0040) | -0.0026 (0.0031) |

  On the eight block-interior qubits, the whole n = 16 chain minus the blocks: A -0.0174 (0.0024) (without qubit 90
  -0.0182 (0.0022)); B -0.0698 (0.0023). The same qubit with the same gates returns less when its chain is one long
  connected system than when the chain is cut into blocks of 4: strongly in B, weakly in A.

- **Home model check (after the data):** `notes/size_night_2026-12-11/model_check_spread.py` and `_out.txt`. The
  declared circuits on a straight chain, depolarizing error after every gate (cz 1 % or 0.5 %), no crosstalk, no readout
  error; errors on the neighbours may spread through the mirror. The same qubits (positions 1-2) from n = 4 to n = 16:
  -0.006 at cz 1 % (-0.002 at 0.5 %), and flat from n = 8 on; the block interiors, whole minus blocks: -0.005 (-0.003).
  So independent errors spreading in the mirror give a small loss that stops growing by n = 8. B's same qubits lose
  -0.065 and still grow from n = 12 to n = 16; B's whole minus blocks is -0.070, about fifteen times the model; A's is
  -0.018, three to four times. What makes the rest (crosstalk, coherent errors adding up along a connected chain, or
  something tied to the size of the connected system) this night cannot tell (guess, not measured). Since the blocks
  drive as many qubits at once as the whole chain, crosstalk between qubits driven at once alone would have shown in
  the blocks too; on B's same qubits it did not (blocks -0.0026 (0.0031)). This reading was made after the data, on a
  quantity the declaration did not name; to make it a word it needs its own declaration (the same qubits followed
  across n, more than one place).

## Second hand

Home's VS, 2026-12-11, with its own code (`second_hand/size_second_hand.py`, standard library only; no tool of this
notebook): the ten items' interior means, SEs, ends, C, P(all 0), readout means, Deltas and words agree with
`size/score.json` (no difference; largest numerical difference 2e-19); S-1 fails by its numbers too. Its beside items
agree with home's: qubit 90 P(0) 0.529 in the readout circuit, 0.503 in the mirror, 0.516 in the blocks; positions 1-2
across n; the block interiors, whole minus blocks, one by one: in B all eight lower in the whole chain (beyond 2 SE;
the largest, qubit 113, -0.159 (0.009)); in A four clearly lower (59, 73, 79, 91). Its guess (not measured): in B the
loss comes from being connected, or from the quality of the edges between the blocks. `second_hand/report_ja.md`,
`SHA256SUMS`.

## Reproduce

Added 2026-12-14 at the workplace (home's instruction of 2026-12-14, item 2); nothing above is changed.

- **Re-score from the raw counts.** From the notebook's root, with psf-os 0.3.3 on the path:
  `python reproduce.py size-night-2026-12-11`. It copies `size/` to a temporary folder, runs the declared
  `gpu/size_night.py score` on the copy (the run script's line) and compares the new `size/score.json` with this one.
  By hand: copy `size/`, delete the copy's `score.json` and `score.txt`, run `python gpu/size_night.py score COPY/size`,
  compare.
- **Versions.** The night: `versions.txt` and psf-os 0.3.3 (e652257). The re-score of 2026-12-14 (workplace cloud workspace: Python 3.13.18, qiskit 2.6.2, numpy 2.5.3, psf-os 0.3.3):
  `reproduce.py` SAME; by hand, `size/score.json` and `size/score.txt` byte for byte the same.
- **Second hand without the tool.** `second_hand/` (above).
- **Run it again on a device.** `docs/REPRODUCE.md`, "Run a declared night again on a device".
