# DRAFT (not declared): making order locally, a Maxwell's demon with feed-forward, with an rz-sign test on qubit 90 riding, on ibm_fez (Heron)

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22g. Made from the demon draft
(`prereg/drafts-2026-12-07/demon_night.md`, kept unchanged) and the qubit-90 draft, form 2
(`prereg/drafts-2026-12-22e/q90_rz_ride_demon.md`, kept), with the owner's decisions of the morning of 2026-12-22
(the answers to 22e's [OWNER] points, `notes/drafts_2026-12-22e/demon_check.md`):

1. The demon draft's open marks are fixed at its values: theta = pi/4, pi/2, 3 pi/4, pi; phi = pi; 4 000 shots; no
   prediction.
2. B, A, C are re-placed (the 2026-12-08 placement 1, 2, 3 is given up), by the rule below: placement only, never a
   word.
3. The limits say that the words hold for those three qubits on that night only.
4. After the scores, a beside step (`tools/beside_shares.py`).
5. The OpenBLAS kernel line (below).
6. The qubit-90 test rides this night (form 2), 4 000 shots.

**Not declared.** Tools: `gpu/demon_night.py` (its build takes the rule's options since 2026-12-22g; without them it
builds as before), `gpu/demon_place.py` (the rule, new), `gpu/q90_rz.py` (2026-12-22e), with `gpu/hyp_common.py`,
`gpu/echo_night.py` (read only) and `gpu/readout_pre.py`. Run script: `notes/drafts_2026-12-23/run_demon_q90_vt.sh` (2026-12-23; it also carries the third job of
`prereg/drafts-2026-12-22l/verdict_accuracy.md`, a separate declaration, sent after this night's two jobs; a stop of
that job leaves this night's jobs untouched; `notes/drafts_2026-12-22g/run_demon_q90.sh` is kept). The
record is physics only: "with this circuit, this number".

## Placement of the demon part (the rule of `notes/drafts_2026-12-22g/README.md`, committed before it was run; its wording made exact on 2026-12-22i, the content unchanged)

On the first fetch's device record:

1. List every ordered triple (B, A, C) of three different qubits with A coupled to B and to C by working couplers, and
   none of the three a failed qubit. A coupler is one undirected edge: written [a, b] or [b, a] in the record, it is the
   same single coupler. The working couplers are the record's couplers less those on its `failed_couplers` list.
2. Drop a triple when
   - any of its qubits is on the low list of the 2026-12-21 readout job (`results/echo-night-2026-12-21/pre/readout.json`,
     smaller share below 0.90: 1, 65, 83, 102, 113, 148), or was not measured by that job;
   - B-A or A-C is an edge of the avoid list of 2026-12-12 (`results/edge-repeat-F-2026-12-12/edges/avoid_edges.json`)
     or of the avoid list of 2026-12-18 (`results/avoid-pays-2026-12-18/avoid_edges_e.json`): every edge of both lists,
     whatever its reasons (59 edges together);
   - any of its qubits is a qubit of the qubit-90 part (its chain; that part is built first).
3. Order the triples left by (B, A, C) as integers, B first, then A, then C (the smallest B first; among equal B, the
   smallest A; among equal B and A, the smallest C), and take the first.

**On the 2026-12-21 record:** 472 triples listed; 414 left after the readout step; 226 after the avoid lists; 190 after
the qubit-90 part (chain 84..95). **B, A, C = 2, 3, 4.** The next ones left: (2, 3, 16), (3, 4, 5), (3, 16, 23). An
independent count over all qubit triples gave the same 472 and the same first triple. The readout shares of 2, 3, 4 on
2026-12-21 are set beside only and chose nothing beyond the 0.90 line. When the night's record gives another triple
(a qubit or coupler failed that night), the night's holds; the run script writes beside whether it is the same as
2, 3, 4 (`placement_vs_expected.txt`), and a difference does not stop the night.

## The demon part (8 circuits)

Three qubits B - A - C, A in the middle, coupled to both:

1. A disordered on purpose: rx(theta) on A.
2. B reads A: a CNOT A -> B, then B measured mid-circuit (the record).
3. Arm FF: if B read 1, x on A (an if_else on the record). Arm record-only: nothing.
4. A used: a controlled ry(phi) from A on C, so C stays |0> only if A really is |0>. A and C measured.

Noise-free, C is |0> on every shot in the FF arm; in the record-only arm it reads 1 with probability
P(B = 1) sin^2(phi / 2), and processing the records afterwards cannot restore those shots (it can only drop them). The
ceiling without dropping shots is 1 - P(B = 1) sin^2(phi / 2). theta = pi/4, pi/2, 3 pi/4, pi; phi = pi; two arms
each: 8 circuits x 4 000 shots.

- Exact values per circuit (P(B = 1), P(A = 0) before and after, P(C = 0), the ceiling) in `answers.json` with sha256
  (on the 2026-12-21 record, at 2, 3, 4: sha256 a5e98b0a97f98162...).
- Check: the gate set (if_else allowed), 3 CZ per circuit, the feed-forward in the FF arm only, the time grid, only
  the three qubits and working couplers, no CZ on any edge of the two avoid lists, and the order of the classical bits
  (one register, c[0] = B mid-circuit, c[1] = A, c[2] = C; a key reads "C A B"; noise-free runs on the Aer and the
  join_data paths read through the score's parser give the exact values, and a backward reading fails on the FF arm:
  the demon draft's section on the bit order holds unchanged). On the 2026-12-21 record: 8 of 8 PASS.

## The qubit-90 part (19 circuits)

### Where it comes from (read after the data)

On the echo night of 2026-12-21 (`results/echo-night-2026-12-21/`), the depth-1 rz insertions on qubit 90, the
chain's middle, read at or above the exact R at every eps; the night's own readout job does not carry the small-eps
ones (`notes/echo_beside_2026-12-22/`, beside, not declared). **This pattern was read after that night's data were
seen.** It is the reason for the test and cannot be the ground of a prediction; none is made.

### Question and circuits

On chain 84..95 of ibm_fez, does an rz insertion of eps on qubit 90 return the circuit differently from the same
insertion of -eps? And on its chain neighbours 89 and 91?

- The echo night's depth-1 circuit on its chain (`echo_night.py`'s `logical`: U of seed 20261207, a barrier, rz(eps)
  on one qubit, a barrier, U-dagger, all 12 chain qubits measured), placed as the echo night was placed
  (`--avoid results/edge-scan-2026-12-07/avoid_edges.json --start-at 84`: chain 84..95).
- Insertion on 89, 90 or 91; eps = +pi/16, -pi/16, +pi/8, -pi/8, +pi/4, -pi/4; and the plain mirror (eps = 0):
  3 x 6 + 1 = 19 circuits x 4 000 shots.
- Noise-free, P(all 0 | +eps) = P(all 0 | -eps) exactly (|<psi| Rz(eps) |psi>|^2 = cos^2(eps/2) + sin^2(eps/2)
  <Z_j>^2 is even in eps).
- Exact P(all 0) and <Z> per circuit in `answers.json` with sha256 (2026-12-21 record: 5d20e91cf55d3218...). `check`:
  the gate set; 22 CZ per circuit; the time grid; only chain qubits and working couplers; no CZ on an avoided edge;
  the noise-free circuit gives the answers; the exact difference between the two signs is 0 (at most 6.7e-16).
  On the 2026-12-21 record: 19 of 19 PASS.

## The reading (fixed before the data; binomial SEs, 2 SE)

- **DQ-1**, the demon part, per theta: P(C = 0) in the FF arm against the record-only arm's ceiling
  1 - P(B = 1) sin^2(phi / 2) (P(B = 1) from that arm's own record): **BEYOND THE CEILING** above it by more than
  2 SE, **NOT BEYOND** otherwise. Four words.
- **QR-1**, the qubit-90 part, per place (89, 90, 91) and |eps| (pi/16, pi/8, pi/4): D = P(all 0 | +eps) -
  P(all 0 | -eps), SE = the two binomial SEs in quadrature. **+ SIGN** when D > 2 SE, **- SIGN** when D < -2 SE,
  **NO SIGN SEEN** otherwise. The exact D is 0 in every cell. Nine words.
- Beside, no word: the demon's A order before (exact) and after (FF arm) and the record's entropy h(P(B = 1)) in bits;
  per place, the mean D over the three |eps| and its SE, and R = P / P(eps = 0) of every q90 circuit; the readout
  shares of both parts' qubits from the small readout job (`tools/beside_shares.py`, run by the run script after the
  scores: once with the demon part's manifest, once with the qubit-90 part's).
- Scores on made-up counts (never a result) run end to end through the joined job (below).

## Predictions

None. The demon part: none until the feed-forward nights are read for this form (the owner's decision 1 of
2026-12-22: no prediction). The qubit-90 part: the pattern that prompts it was read after the echo night's data.

## The joined job

Both parts are built on the first fetch's record, each checked by its own tool, then joined into one job by
`q90_rz.py ride` (the demon part first). After collect, `q90_rz.py score OUT/q90 --unride OUT/ride OUT/demon` writes
each part's raw counts back into its own folder, in the shape its own scorer reads, then scores the qubit-90 part; the
demon part is then scored by its own tool. psf-os takes one shot count per job: 4 000 for both parts. On made-up counts
(never a result) both parts' `score.json` after the unride are byte for byte the same as each part scored on its own.

## Device procedure (form B: the small readout job first; rule 6 run 2026-12-22 on the 2026-12-21 record, `notes/drafts_2026-12-22g/`)

The small readout job runs first (`gpu/readout_pre.py`): it is built and checked on the first fetch, sent, collected
and scored; a second fetch reads the queue again before the main job, which is built on the first fetch's device
record. The readout job is used for no word and no placement: its shares are only set beside. No main job when the
readout job did not run or was not collected. At most 3 pending jobs on ibm_fez at each fetch, or no job.

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/readout_pre.py build OUT/fetch_in/$DEV/dev OUT/pre
python gpu/readout_pre.py check OUT/pre OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/pre/job ; python -m psf_os collect --job OUT/pre/job --wait-min 20
python gpu/readout_pre.py score OUT/pre
python gpu/daily_fetch.py OUT/fetch_in_main
python gpu/ohm_ruler_dd.py queue OUT/fetch_in_main/queue.json $DEV --max-pending 3
python gpu/q90_rz.py build OUT/fetch_in/$DEV/dev OUT/q90
python gpu/q90_rz.py check OUT/q90 OUT/fetch_in/$DEV/dev
python gpu/demon_night.py build OUT/fetch_in/$DEV/dev OUT/demon --place-readout results/echo-night-2026-12-21/pre/readout.json --place-avoid results/edge-repeat-F-2026-12-12/edges/avoid_edges.json --place-avoid results/avoid-pays-2026-12-18/avoid_edges_e.json --place-not-on OUT/q90
python gpu/demon_night.py check OUT/demon OUT/fetch_in/$DEV/dev
python gpu/q90_rz.py ride OUT/demon OUT/q90 OUT/ride OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/ride/job ; python -m psf_os collect --job OUT/ride/job --wait-min 20
python gpu/q90_rz.py score OUT/q90 --unride OUT/ride OUT/demon
python gpu/demon_night.py score OUT/demon
```

The run script also writes, beside: the comparison of the night's B, A, C with 2, 3, 4 after the demon part's check;
`tools/beside_shares.py OUT/pre/readout.json OUT/demon/job/manifest.json` and the same with
`OUT/q90/job/manifest.json` after the scores. **The OpenBLAS kernel:** the run script exports
`OPENBLAS_CORETYPE=Haswell` before any Python line and stops when numpy's OpenBLAS reports another kernel (the owner's
decision 1 of 2026-12-18: home and the workplace build the same bytes); it writes the kernel and the versions into
`versions.txt`.

## Seconds

Readout job 4.8 s. The joined job: 27 circuits x 4 000 shots, **31.7 s by the formula** (psf-os model 33.1 s): the
demon part 11.2 s (11.9 s) and the qubit-90 part 20.5 s. With fez's 2 s margin per job, about 40.5 s for the night.
The formula holds no time for the demon's mid-circuit measurement and conditional (guess, not measured: small next to
4 000 shots).

## Limits

The demon part: three qubits (2, 3, 4 on the 2026-12-21 record, or the night's triple by the rule), one device, one
night; **its words hold for those three qubits on that night only** (the 2026-12-20 lesson: one placement's binomial
SEs carry no spread from one placement to another). A "beyond the ceiling" word says the conditional acted within the
circuit; it is no statement about thermodynamics beyond the counts.

The qubit-90 part: one chain, one device, one night; three places and three magnitudes; its words hold for chain
84..95 on that night only. A sign says the device returns +eps and -eps differently at that place on that night;
which error makes it is not named by this test.

The two parts share the job, not the qubits. The verdict-accuracy batch of the same night is a job of its own (its
chain and sentinel overlap the qubit-90 chain and the demon's qubits 3 and 4 on the 2026-12-21 record, so it cannot
share this job); it is declared and scored apart. The tools' records name the draft each tool was written for
(`prereg/drafts-2026-12-07/demon_night.md`, `prereg/drafts-2026-12-22e/q90_rz_alone.md`); when declared under
another name, the records keep those names, as the echo night's did.
