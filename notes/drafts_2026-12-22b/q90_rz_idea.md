# Idea, not declared: does a small coherent Z error sit on or next to qubit 90? (2026-12-22b)

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22b, item 3: one page, no
declaration; the owner decides after the detection night whether it is made at all.

## What prompts it (beside, not declared)

On the echo night of 2026-12-21 (`notes/echo_beside_2026-12-22/`), the depth-1 rz insertions on qubit 90 read at or
above the exact R at every eps (+0.15 to +2.70 SE), and readout alone does not carry the three small-eps ones. At
depth 3 the pattern is absent. 推測（測っていない）: a coherent Z-type error near 90 that an rz of the inserted sign
partly undoes.

## The test, in one paragraph

The same depth-1 echo circuit on the same chain 84..95 (`gpu/echo_night.py`'s U, unchanged), with the rz insertion
at both signs: eps = +pi/16, +pi/8, +pi/4 and -pi/16, -pi/8, -pi/4, on qubit 90 and, as the comparison, on its chain
neighbours 89 and 91; and the plain mirror (eps = 0). 3 places x 6 eps + 1 = 19 circuits x 2 000 shots: 2.6 +
2.69e-4 x 19 x 2 000 = 12.8 s by the formula, with the small readout job first (form B, 4.8 s).

## The reading it would need (to be fixed before any data, if made)

- Per place and |eps|: A = R(+eps) - R(-eps), SE from the two binomial SEs (and, after 2026-12-20, the words limited
  to this chain and night). Without a coherent Z error the exact A is 0 for an rz insertion of either sign
  (to be checked from the exact answers when built); a coherent error of one sign makes A of one sign.
- A word per place: + SIGN / - SIGN / NO SIGN SEEN at 2 SE; beside, the same on 89 and 91.
- No prediction now; the echo night's pattern was read after the data, so it cannot be a prediction's ground.

## Open points [OWNER]

1. Whether to make it at all, and when (after the detection night, before or after demon).
2. Whether the plain idle check (an X90 - wait - X90 Ramsey on 90 with 89 and 91 in |0> and in |1>) should replace or
   join it; it measures a ZZ-type phase more directly but is a new circuit family.
