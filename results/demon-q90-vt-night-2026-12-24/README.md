# The demon night with the qubit-90 part and the verdict batch, on ibm_fez, 2026-12-24

Declarations (one commit, **f3a82054**): `prereg/demon_q90_night_2026-12-24.md` (the demon part and the qubit-90 part,
one joined job), `prereg/verdict_accuracy_2026-12-24.md` (the third job: batch 1 of 10), `prereg/check_cost_2026-12-24.md`
(counted later from the records; nothing scored here). Form B. Run script: home's `run_demon_q90_vt.sh`
(`notes/drafts_2026-12-23/run_demon_q90_vt.sh` unchanged), NIGHT_MACHINE=home, OpenBLAS kernel Haswell, qiskit 2.6.2,
psf-os 0.4.1 (e617126) (`versions.txt`). Log: `run_log.txt`. Scores: `score_pre.txt`, `score.txt` and `demon/`,
`score_q90.txt` and `q90/`, `score_vt.txt` and `vt/`; beside: `beside.txt`, `beside_q90.txt`.

**First try, stopped at the queue as declared** (`stopped_2026-12-24/stop1_queue24`, with its log; at home
`demon_q90_vt_night_2026-12-24_stop1_queue24`): fetch 11:35 CET, pending **ibm_fez 24**, ibm_kingston 3, ibm_marrakesh
not visible: no run; neither job sent.

**The run:**
- Fetch 13:36 CET: pending **ibm_fez 2**, ibm_kingston 0 (`queue_pre.txt`; run).
- **Small readout job** dcmh3om3bgfs73dtetj0, created 13:36:50 CET; 2 circuits x 4 000 shots, 154 working qubits
  (72 and 149 failed); charged 5 s (formula 4.8 s).
- Second fetch 13:37 CET: ibm_fez 2 (`queue_main.txt`). Placement by the rule: 466 listed, 412 with no low-readout qubit,
  226 with no edge on the avoid lists, 190 with no qubit of another build; **B, A, C = 2, 3, 4: the same as the
  declaration's** (`placement_vs_expected.txt`). The qubit-90 part: chain 84..95, places 89, 90, 91, |eps| pi/16, pi/8,
  pi/4 both signs, 19 circuits, check 19 of 19 PASS (exact P(+eps) - P(-eps) at most 6.7e-16). The demon part: 8
  circuits, check 8 of 8 PASS, bit order PASS on the noise-free runs.
- **Joined job** dcmh4cpkg2os73epdi4g (the demon part first, then the qubit-90 part; 27 circuits x 4 000 shots),
  created 13:38:11 CET; charged 31 s (formula 31.7 s, psf-os model 33.1 s). Unride: 8 rows to `demon/job/`, 19 rows to
  `q90/job/`.
- Third fetch 13:39 CET: ibm_fez 2 (`queue_vt.txt`). The batch: `N33_th0785_s04/08/12` with twins and mirrors, 16
  circuits; twin check and hub check ALL PASS; answers sha256 aba52adf..., twin answers 027c6a99... (`vt_answers.sha256`).
- **Third job** dcmh5d1kg2os73epdj5g, created 13:40:20 CET; charged 19 s (formula 19.8 s, psf-os model 20.9 s).
- The night: **charged 55 s** (formula 56.3 s). In resource units (the current field): 0.0695 + 0.5031 + 0.3159.
- Home's checks: `reproduce.py` entries `demon-q90-vt-night-2026-12-24-pre`, `-demon`, `-q90` (the unride chain from
  `ride/`) and `-vt`: 4 of 4 SAME, before and after the `.qpy` files were stored gzipped (`gzip -n`).

## The words

**DQ-1, the demon part** (qubits B, A, C = 2, 3, 4; P(C = 0) in the FF arm against the record-only ceiling, 2 SE):

| theta | P(C = 0) FF | ceiling (SE) | word |
|---|---|---|---|
| 0.25 pi | 0.9683 | 0.8353 (0.0065) | BEYOND THE CEILING |
| 0.50 pi | 0.9655 | 0.5070 (0.0084) | BEYOND THE CEILING |
| 0.75 pi | 0.9583 | 0.1580 (0.0066) | BEYOND THE CEILING |
| 1.00 pi | 0.9613 | 0.0185 (0.0037) | BEYOND THE CEILING |

Beside, no word: A's order, exact before and FF arm after: 0.854 -> 0.971, 0.500 -> 0.967, 0.146 -> 0.961,
0.000 -> 0.958 (theta 0.25 to 1.00 pi); the record's entropy 0.646, 1.000, 0.630, 0.133 bit.

