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

## Results (run after the conditions above were committed)

| condition | result | file |
|---|---|---|
| D1 deep wall builds | `--steps 0,1,2,3,4,5`, the tool unchanged: 12 circuits, 12 of 12 PASS; 330 CZ at t = 5 XXZ (60 on one qubit at most); exact d 0, 0, +0.2500, +0.4219, +0.7764, +1.0163 (t = 0 to 5); 15.5 s by the formula, 17.5 s with the margin, the readout job 4.8 s. **PASS** | `try_build_deep_wall_2026-12-18.txt` |
| D2 deep wall reading on made-up counts | WQ-1 per t; the beside lines print (d over the exact d; t = 0's M beside the left-half readout sum, 0.054 on the 2026-12-17 readout job, the home VS's number). **PASS** | the same file |
| D3 rule 6, deep wall | 13 lines, PASS 7, FAIL 0, SKIPPED 6. **PASS** | `procedure_dry_2026-12-18b.txt` |
| T1 identity arm | every identity circuit acts as its plain circuit (check); its length equals the twirled copy's on every block: 1 803 dt both, plain 1 875 dt (64 of 64 at K = 16, 128 of 128 at K = 32). **PASS** | `try_build_twirl2_2026-12-18.txt` |
| T2 twirl 2 builds | K = 16 x 500: 192 of 192 PASS, 28.4 s (30.4); K = 32 x 500: 384 of 384, 54.2 s (56.2); K = 32 x 250: 384 of 384, 28.4 s (30.4). Beside: at K = 16 the plain and twirled circuits are gate for gate the 2026-12-17 night's (64 of 64 each; that job was built at home). **PASS** | the same file |
| T3 twirl 2 reading on made-up counts | TW-1, TW-2, the four beside changes, identity D, the candidate TW-3a/b and, at K = 32, the Pauli line all print. **PASS** | the same file |
| T4 rule 6, twirl 2 | 13 lines, PASS 7, FAIL 0, SKIPPED 6. **PASS** | `procedure_dry_2026-12-18b.txt` |
