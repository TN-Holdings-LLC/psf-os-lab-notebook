# Does avoiding only the qubits low over several nights keep as much as avoiding the listed edges? ibm_fez, 2026-12-20

Declaration: `prereg/qubit_first_2026-12-20.md` (declared in 6e2a8220), form B. Run script: home's
`run_qubit_first_2026-12-20.sh` (`notes/drafts_2026-12-20/run_qubit_first.sh` unchanged), NIGHT_MACHINE=home,
OpenBLAS kernel Haswell (`versions.txt`). Log: `run_log.txt`. Words: `score.txt`, `qf/score.json`
(`qf/score_exact.json` beside); the readout job: `pre/readout.json`, `score_pre.txt`.

- First fetch 11:01 CET: pending **ibm_fez 1**, ibm_kingston 0, ibm_marrakesh not visible (`queue_pre.txt`).
- **Small readout job** dcjqfd9kg2os73elefo0 on ibm_fez, submitted 11:02 CET; 2 circuits x 4 000 shots, 155 working
  qubits (72 failed); charged 5 s (`pre/job/raw_counts.json`).
- Second fetch 11:03 CET: ibm_fez 1 pending (`queue_main.txt`). The main job built on the first fetch's record: G
  chains 50.., 64.., 97.., Q chains 0.., 12.., 16.. as in the declaration; check 18 of 18 PASS.
- **Main job** dcjqg0cs3rfc73bbe3vg on ibm_fez, submitted 11:03:45 CET; 18 circuits x 4 000 shots; charged 21 s.
- Home's checks: `pre/readout.json`, `qf/score.json`, `qf/score_exact.json` and `score.txt` rescored the same byte for
  byte; `reproduce.py` entries `qubit-first-2026-12-20-pre` and `qubit-first-2026-12-20`: 2 of 2 SAME. The `.qpy`
  files under `pre/runs/` and `qf/runs/` are stored gzipped (`gzip -n`).

## The words (QG-1, 2 SE)

| chain | m (SE) | P(all 0) |
|---|---|---|
| G0 50.. | 0.9119 (0.0014) | 0.3790 |
| G1 64.. | 0.8991 (0.0015) | 0.3460 |
| G2 97.. | 0.9349 (0.0012) | 0.4188 |
| Q0 0.. | 0.9082 (0.0014) | 0.2652 |
| Q1 12.. | 0.9044 (0.0014) | 0.3513 |
| Q2 16.. | 0.9180 (0.0013) | 0.4138 |

m(G) 0.9153, m(Q) 0.9102, **D = m(Q) - m(G) = -0.0051 (SE 0.0011): G KEEPS MORE.** The declaration's two sides (before
the data): the edge model D -0.099 (G KEEPS MORE); qubits first, D near 0 (NO DIFFERENCE SEEN, a guess).

## Beside, not declared (read after the data)

- The measured D is about a twentieth of the edge model's (-0.0051 against -0.099); on 2026-12-14 the model gave twice
  the measured D. Q avoided 8 edges, G 61.
- **The SE is the shots' only.** The declaration's reading (as on 2026-12-14): each arm's SE is its three chains' SEs
  in quadrature divided by 3 (the SE of a mean), and D's SE the two arms' in quadrature; this record and the second hand
  both follow it. Taken without the division by 3 (the SE of a sum), the SE would be 0.0034 and the word NO DIFFERENCE
  SEEN; the home VS raised that reading, and it is not the declaration's, whose m(arm) is a mean. Beside that, the
  spread between chains is larger than D: the chains' m have a standard deviation of 0.018 (G) and 0.007 (Q), and a D's
  SE taken from that spread would be about 0.011. The word says these six chains on this night kept that much; how
  much of D follows the rule and how much the part of the device each chain sits in is not told (the declaration's
  limit).
- Readout below 0.9 on the chains (beside only): qubit 87 on G1 (the lowest m), qubit 1 on Q0 (P(1 | |1>) 0.528; the
  lowest P(all 0)).

## Second hand (home VS, 2026-12-20)

`second_hand/` (`night_qubit_first.py` with the shared code, outputs, `SHA256SUMS`, `report_ja.md`). Computed before the
record's scores were opened and without the chat's numbers. **All agree**: the qubits low on two of the three nights (49,
82, 148, 149; 8 edges), the six chains as sent, the 18 circuits (no CZ on an avoided edge; noise free the mirrors and
ro0 return to 0 and ro1 to 1), every m, D, SE and the word (differences at most 2e-19), the readout list; the PC folder
and this record the same in their 83 common files.

## Limits

As declared: three chains per arm, one device, one night; the Q list holds four qubits from three nights; G and Q
chains sit in different parts of the device.
