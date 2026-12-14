# Is question 3's difference a one-way phase? (the arrow-phase test), ibm_fez, 2026-12-11: 28 circuits in one job

Declaration: `prereg/arrow_phase_2026-12-11.md` (declared in a7a7541c, pushed before the fetch). Run script: home's
`run_arrow_phase.sh` (the declaration's device procedure); log: `run_log.txt`; words: `score.txt` and `phase/score.json`.

- First fetch 12:40:42 CET: **ibm_fez 4 pending**: not sent, as declared (`fetch1_stop_fez4/`: its queue and log; the
  folder was renamed on the PC so the script could run again; nothing removed).
- Second fetch 12:53:13 CET: pending ibm_marrakesh 0, **ibm_fez 1**, ibm_kingston 0 (`queue.txt`; at most 3: run).
- Build: A = 50-51-52-53-54-55-59-75-74-73-79-93, B = 155-139-135-134-133-119-113-114-115-99-95-94, the chains of
  question 3 (43 avoided edges); none of the watch-list qubits, 90 included (`watch.txt`); s = 2, phi = -0.2, -0.1,
  -0.05, 0, +0.05, +0.1, +0.2; noise-free |P_F - P_B| at most 6.7e-16; check 28 of 28 PASS. The owner read the chains and sent.
- Job dcdu8j0m0k8s738lnvn0 on ibm_fez, created 12:53:48 CET, finished 12:54:18 CET; 28 circuits x 3 000 shots.
  **Charged 24 s** (`phase/job/raw_counts.json`, metrics; formula 25.2 s; psf-os model 26.7 s).
- psf-os 0.3.3 (e652257), qiskit 2.5.2, qiskit-ibm-runtime 0.49.0 (`versions.txt`). Home reran `arrow_phase.py score`
  on a copy of `phase/`: the same `score.json` and `score.txt`, byte for byte. The `.qpy` files under `phase/runs/` are
  stored gzipped (`gzip -n`); `phase/job/circuits.qpy` as sent.

## The words (declared; binomial SEs, 2 SE)

D(phi) = P_F(all 0) - P_B(all 0):

| phi | -0.20 | -0.10 | -0.05 | 0 | +0.05 | +0.10 | +0.20 |
|---|---|---|---|---|---|---|---|
| A | -0.038 (0.012) | -0.063 (0.013) | -0.074 (0.013) | -0.077 (0.013) | -0.087 (0.013) | -0.120 (0.013) | -0.091 (0.012) |
| B | -0.152 (0.011) | -0.154 (0.012) | -0.154 (0.013) | -0.168 (0.013) | -0.211 (0.013) | -0.164 (0.013) | -0.150 (0.012) |

- A: slope over |phi| <= 0.1 **-0.255 (0.080)** per radian: **D MOVES WITH THE PHASE**; **THE SIGN DOES NOT TURN**.
- B: slope **-0.155 (0.079)**: **D DOES NOT MOVE WITH THE PHASE** (1.97 SE; the line is 2 SE); **THE SIGN DOES NOT TURN**.

**AP-1 (D MOVES WITH THE PHASE at both places): does not hold.** As declared, the failure is read as "no move seen
at this sensitivity" at B, not by itself as evidence against the phase account. At phi = 0 the night gives question 3's
sign again (A -0.077, B -0.168; on 2026-12-09 at s = 2: -0.099 and -0.199).

## Beside (no word)

- Declared beside item: where each place's straight line crosses 0: A at phi = -0.33, B at -1.10, both outside the
  range. The declaration's "What each side says": a device turn larger than the range would move D too little to see
  here (guess, not measured).

Read after the data (not declared; they change no word):

- The two slopes have the same sign; their weighted mean is -0.204 (0.056). D is not a straight line over the whole
  range: it is most negative at +0.1 (A) and +0.05 (B) and comes back toward 0 at +0.2 and -0.2.
- **Where each return is largest.** A parabola through the seven points puts the top of each return at a small
  positive phi: A F +0.016, A B +0.041, B F +0.066, B B +0.056 (P_F and P_B in `phase/score.json`). Divided by the
  noise-free factor (1.000, 0.980, 0.923, 0.731 at |phi| = 0, 0.05, 0.1, 0.2), every return rises toward +phi. In
  home's model (one Z turn of the same size on every qubit; `notes/drafts_2026-12-10/arrow_phase_model_out.txt`) D
  depends on eps + phi alone: at eps = 0 the returns are largest at phi = 0, where D = 0, so with a device turn eps
  both sit at phi = -eps. Here D is near its most negative there. So the simplest form of the phase account (one uniform
  Z turn per step) does not fit this night's shape; a turn that differs between qubits or has parts other than Z (which
  the declaration left open) is not excluded (guess, not measured).

## Second hand

Home's VS, 2026-12-11, with its own code (`second_hand/phase_second_hand.py`; no tool of this notebook): every D, SE,
slope, word, crossing and AP-1 agree with `phase/score.json` (no difference; largest numerical difference 9e-16); A
-3.17 SE, B -1.97 SE; AP-1 does not hold by its numbers too. Its beside items agree with home's: the four returns are
concave with their tops at phi = +0.02 to +0.07; the weighted mean of the two slopes -0.204 (0.056), which the
declaration does not read. It checked that the PC folder it read is byte for byte this record. `second_hand/report_ja.md`,
`SHA256SUMS`.

## Reproduce

Added 2026-12-14 at the workplace (home's instruction of 2026-12-14, item 2); nothing above is changed.

- **Re-score from the raw counts.** From the notebook's root, with psf-os 0.3.3 on the path:
  `python reproduce.py arrow-phase-2026-12-11`. It copies `phase/` to a temporary folder, runs the declared
  `gpu/arrow_phase.py score` on the copy (the run script's line) and compares the new `phase/score.json` with this one.
  By hand: copy `phase/`, delete the copy's `score.json` and `score.txt`, run `python gpu/arrow_phase.py score
  COPY/phase`, compare.
- **Versions.** The night: `versions.txt` and psf-os 0.3.3 (e652257). The re-score of 2026-12-14 (workplace cloud workspace: Python 3.13.18, qiskit 2.6.2, numpy 2.5.3, psf-os 0.3.3):
  `reproduce.py` SAME; by hand, `phase/score.json` and `phase/score.txt` byte for byte the same.
- **Second hand without the tool.** `second_hand/` (above).
- **Run it again on a device.** `docs/REPRODUCE.md`, "Run a declared night again on a device".
