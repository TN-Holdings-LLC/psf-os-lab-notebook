# Does avoiding the listed edges pay, on a later night? ibm_fez, 2026-12-18: the main build stopped

Declaration: `prereg/avoid_pays_2026-12-18.md` (declared in 85807815; the 2026-12-14 declaration on another day). Run
script: home's `run_avoid_pays_2026-12-18.sh` (`notes/drafts_2026-12-18/run_avoid_pays_repeat.sh` unchanged), with
NIGHT_MACHINE=home; OpenBLAS kernel Haswell. Log: `run_log.txt`.

- First fetch 11:21 CET: pending **ibm_fez 1**, ibm_kingston 2, ibm_marrakesh not visible (`queue_pre.txt`).
- **Small readout job** dcigid4f4m3s73cddmb0 on ibm_fez, submitted 11:21:41 CET, DONE read 11:22:17 CET; 2 circuits x
  4 000 shots, 155 working qubits (72 failed); charged 5 s (`pre/job/raw_counts.json`). Below 0.9: qubits 43, 83, 90,
  102, 113, 148 (`score_pre.txt`).
- The list (`avoid_edges_e.json`, `list_e.txt`): 59 edges avoided ((a) 3, (b) 43, (c) 15, (e) 15, of them 8 by (e)
  alone).
- Second fetch 11:22 CET: ibm_fez 1 pending (`queue_main.txt`).
- **The main build stopped, as the declaration's tool does: "only 2 G chains of 12 avoid the listed edges"**
  (`build.txt`). The main job was not sent. No word of AV-1 is given; the night has no G-W difference.
- `versions.txt` was not written: the run script writes it after the main build, which stopped. The versions are
  those of the wall night run a minute later from the same environment (`results/wall-night-2026-12-18/versions.txt`).
- Home's checks: `pre/readout.json` rescored the same byte for byte; the list rebuilt from the record the same (but for
  the readout folder's name inside it); the main build rerun from the record stops with the same line. `reproduce.py`
  entries `avoid-pays-2026-12-18-pre` and `avoid-pays-2026-12-18-list`: SAME. The `.qpy` files under `pre/runs/` are
  stored gzipped (`gzip -n`).
- Second hand (home VS, 2026-12-18; `results/wall-night-2026-12-18/second_hand/avoid/`): the readout qubits, the
  list of 59 edges and the stop (2 of the 3 G chains found) the same, computed with its own code.

## Beside, not declared

- On 2026-12-14 the readout job marked 6 qubits (25, 81, 83, 102, 113, 148) and three G chains were found; tonight it
  marked 6 too, with 43 and 90 in place of 25 and 81, and two were found. On 2026-12-17 (the wall night's readout job)
  it marked 11. How many G chains the rule leaves depends on which qubits the night's readout marks, not only on how
  many.
- The workplace's dry run (`notes/drafts_2026-12-18/README.md`) noted 90 on one of the 2026-12-14 G chains.
