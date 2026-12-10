# Forward first or backward first (question 3), ibm_fez, 2026-12-09: 12 circuits in one job

Declaration: `prereg/arrow_night_2026-12-07.md` (declared in 161f419c). Run script: home's `run_newq_night.sh arrow`
(the declaration's device procedure); log: `run_log.txt`; words: `score.txt` and `arrow/score.json`.

- The night of 2026-12-08 did not send: a first fetch timed out at the IBM catalogue before anything was read
  (`stopped_2026-12-08/fetch1_timeout`, empty), and two later fetches read **ibm_fez 1158 pending** (11:22 and 11:25
  CET; at most 3: no run, as declared; `stopped_2026-12-08/fetch2_stop_fez1158`, `fetch3_stop_fez1158`).
- 2026-12-09, fetch 11:34 CET: pending ibm_marrakesh 0, **ibm_fez 1**, ibm_kingston 1 (`queue.txt`; run).
- Build: places A = 50-51-52-53-54-55-59-75-74-73-79-93 and B = 155-139-135-134-133-119-113-114-115-99-95-94 (the
  same as the declaration's try-build on the 2026-12-07 record); none of the qubits seen beside the edge scan
  (`watch.txt`); steps 1, 2, 4; the middle states' largest probability difference 4.2e-17; check 12 of 12 PASS (equal
  CZ, equal one-qubit gates, equal length in each pair). The owner read the chains and sent.
- Job dccituntgevs73f0vr9g on ibm_fez, created 11:35:38 CET, finished 11:36:04 CET; 12 circuits x 4 000 shots.
  **Charged 15 s** (`arrow/job/raw_counts.json`, metrics; formula 15.5 s; psf-os model 16.4 s).
- psf-os 0.3.3 (e652257), qiskit 2.5.2, qiskit-ibm-runtime 0.49.0 (`versions.txt`). Home reran `arrow_night.py score`
  on this folder: the same `score.json`, byte for byte.

## The words (declared; binomial SEs, 2 SE). The owner named no bet for this question.

| place | s | P_F(all 0) | P_B(all 0) | D = P_F - P_B (SE) | word |
|---|---|---|---|---|---|
| A | 1 | 0.4880 | 0.5180 | -0.0300 (0.0112) | BACKWARD FIRST RETURNS MORE |
| A | 2 | 0.3922 | 0.4910 | -0.0988 (0.0110) | BACKWARD FIRST RETURNS MORE |
| A | 4 | 0.2735 | 0.3580 | -0.0845 (0.0104) | BACKWARD FIRST RETURNS MORE |
| B | 1 | 0.5178 | 0.5875 | -0.0697 (0.0111) | BACKWARD FIRST RETURNS MORE |
| B | 2 | 0.3305 | 0.5295 | -0.1990 (0.0108) | BACKWARD FIRST RETURNS MORE |
| B | 4 | 0.1062 | 0.2542 | -0.1480 (0.0084) | BACKWARD FIRST RETURNS MORE |

- Beside (declared, no word): D has the same sign at A and B at s = 1, 2 and 4.
- Against the declaration's two sides: the existing theory's SAME BOTH WAYS at every s and place did not come out (six
  of six read BACKWARD FIRST RETURNS MORE); the new idea's "D different from 0 with the same sign at both places, at
  every s" is the shape the six words have. The declaration's limit stands: a device-wide error with a fixed sign would
  also give the same sign at both places, and the second device is its control.

## Beside, not declared: a model check at home (no device; `notes/arrow_night_2026-12-09/`)

- Which circuit is "forward" is a name: with the step a palindrome, forward-first with H negated is the same gate
  sequence as backward-first with H, and backward-first is forward-first with every angle negated (its complex
  conjugate, gate by gate).
- In a model (12 qubits, state vector; 6 qubits, density matrix), D stays 0 to four places with relaxation alone, with
  a fixed Z turn alone (uniform or different on each qubit), with a fixed ZZ alone, with an sx over-rotation alone and
  with an sx drive-axis error alone. Relaxation and a fixed Z turn together give D different from 0, its sign set by
  the sign of the turn (6 qubits, relaxation 0.02 and turn 0.1 per step: D = +0.0023 at s = 2, +0.0305 at s = 4; with
  the turn's sign flipped, the opposite sign). The reason in short: relaxation alone keeps the two circuits' readings
  equal because its operators are real (the conjugate's reading is the same); a phase turn alone keeps them equal
  because every matrix involved is symmetric (the transposed circuit reads the same); together neither holds.
- So the night's words are read here as: on ibm_fez the device carries an irreversible process together with a phase
  that turns one way (guess, not measured), which these circuits see as a difference between a circuit and its
  conjugate. The 2026-12-07 edge scan's 57 and 82 (losing <Z> while waiting in superposition) are a sign of such a turn
  on some qubits; the model check does not say which qubits or which mechanism here.
- The model sizes are not fitted to the night; they show only which kinds of error can give a D different from 0.

## Second hand

Home's VS, 2026-12-09, with its own code (`second_hand/arrow_second_hand.py`; no tool of this notebook): the six D,
SE and words agree with `arrow/score.json` (difference 0). In every pair F and B take the same CZ count, the same
one-qubit gate counts and the same length (from the instruction lengths), so the difference comes from the order of
the gates, not their amount. Beside, per qubit (no word): most qubits return to 0 more often in B (largest: qubit 155
at B, s = 4, -0.18); qubit 93 at A, s = 4, returns more in F (+0.07). `second_hand/report_ja.md`, `SHA256SUMS`.

## Reproduce

Added 2026-12-10 at the workplace (home's instruction of 2026-12-10); nothing above is changed.

- **Re-score from the raw counts.** From the notebook's root, with psf-os 0.3.3 on the path:
  `python reproduce.py arrow-night-2026-12-09`. It copies `arrow/` to a temporary folder, runs the declared
  `gpu/arrow_night.py score` on the copy (the run script's line) and compares the new `arrow/score.json` with this one.
  By hand: copy `arrow/`, delete the copy's `score.json` and `score.txt`, run `python gpu/arrow_night.py score COPY/arrow`,
  compare.
- **Versions.** The night: `versions.txt` and psf-os 0.3.3 (e652257). The re-score of 2026-12-10 (workplace cloud
  workspace: Python 3.13.18, qiskit 2.6.2, numpy 2.5.3, psf-os 0.3.3): `reproduce.py` SAME; by hand, `arrow/score.json`
  and `arrow/score.txt` byte for byte the same (home found the same on 2026-12-09).
- **Second hand without the tool.** `second_hand/` (home VS, above).
- **Run it again on a device.** `docs/REPRODUCE.md`, "Run a declared night again on a device".
