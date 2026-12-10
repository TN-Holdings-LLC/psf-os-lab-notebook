# Does a chain return to its start more than the exact evolution says? (question 1), ibm_fez, 2026-12-10: 18 circuits in one job

Declaration: `prereg/return_night_2026-12-07.md` (declared in 161f419c). Run script: home's `run_newq_night.sh return`
(the declaration's device procedure); log: `run_log.txt`; words: `score.txt` and `ret/score.json`.

- Fetch 13:18 CET: pending ibm_marrakesh 6, **ibm_fez 3**, ibm_kingston 2 (`queue.txt`; at most 3: run).
- Build: chain A = 50-51-52-53-54-55-59-75-74-73-79-93 (the same as the declaration's try-build on the 2026-12-07
  record; 43 avoided edges); none of the qubits seen beside the edge scan (`watch.txt`); steps 1, 2, 4, 6, 8; starts
  |0101...>, |1010...>, |00...0> and a readout circuit for each; check 18 of 18 PASS. Answers sealed at build
  (`ret/answers.sha256` = the sha256 of `ret/answers.json`, checked at home). The owner read the chain and sent.
- Job dcd9hg8290vc7396p6hg on ibm_fez, created 13:19:13 CET, finished 13:19:40 CET; 18 circuits x 4 000 shots.
  **Charged 21 s** (`ret/job/raw_counts.json`, metrics; formula 22.0 s; psf-os model 23.1 s).
- psf-os 0.3.3 (e652257), qiskit 2.5.2, qiskit-ibm-runtime 0.49.0 (`versions.txt`). Home reran `return_night.py score`
  on this folder: the same `score.json`, byte for byte.

## The words (declared; binomial SEs, 2 SE)

| s | CZ | P_exact | model (existing theory) | P on 0101... | P on 1010... | P on 00...0 |
|---|---|---|---|---|---|---|
| 1 | 22 | 0.5510 | 0.409 - 0.507 | 0.3013 (0.0073) BELOW | 0.3342 (0.0075) BELOW | 0.4020 (0.0078) BELOW |
| 2 | 44 | 0.1572 | 0.087 - 0.133 | 0.0860 (0.0044) BELOW | 0.1125 (0.0050) BELOW | 0.1175 (0.0051) BELOW |
| 4 | 88 | 0.0516 | 0.016 - 0.037 | 0.0215 (0.0023) BELOW | 0.0355 (0.0029) BELOW | 0.0365 (0.0030) BELOW |
| 6 | 132 | 0.0303 | 0.005 - 0.019 | 0.0123 (0.0017) BELOW | 0.0203 (0.0022) BELOW | 0.0240 (0.0024) BELOW |
| 8 | 176 | 0.0262 | 0.003 - 0.014 | 0.0125 (0.0018) BELOW | 0.0170 (0.0020) BELOW | 0.0210 (0.0023) BELOW |

(BELOW = BELOW THE EXACT.) Readout returns: 0101... 0.7765, 1010... 0.7458, 00...0 0.8205.

**R-1 (at s = 2, |0101...> or |1010...> reads ABOVE THE EXACT): fails.** Both alternating starts read BELOW THE EXACT at
s = 2 (0.0860 and 0.1125 against 0.1572). All fifteen words are BELOW THE EXACT, as the existing theory's side said.

## Beside (declared, no word)

- D = P(alternating) - P(00...0): negative at every s for both alternating starts (for example s = 1: -0.101 and
  -0.068; s = 8: -0.009 and -0.004). The |00...0> start returns more, the direction relaxation toward |0> gives.
- Against the model (one global mix toward 1 / 2^12, readout not included): at s = 1 every start is below the model's
  range (the model leaves readout out; the readout returns are 0.75 to 0.82). From s = 4 on, the returns fall more
  slowly than the model: at s = 6 and 8 the 1010... and 00...0 starts sit above the model's high end (0.020 and 0.024
  against 0.019 at s = 6; 0.017 and 0.021 against 0.014 at s = 8), still below the exact. A noise that does not mix
  all the way toward 1 / 2^n (for example relaxation, which pulls toward one state) would give this shape (guess, not
  measured).
- 0101... returns less than 1010... at every s (s = 2: 0.086 against 0.113). The two starts differ in which qubits of
  the chain hold |1>; different qubits relax differently (guess, not measured).

## Second hand

Home's VS, 2026-12-10, with its own code (`second_hand/return_second_hand.py`; no tool of this notebook): the fifteen
P, SE and words and the three readout returns agree with `ret/score.json` (difference 0); R-1 fails by its numbers too.
Its own 12-qubit state vector gives `ret/answers.json` again to 2e-16, and the sha256 matches `ret/answers.sha256`.
Beside, per qubit (no word): every qubit returns less when it starts in 1; 0101... is below 1010... mostly through
qubits 50 and 79, which start in 1 in 0101... and return 0.72 and 0.75 at s = 2 (relaxation or a 1-readout error would
give this shape; guess, not measured). `second_hand/report_ja.md`, `SHA256SUMS`.

Which qubits hold 1: the start's bit string is read with its rightmost character on the chain's first qubit, so in
0101... the first qubit of the chain (50) starts in 1. The home instruction to the second hand said "start_bits in chain
order", which was wrong; the second hand read the starts from the circuits and agreed with home's numbers.

## Reproduce

Added 2026-12-11 at the workplace (home's instruction of 2026-12-11); nothing above is changed.

- **Re-score from the raw counts.** From the notebook's root, with psf-os 0.3.3 on the path:
  `python reproduce.py return-night-2026-12-10`. It copies `ret/` to a temporary folder and runs
  `tools/rescore_return_night.py` on the copy, which first checks that the sha256 of `ret/answers.json` is the one sealed
  in `ret/answers.sha256` at build (it stops if not), then runs the declared `gpu/return_night.py score` (the run
  script's line); `reproduce.py` compares the new `ret/score.json` with this one. By hand: copy `ret/`, check
  `sha256sum ret/answers.json` against `ret/answers.sha256`, delete the copy's `score.json` and `score.txt`, run
  `python gpu/return_night.py score COPY/ret`, compare.
- **Versions.** The night: `versions.txt` and psf-os 0.3.3 (e652257). The re-score of 2026-12-11 (workplace cloud
  workspace: Python 3.13.18, qiskit 2.6.2, numpy 2.5.3, psf-os 0.3.3): the seal the same; `reproduce.py` SAME; by hand,
  `ret/score.json` and `ret/score.txt` byte for byte the same. With one byte added to a copy's `answers.json`, the
  wrapper stops before scoring.
- **Second hand without the tool.** `second_hand/` (home VS, above).
- **Run it again on a device.** `docs/REPRODUCE.md`, "Run a declared night again on a device".
