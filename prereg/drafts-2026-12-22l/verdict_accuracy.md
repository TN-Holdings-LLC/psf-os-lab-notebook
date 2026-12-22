# DRAFT (not declared): does the checks' verdict come true? Counted on coming nights, declared before

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22l, item 1, changed on 2026-12-22m
after the owner's decisions of the same afternoon: the measure is **A** (psf-verify 0.1.1's READS); nights by **(c)**
(twins added to coming nights; the count declared before their data); a **mirror verdict fixed now** and counted beside
the twin verdict; the past records set beside as retrospective, without words. **Not declared.** No raw counts or
scores of any record were opened for this draft.

## Question

On coming nights, where a user circuit with an exact answer runs in the same job as its floor, mirror and Clifford
twin, does the verdict made from the check circuits alone say correctly whether the user circuit reads?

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

**What it leans on.** No past record's numbers: only the two definitions above and the pure-shrink picture. The
picture is an assumption, the same one READ_LINE stands on; psf-verify's own caveat says it over-promises where the
error bends the pattern (`psf_verify.words.CAVEAT`), and the mirror's docstring says a mirror cancels some errors,
coherent ones in particular, so a healthy mirror can over-promise too. Papers 9 and 12 read the mirror against the
user circuits on past nights; this draft did not consult their numbers to choose the rule. Whether the rule was in
effect chosen with that past knowledge is for the owner to weigh ([OWNER] 1).

## Which nights

Coming nights that carry the batch of `notes/drafts_2026-12-22m/twin_ride_proposal.md` (user circuits with floor,
mirror and twin in one job, answers written at build), from the first such night after this draft is declared. Every
user circuit of those batches is counted; none is left out after its data.

## What is counted

For each verdict (twin, mirror) separately, on the same circuits:
- the four cells: SAYS READS and READS (hit), SAYS READS and DOES NOT READ (trusted wrongly), SAYS DOES NOT READ and
  DOES NOT READ (hit), SAYS DOES NOT READ and READS (thrown away wrongly);
- the hit rate, the rate of trusted wrongly among SAYS READS, the rate of thrown away wrongly among SAYS DOES NOT
  READ; SEs with circuits as the unit, p = (x + 0.5) / (n + 1), SE = sqrt(p (1 - p) / n);
- the doing-nothing reference: the share of user circuits that read at all (what trusting every result gets right).
- Beside, no word: the two verdicts' agreement with each other; per night and per device; B.
- Words only when [OWNER 2: N] circuits are pooled; until then, the numbers are written without words.

## Retrospective (beside only; no words)

The past records were read in papers 9 and 12 before this draft; they are set beside, marked **retrospective**, and
are never pooled with the coming nights.
- 2026-11-13 (`results/twin-2026-11-13`, ibm_marrakesh, 6 user circuits with twins): both verdicts and A, the four
  cells for each.
- The 44 nights with user circuits and mirrors (2 156 user circuits, listed from run-record names in
  `notes/drafts_2026-12-22l/README.md`): the mirror verdict and A where the night holds answers and floors; the night
  list and the circuits left out (no answers, no floor) written before the count.
- Not counted yet: the count is a later, separate step, after this draft is declared.

## Predictions

None.

## [OWNER]

1. Whether the mirror rule above may stand although papers 9 and 12 have read mirrors against user circuits (the rule
   was derived from definitions, not fitted; but the author knew those papers existed).
2. N, the number of pooled coming circuits before words are given (for example 30, about 10 nights at 3 a night).
3. The way twins reach the coming nights (`twin_ride_proposal.md`: a third job on the same night, proposed).

## Skeleton

`notes/drafts_2026-12-22l/verdict_accuracy_skel.py` (made-up cards only; never a result).