**QR-1, the qubit-90 part** (D = P(all 0 | +eps) - P(all 0 | -eps), SE in quadrature, 2 SE; the exact D is 0):

| place | pi/16 | pi/8 | pi/4 |
|---|---|---|---|
| 89 | -0.0272 (0.0107) - SIGN | -0.0265 (0.0108) - SIGN | -0.0345 (0.0111) - SIGN |
| 90 | -0.0132 (0.0108) NO SIGN SEEN | +0.0055 (0.0109) NO SIGN SEEN | -0.0260 (0.0111) - SIGN |
| 91 | -0.0150 (0.0107) NO SIGN SEEN | +0.0030 (0.0108) NO SIGN SEEN | -0.0190 (0.0108) NO SIGN SEEN |

Beside, no word: mean D over the three |eps|: 89 -0.0294 (0.0063), 90 -0.0112 (0.0063), 91 -0.0103 (0.0062);
P(all 0 | eps = 0) 0.6502 (0.0075).

No predictions were declared for either part.

**The verdict batch, batch 1 of 10: numbers without words** (words only when 30 user circuits are pooled):

| circuit | A (the measure) | twin r, says | mirror shrink, says | B close (beside) |
|---|---|---|---|---|
| N33_th0785_s04 | READS | 0.678, READS | 0.540, READS | False |
| N33_th0785_s08 | READS | 0.485, READS | 0.348, READS | False |
| N33_th0785_s12 | DOES NOT READ | 0.332, READS | 0.198, DOES NOT READ | False |

Counted so far, 3 of 30: twin 2 hits and 1 trusted wrongly (s12); mirror 3 hits; the doing-nothing reference 2 of 3
read.

## Beside, no word

- The small readout job: the demon qubits 2 0.999/0.994, 3 0.967/0.973, 4 0.999/0.993 (P(0 | |0>)/P(1 | |1>)); the
  chain 84..95 all at or above 0.90 except **89 (0.987/0.897) and 90 (0.837/0.829)** (`beside.txt`, `beside_q90.txt`).
- The check cost is not counted here; `prereg/check_cost_2026-12-24.md` counts it later from the records.

## Second hand (home VS, 2026-12-24)

`second_hand/` (its own code, outputs, `SHA256SUMS`, `report_ja.md`; the batch's part in `second_hand/vt/`). Computed
with its own code, without the notebook's tools or psf-verify; the record's scores and `demon/placement.json` opened
only after (the run logs and this README not opened). Before placing, it saw the `chain` field (2, 3, 4) in the open
side's run records, and says so in its report. **All agree; the largest difference in any number is 6.7e-16:** the 235
files of this record the same as the PC folders; the placement rule, implemented on its own, gives (2, 3, 4) with the
night's counts 466, 412, 226, 190 (the night's record adds failed qubit 149; on the 2026-12-21 record the same code
gives the declaration's 472, 414, 226, 190); the circuits; the 13 words (DQ-1 4, QR-1 9) and the beside numbers; the
joined job split on its own the same as the tool's write-back (8 and 19 rows); the batch's circuits and answers the
same bytes as its free-fermion check of 2026-12-22, the twin answers 0 from its own stabilizer run, and the three
circuits' A, twin and mirror verdicts the same (A at 12 steps misses the line by 0.0014).

Its notes (beside, not declared): the record's `score_q90.txt` and `vt/report.json` hold the night's local path, as
32 earlier records' logs do; kept as run. The chain's readout was low this night (qubit 90 about 0.84 on both shares,
89's P(1 | |1>) 0.897); a guess, not measured: the - SIGN words gathering on 89 may relate to it, which this test
cannot separate.

## Limits

As declared. The demon part: these three qubits on this night only; a "beyond the ceiling" word says the conditional
acted within the circuit, nothing about thermodynamics beyond the counts. The qubit-90 part: chain 84..95 on this
night only; a sign says the device returns +eps and -eps differently at that place on that night, and does not name
the error that makes it. The verdict batch: 3 of 30 circuits, no words.

(2026-12-27, home) In `second_hand/report_ja.md` the local path it quoted (line 121) was replaced by `~/...` and the
user name taken out of that line; `second_hand/SHA256SUMS` was updated for that one file. Nothing else in the record
changed; the run's own files (`run_log.txt`, `score_q90.txt`, `vt/report.json`) keep the paths as run.
