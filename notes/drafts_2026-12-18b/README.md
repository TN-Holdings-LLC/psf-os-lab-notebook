# Two new nights for after the demon, drafts (workplace, 2026-12-18)

Home's instruction of 2026-12-18, item 2 (not urgent): (c) the deep wall and (d) twirl 2. Drafts
`prereg/drafts-2026-12-18/deep_wall.md` and `prereg/drafts-2026-12-18/twirl_arrow2.md` (not declared). Versions:
psf-os 0.4.1 (e617126), psf-verify 0.1.0, qiskit 2.6.2. No declared tool and no record is changed:
`gpu/wall_night.py` and `gpu/twirl_arrow.py` are used as they are (twirl 2's new tool imports twirl_arrow).
Device record for the checks: `results/wall-night-2026-12-17/fetch_in` (the 2026-12-17 fez record).

The pass conditions below were written and committed before the drafts and before the new tool were written.

## Pass conditions

- **D1, the deep wall builds with the declared tool unchanged.** `gpu/wall_night.py build ... --steps 0,1,2,3,4,5`
  (the 2026-12-17 options otherwise): 12 circuits, check 12 of 12 PASS; the CZ count of t = 5 XXZ is 330; the exact
  M per chain and the exact d per t are written in the draft from the build's answers.json.
- **D2, the deep wall's reading runs end to end** on made-up counts (`wall_night.py fake`, never a result): WQ-1 per
  t, and the beside lines (d over the exact d; t = 0's M beside the readout job's left-half error sum) print.
- **D3, rule 6** on the deep wall draft: no line FAIL.
- **T1, twirl 2's third arm.** The identity arm is `twirl_arrow.twirled` with every Pauli pair (I, I): the same
  insertion and the same one-qubit merging, no Pauli. Pass: noise free, every identity circuit is the same operation as
  its plain circuit (P(all 0) = 1 on F then B, as for plain and twirled); its length in dt equals the twirled copy's of
  the same block on every block, or every difference is listed.
- **T2, twirl 2 builds** at K = 16 x 500 shots and at K = 32 (500 and 250 shots): check PASS on every circuit; seconds
  by the formula and with fez's 2 s margin.
- **T3, twirl 2's reading runs end to end** on made-up counts (never a result): the declared words of TW-1 and TW-2 as
  in the 2026-12-17 declaration, the beside changes plain -> twirled and identity -> twirled of P_F and P_B, and the
  [OWNER] candidate word for the third arm.
- **T4, rule 6** on the twirl 2 draft: no line FAIL.
