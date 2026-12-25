# DRAFT (not declared): do the checks' verdicts come true on a second device (ibm_kingston)?

Workplace Claude, 2026-12-24, finished 2026-12-25; author The Architect. Home's instruction of 2026-12-24d (the
owner's decision of the afternoon), home's handover of 2026-12-25, task 4, and home's instruction of 2026-12-25b.
**Not declared.** The three open choices were decided by the owner on 2026-12-25 (morning), as home recommended: N =
30, kingston-only nights, declared now that the demon night's words are out (each marked "decided 2026-12-25" below).
No raw counts or scores of any record were opened for this draft.

This draft is `prereg/verdict_accuracy_2026-12-24.md` (fez) with **the device changed and nothing else**: the same
batch, the same measure A, the same two verdict lines, answers written at build, no early stop on the data. The
sections "The measure", "Verdict 1" and "Verdict 2" and the batch's paragraph are copied byte for byte from the fez
declaration (checked by script, `notes/drafts_2026-12-24d/same_as_fez.py`); "this draft" inside them means the fez
draft. Its purpose: to make "one device only" smaller, inside the free allowance.

## Question

On coming kingston nights, where a user circuit with an exact answer runs in the same job as its floor, mirror and
Clifford twin, does the verdict made from the check circuits alone say correctly whether the user circuit reads, as
counted on fez?

## The device

**ibm_kingston** (Heron r2, 156 qubits) only. The fez count of `prereg/verdict_accuracy_2026-12-24.md` and this count
are **never pooled**: each has its own N, its own four cells and its own words. The two devices side by side are a
number beside, no word.

## The measure: does the user circuit read? (A, fixed)

psf-verify 0.1.1's `verdict(z, e)` (`psf_verify/words.py`) on the user circuit's per-qubit <Z> against its exact
answer: **READS** when the mean square error is at most half the mean square of the answer, else DOES NOT READ.
Beside, no word: B, the card's `|M - M_exact| <= 2 SE` of M (`psf_verify.recount._card`, `answered`).

## Verdict 1: the twin line (psf-verify 0.1.1, unchanged)

`r_twin = sum z e / sum e^2` over the twin's qubits (its exact answer by stabilizer simulation, written at build);
**SAYS READS** when `r_twin >= 1 - 1/sqrt(2)` (0.293, `psf_verify.words.READ_LINE`), else SAYS DOES NOT READ.

## Verdict 2: the mirror line (new; fixed in this draft before any coming night's data)

**Derivation, from published definitions only.**
- READ_LINE's own definition (`psf_verify/words.py`): it is the r at which a pure shrink z = r e reaches
  MSE = mean square / 2, since then MSE = (1 - r)^2 x mean square. So READS holds for a pure shrink exactly when
  r >= 1 - 1/sqrt(2).
- The mirror (`psf_verify/build/mirror.py`): U, a barrier, U-dagger on the same qubits in the same edge order, ideal
  <Z_q> = 1, exactly twice U's CZ count. The floor: the theta = 0 control of the same job (the readout's own shrink).
- Under the same pure-shrink picture, per qubit q: the user circuit's <Z_q> = f_q g_q e_q (f_q the readout's shrink,
  g_q the gates' shrink); the floor reads f_q; the mirror passes the gates twice: f_q g_q^2. So the shrink the user
  circuit should show is s_q = f_q g_q = sqrt(z_floor,q x z_mirror,q).
- **The rule:** s = the mean over the user circuit's measured qubits of sqrt(max(0, z_floor,q) x max(0, z_mirror,q));
  **SAYS READS** when s >= 1 - 1/sqrt(2) (0.293), else SAYS DOES NOT READ. Unweighted, so it needs no answer (a user
  of the checks would not have one).

