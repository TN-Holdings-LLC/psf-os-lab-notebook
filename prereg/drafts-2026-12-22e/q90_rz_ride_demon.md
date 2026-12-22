# DRAFT (not declared): a sign to an rz insertion on qubit 90? (form 2, riding the demon night), ibm_fez

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22e, item 2; the owner's decision of
the same morning (after the detection night, a small declared test; no prediction; the reading fixed before the data;
if possible riding the next night). Tool: `gpu/q90_rz.py` (new; `gpu/echo_night.py` imported read only). Two forms are
drafted; the owner chooses one after the detection night: form 1 runs alone (`prereg/drafts-2026-12-22e/q90_rz_alone.md`).

## Where it comes from (read after the data)

On the echo night of 2026-12-21 (`results/echo-night-2026-12-21/`), the depth-1 rz insertions on qubit 90, the chain's
middle, read at or above the exact R at every eps; the night's own readout job does not carry the small-eps ones
(`notes/echo_beside_2026-12-22/`, beside, not declared). **This pattern was read after that night's data were seen.**
It is the reason for the test and cannot be the ground of a prediction; none is made.

## Question

On chain 84..95 of ibm_fez, does an rz insertion of eps on qubit 90 return the circuit differently from the same
insertion of -eps? And on its chain neighbours 89 and 91?

## Circuits (19 in the q90 part)

- The echo night's depth-1 circuit on its chain (`echo_night.py`'s `logical`: U of seed 20261207, a barrier, rz(eps) on
  one qubit, a barrier, U-dagger, all 12 chain qubits measured), placed as the echo night was placed (`--avoid
  results/edge-scan-2026-12-07/avoid_edges.json --start-at 84`: chain 84..95, the owner's decision of 2026-12-08).
- Insertion on 89, 90 or 91; eps = +pi/16, -pi/16, +pi/8, -pi/8, +pi/4, -pi/4; and the plain mirror (eps = 0):
  3 x 6 + 1 = 19 circuits x 4 000 shots.
- Noise-free, P(all 0 | +eps) = P(all 0 | -eps) exactly: |<psi| Rz(eps) |psi>|^2 = cos^2(eps/2) + sin^2(eps/2) <Z_j>^2
  is even in eps for any state psi = U|0>. A coherent Z-type error at the insertion point, of either sign, makes the
  two differ, with a sign.

## Answers, check

- Exact P(all 0) and <Z> per circuit (state vector on the chain) in `answers.json` with its sha256, written at build.
  On the 2026-12-21 record: the eps = 0 answer equals the echo night's `echo_t1_none_none_e0`, and +pi/16 on 90 equals
  the echo night's `echo_t1_rz_middle_e1o16`.
- `check`: the gate set; CZ 22 per circuit (2 t (n - 1)); the time grid; only chain qubits and working couplers; no CZ
  on an avoided edge; the noise-free circuit gives the answers' P(all 0) (to 1e-9); and the exact difference between
  the two signs is 0 for every place and eps (largest 6.7e-16 on the 2026-12-21 record).

## The reading (fixed before the data; binomial SEs, 2 SE)

- **QR-1**, per place (89, 90, 91) and |eps| (pi/16, pi/8, pi/4): D = P(all 0 | +eps) - P(all 0 | -eps), SE = the two
  binomial SEs in quadrature. **+ SIGN** when D > 2 SE, **- SIGN** when D < -2 SE, **NO SIGN SEEN** otherwise. The
  exact D is 0 in every cell. Nine words.
- Beside, no word: per place, the mean D over the three |eps| and its SE; R = P / P(eps = 0) of every circuit; the
  readout shares of the chain from the small readout job (`tools/beside_shares.py`).
- The words hold for chain 84..95 on that night only (the 2026-12-20 lesson: one placement's binomial SEs carry no
  spread from one placement to another).

## Predictions

None. The pattern that prompts the test was read after the echo night's data.

## Riding the demon night (form 2)

The q90 circuits go into the demon night's job (`prereg/drafts-2026-12-07/demon_night.md`, its tool
`gpu/demon_night.py` unchanged): both are built on the first fetch's record, each checked by its own tool, then joined
into one job by `q90_rz.py ride`. After collect, `q90_rz.py score OUT/q90 --unride OUT/ride OUT/demon` first writes each
part's raw counts back into its own folder, in the shape its own scorer reads, then scores the q90 part; the demon
part is then scored by its own tool. psf-os takes one shot count per
job, so the q90 part takes the demon's 4 000.

On made-up counts (never a result) the joined job's counts, written back, scored the same as each part on its own
(`score.json` byte for byte, both parts).

## Device procedure (form B: the small readout job first; rule 6 run 2026-12-22 on the 2026-12-21 record, `notes/drafts_2026-12-22e/`)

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
python gpu/demon_night.py build OUT/fetch_in/$DEV/dev OUT/demon --avoid results/edge-scan-2026-12-07/avoid_edges.json
python gpu/demon_night.py check OUT/demon OUT/fetch_in/$DEV/dev
python gpu/q90_rz.py build OUT/fetch_in/$DEV/dev OUT/q90
python gpu/q90_rz.py check OUT/q90 OUT/fetch_in/$DEV/dev
python gpu/q90_rz.py ride OUT/demon OUT/q90 OUT/ride OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/ride/job ; python -m psf_os collect --job OUT/ride/job --wait-min 20
python gpu/q90_rz.py score OUT/q90 --unride OUT/ride OUT/demon
python gpu/demon_night.py score OUT/demon
```

Beside, no word: after the scores, the run script runs `python tools/beside_shares.py OUT/pre/readout.json
OUT/demon/job/manifest.json` and the same with `OUT/q90/job/manifest.json`. Haswell, the kernel check and
`versions.txt` as every run script since 2026-12-18.

## Seconds

Readout job 4.8 s; the joined job 27 circuits x 4 000 shots, 31.7 s by the formula (psf-os model 33.1 s), against the
demon alone 11.2 s: the q90 part adds 20.5 s. With fez's 2 s margin per job, 40.5 s. The formula holds no time for the
demon's mid-circuit measurement and conditional (as its draft says).

## What the demon draft itself still holds open

This form takes the demon draft as it stands; its own open points (`notes/drafts_2026-12-22e/demon_check.md`) are
the owner's, and riding does not change them. If the demon night is changed or stops, form 1 runs alone instead.

## Limits

One chain, one device, one night; three places and three magnitudes. A sign says the device returns +eps and -eps
differently at that place on that night; which error makes it is not named by this test. The q90 part shares the job,
not the qubits, with the demon (chain 84..95 against qubits 1, 2, 3).
