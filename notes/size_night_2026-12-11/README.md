# Home model check after the size night of 2026-12-11

Read after the data; not a declared reading. `model_check_spread.py` asks whether independent gate errors alone,
spreading through the mirror, make an interior qubit return less in a longer chain or in the whole chain than in the
blocks. Output: `model_check_spread_out.txt` (Aer 0.17.2, qiskit 2.5.2, seed 7). A first run at 40 000 shots with
the blocks simulated in full was stopped after 15 minutes (too slow); the kept run uses 8 000 shots and takes the
blocks' interior from the n = 4 chain (without crosstalk the blocks are four independent n = 4 chains).
Used in `results/size-night-2026-12-11/README.md`, "Beside".