**What its author knew (the owner's decision 1 of 2026-12-22n, written as decided).** The one who made the rule knew
that papers 9 and 12 had read mirrors beside user circuits. The rule's derivation used no past record's numbers. Only
nights after the declaration are counted.

**What it leans on.** No past record's numbers: only the two definitions above and the pure-shrink picture. The
picture is an assumption, the same one READ_LINE stands on; psf-verify's own caveat says it over-promises where the
error bends the pattern (`psf_verify.words.CAVEAT`), and the mirror's docstring says a mirror cancels some errors,
coherent ones in particular, so a healthy mirror can over-promise too. Papers 9 and 12 read the mirror against the
user circuits on past nights; this draft did not consult their numbers to choose the rule. The owner weighed this
on 2026-12-22 (decision 1 of 22n): the rule stands, with the line above on what its author knew.

The three sections above are as fez. The author of this draft knew, as for fez, that papers 9 and 12 had read mirrors
beside user circuits. **Before finishing this draft (2026-12-25) its author read the summary of fez's batch 1 of 10**
(home's handover of 2026-12-25; the scores themselves were not opened): A READS at 4 and 8 steps and DOES NOT READ at
12 steps (by 0.0014); the twin line SAYS READS for all three; the mirror line agrees with A for all three. Nothing in
this draft was chosen after that: the design is fez's; N and the way of running were decided by the owner on
2026-12-25 (below).

## Which nights

**Kingston-only nights:** a night that runs, on ibm_kingston, the small readout job and then the batch, nothing else.
This draft defines its own nights, so the batch here is the night's second job; fez's words "a third job of the night"
do not bind it (`notes/drafts_2026-12-25/verdict_nights/README.md`).
The readout job is read **beside only** (no word, no placement; its record is kept; the readout shares of the batch's
qubits are read beside later, by hand or by a tool written then: `tools/beside_shares.py` does not read the batch's
manifest, as the run script's dry run of 2026-12-25 showed); the batch does not depend on it: a readout job that is not sent or not collected does not stop the
batch. Every user circuit of those batches is counted, from the first kingston-only night after this draft is
declared; none is left out after its data. A batch whose check did not pass, or which was not sent or not collected,
counts no circuit and is written as such.

The batch: `gpu/ffxx91.py ... --n 33 --thetas 0.7853981633974483 --steps 4,8,12 --twin --sentinel-fallback same_qubits`
(XX chain, free fermions; 3 user circuits, each with floor, mirror and twin; one ring sentinel; 16 circuits; 4 000
shots). Answers written at build (`vt_answers.json`, `vt_answers_twin.json`) with their sha256 printed before sending.

**The queue rule, as fez:** before each job a fresh fetch reads kingston's queue; 4 or more pending jobs: that job is
not sent (at most 3 pending, `--max-pending 3`).

## When to give words, stop, or extend

- **N = 30** (decided 2026-12-25, as fez). Words are given once, when 30 user circuits have been counted (10
  batches), on exactly those 30, in the order of the nights. Until then every night's numbers are written without words.
- **No early stop on the data**, as fez.
- **Stop for other reasons only:** the batch cannot be built or checked on 3 nights in a row, or the owner ends the
  test; then the circuits counted so far are written without words, with the reason.
- **Extension:** none by this declaration; a longer run is a new declaration, counted apart.

## What is counted

As fez, on kingston's circuits only: for each verdict (twin, mirror) the four cells, the hit rate, the rate of trusted
wrongly among SAYS READS, the rate of thrown away wrongly among SAYS DOES NOT READ; SEs with circuits as the unit,
p = (x + 0.5) / (n + 1), SE = sqrt(p (1 - p) / n); the doing-nothing reference (the share that reads at all).
Beside, no word: the two verdicts' agreement; B; per night; **kingston against fez** (each device's rates and SEs
side by side, and their difference with its SE; no pooled rate, no word).

**SE at N = 15 and N = 30** (by the rule above):

| x of N | N = 30 | N = 15 |
|---|---|---|
| all (x = N) | p 0.984, SE 0.023 | p 0.969, SE 0.045 |
| about 90 % (27 of 30; 13 of 15) | p 0.887, SE 0.058 | p 0.844, SE 0.094 |
| half (15 of 30; 8 of 15) | p 0.500, SE 0.091 | p 0.531, SE 0.129 |

## Seconds and the free allowance

Try-build on the 2026-12-21 kingston record (`results/echo-night-2026-12-21/fetch_in/ibm_kingston`, fetched
2026-12-21 12:46 CET; `notes/drafts_2026-12-24d/`):
- the readout job: 2 circuits x 4 000 shots, formula 4.8 s, psf-os model 5.2 s;
- the batch: 16 circuits x 4 000 shots, formula 2.6 + 0.000269 x 16 x 4 000 = 19.8 s, psf-os model 20.9 s;
- **one kingston-only night: 24.6 s by the formula, 26.1 s by psf-os's model.** The formula is the project's usual
  one; it was not fitted to kingston separately. 推測（測っていない）: kingston's real charge is near it.

The free allowance (Open Plan, IBM's plans page as read 2026-12-23): about 10 minutes (600 s) per rolling 28 days, and
the time-limited extra of 180 minutes over 12 months that the project is using. N = 30 is 10 nights, about 246 s by
the formula (261 s by the model); N = 15 is 5 nights, about 123 s (about 130 s). Fez's ten nights alone, at about 62 s each on the
demon night's form, come to about 620 s; with kingston's 246 s, about 866 s. The 10 minutes of one 28-day window
cannot hold both counts, so they lean on the 180-minute extra (10 800 s). (2026-12-25: with the fez addendum, fez's
remaining nights may be readout-and-batch nights of about 24.6 s each, so fez's nine more nights come to about 221 s
and both counts together to about 467 s by the formula.) How much of the extra is left is not known at the workplace;
home reads it before declaring.

## Decided 2026-12-25 (the owner, morning; the three choices of 2026-12-24d, as home recommended)

1. **N = 30 on kingston**, the same N as fez, so both devices' rates have the same SE and the comparison beside reads
   cleanly; about 246 s by the formula over 10 nights.
2. **Kingston-only nights** (the readout job, then the batch): a stop on one device never touches the other, and the
   fez nights' scripts are not changed. Run script: `notes/drafts_2026-12-25b/run_vt_kingston.sh`.
3. **Declared now**, the demon night's words being out. Fez's batch 1 numbers were known when this was decided
   ("what its author knew", above): one circuit of three DOES NOT READ, and the twin line said READS for it. The
   workplace sees no way those numbers favour one N or one way of running; that is its own judgement, written here.

## Device procedure (rule 6, `notes/drafts_2026-12-24d/`, and on the newest record `notes/drafts_2026-12-25/`)

On the newest kingston record (the 2026-12-24 demon night's `fetch_in`, kingston 0 pending): PASS 8, FAIL 0, SKIPPED 6
(fetches, sends and scores), NOT REACHED 0 (`notes/drafts_2026-12-25/kingston_procedure_dry_1224.txt`).

Rule 6 on the 2026-12-21 record (`results/echo-night-2026-12-21/fetch_in`): the queue line stopped the procedure, as
it should: kingston had 10 pending jobs at that fetch, so nothing would have been sent (PASS 1, FAIL 1, SKIPPED 6, NOT
REACHED 6). Beside, on the newest kingston record whose queue held 3 or fewer (`results/qubit-first-2026-12-20/
fetch_in`, 0 pending): PASS 8, FAIL 0, SKIPPED 6, NOT REACHED 0; the readout job 2 circuits (model 5.2 s), the batch
16 circuits (model 20.9 s), `twin_check` and `hub_check` ALL PASS, answers sha256 aba52adf... and twin answers
027c6a99..., the same as fez's (the answers do not depend on the device).

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_kingston
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/readout_pre.py build OUT/fetch_in/$DEV/dev OUT/pre
python gpu/readout_pre.py check OUT/pre OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/pre/job ; python -m psf_os collect --job OUT/pre/job --wait-min 20
python gpu/readout_pre.py score OUT/pre
python gpu/daily_fetch.py OUT/fetch_in_vt
python gpu/ohm_ruler_dd.py queue OUT/fetch_in_vt/queue.json $DEV --max-pending 3
python gpu/ffxx91.py OUT/fetch_in/$DEV/dev OUT/vt OUT/vt_answers.json --n 33 --thetas 0.7853981633974483 --steps 4,8,12 --twin --sentinel-fallback same_qubits
python gpu/twin_check.py OUT/vt OUT/vt_answers_twin.json
python gpu/hub_check.py OUT/vt OUT/vt_answers.json --mps-steps 4
python -m psf_os submit --job OUT/vt/job ; python -m psf_os collect --job OUT/vt/job --wait-min 20
python gpu/verdict_night.py score OUT/vt OUT/vt_answers.json OUT/vt_answers_twin.json
```

The checks before sending are fez's (`twin_check.py`, `hub_check.py --mps-steps 4`, psf-os's build check inside
`ffxx91.py`); the readout job's check is `readout_pre.py check`. Run script: `notes/drafts_2026-12-25b/run_vt_kingston.sh`
(made from the demon night's script: its readout job and its third-job block with DEV=ibm_kingston; the readout job
beside only, the batch not depending on it, the queue rule before each job). Rule 6 and the script's dry run on the
2026-12-24 record: `notes/drafts_2026-12-25b/`. The batch's build now also writes the logical circuits into
`OUT/vt/logical/` (the tool fix of 2026-12-25); nothing under `runs/` or `job/` changes.

## Predictions

None.
