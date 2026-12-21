# Where running backwards stops returning, a Loschmidt echo on a chain of ibm_fez (Heron)

Workplace Claude, 2026-12-07; author The Architect. Home's handover of 2026-12-07, item 6-1.
Revised 2026-12-21 (home's instruction of 2026-12-21c, item 1) from `prereg/drafts-2026-12-07/echo_night.md`, which is
kept: the owner's decisions of 2026-12-21 (00:56 CET) are written in (10: the chain stays 84..95; 11: the limit of the
words; 12: the chain qubits' readout shares beside; 13: the kernel line), and the open choices' marks are removed (the
owner took the draft's values). Tool: the new `gpu/echo_night.py` (with `gpu/hyp_common.py`); no declared tool is changed.
The record is physics only: "with this circuit, this number". No other reading is written here or in a paper.

Declared by home on 2026-12-21 from `prereg/drafts-2026-12-21/echo_night.md` (kept), in the notebook commit that adds
this file. Run script: `notes/drafts_2026-12-21c/run_echo.sh`. psf-os 0.4.1, psf-verify 0.1.0, qiskit 2.6.x.

## Circuits (50 on the defaults)

- **Placement re-chosen 2026-12-08** (home's instruction of 2026-12-08, item 2): `--avoid results/edge-scan-2026-12-07/avoid_edges.json`, the edges of the
  2026-12-07 edge scan with reason (a) NEGATIVE AT K, (b) the top quarter by d or (c) touching a qubit whose <Z> at
  k = 0 was below 0.5 (20, 49, 57, 82, 149). (c) is a rule added after the data were seen, for placement only, never a
  word of this draft. chain_of's rule with no bond on a listed edge: on the 2026-12-07 fez record, physical 83 to 94
  from qubit 0.
  Qubit 83 is the one whose own <Z> fell on 82-83 (0.71 to -0.32, home's note); 82-83 is avoided (c), and 83-84 read
  NO FALL SEEN (d +0.017, SE 0.009). **The owner's decision (2026-12-08): the chain is 84..95** (`--start-at 84`: the same rule, the scan
  beginning at qubit 84). 83 read about +0.70 already at k = 0 (the workplace VS, return 30).

- Chain: the first run of 12 consecutive working qubits on working couplers in the night's record (on the 2026-12-04
  fez record: physical 0 to 11). The length is 12 (up to 20 keeps the answers exact by a state vector).
- U(t): t layers of rx(a_i) and rz(b_i) on every qubit (fixed angles, seed 20261207), CZ on the even bonds, CZ on the
  odd bonds. Circuit: U(t), barrier, R(eps) on one qubit j, barrier, U(t)-dagger, every chain qubit measured. Written
  in the device's gates by Qiskit's BasisTranslator alone (no optimisation pass, so U and U-dagger never cancel; the
  check counts the CZ: 2 t (n - 1)).
- Steps (the owner, 2026-12-07: pi/2 and pi added): depths t = 1, 3; eps = 0, pi/32, pi/16, pi/8, pi/4, pi/2, pi; axes
  rz and rx; places the chain's end and middle. eps = 0 once per depth (the plain mirror). 2 x (1 + 6 x 2 x 2) = 50
  circuits.
- The exact returns: at pi/4 only down to 0.85 to 0.89 (depth 3), at pi/2 0.50 to 0.91 (depth 1) and 0.50 to 0.64
  (depth 3), at pi 0.001 to 0.81 (depth 1) and 0.001 to 0.27 (depth 3). At 2 000 shots the SE of R is about 0.04 (on
  the made-up dry run): the small steps may not separate from eps = 0; pi/2 and pi do.

## Answers, check, seconds

- Exact P(all 0) and <Z> per qubit per circuit (state vector on the chain), written at build to `answers.json` with
  its sha256 (to be sealed as the declaration says).
- Check (every circuit): the gate set; the CZ count 2 t (n - 1); the time grid; only chain qubits and working
  couplers; the noise-free circuit gives the answers' P(all 0) (to 1e-9). On the 2026-12-04 record: 50 of 50 PASS.
  Planted faults each FAIL: a CZ removed, an h, a CZ on an uncoupled pair, a qubit off the chain.
- 50 circuits x 2 000 shots: 29.5 s by 2.6 + 0.000269 x circuits x shots (no delay; psf-os model 31.8 s).

## Predictions

None: no earlier record holds these circuits.

## The reading (fixed before the data; binomial SEs, 2 SE)

- Per (depth, axis, place, eps > 0): R = P(all 0) / P(all 0) of the same depth's eps = 0 circuit (device), against
  R_exact. **FOLLOWS THE EXACT** when |R - R_exact| <= 2 SE (SE of R by the delta method); **BELOW THE EXACT** or
  **ABOVE THE EXACT** otherwise.
- Beside, no word: per qubit, <Z>(eps) - <Z>(0), device and exact, inside the insertion's light cone at depth t
  (|i - j| <= 2 t) and outside it (where the exact change is 0).
- Beside, no word (the owner's decision 12 of 2026-12-21): the chain qubits' P(0 | |0>) and P(1 | |1>) from the small
  readout job, and the chain qubits whose smaller share is below 0.90 (`tools/beside_shares.py`). On the 2026-12-20
  fez record's readout job qubit 87 was below 0.90 (0.876 / 0.856); the chain stays 84..95 (the owner's decision 10).
- Score on made-up counts (exact <Z> x 0.85^depth, qubits independent) runs end to end; made-up counts are never a result.

## Device procedure (form B, the owner's decision E of 2026-12-17 03:25 CET; rule 6 run 2026-12-21 on the 2026-12-20 fez record, `notes/drafts_2026-12-21c/`)

The small readout job runs first (`gpu/readout_pre.py`, as in the wall, twirl and G and Q drafts): it is built and
checked on the first fetch, sent, collected and scored; a second fetch reads the queue again before the main job,
which is built on the first fetch's device record. The readout job is used for no word and no placement: the readout
shares of the night's own qubits (from `OUT/pre/readout.json`) are only set beside the night's numbers. No main job
when the readout job did not run or was not collected. The draft's earlier procedure (one job) is kept below it for
the record.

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
python gpu/echo_night.py build OUT/fetch_in/$DEV/dev OUT/echo --avoid results/edge-scan-2026-12-07/avoid_edges.json --start-at 84
python gpu/echo_night.py check OUT/echo OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/echo/job ; python -m psf_os collect --job OUT/echo/job --wait-min 20
python gpu/echo_night.py score OUT/echo
```

Beside, no word: after the score, the run script runs `python tools/beside_shares.py OUT/pre/readout.json
OUT/echo/job/manifest.json` (undeclared, reads only; as the 2026-12-18 drafts name `tools/night_beside.py` outside the
procedure's block).

The run script (`notes/drafts_2026-12-21c/run_echo.sh`) exports `OPENBLAS_CORETYPE=Haswell` before any Python line,
reads the kernel numpy's OpenBLAS reports and stops on any other, and writes `openblas_coretype:` and
`openblas_kernel:` into versions.txt (the owner's decision 1 of 2026-12-18: home and the workplace build the same bytes
with the Haswell kernel; decision 13 of 2026-12-21).

The earlier procedure, one job (rule 6 run 2026-12-08 on the 2026-12-07 fez record, `notes/drafts_2026-12-08c/`):

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/echo_night.py build OUT/fetch_in/$DEV/dev OUT/echo --avoid results/edge-scan-2026-12-07/avoid_edges.json --start-at 84
python gpu/echo_night.py check OUT/echo OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/echo/job ; python -m psf_os collect --job OUT/echo/job --wait-min 20
python gpu/echo_night.py score OUT/echo
```

Try-build and the dry run of score: `notes/drafts_2026-12-07/hypotheses_try_build.txt`.

## Limits

One chain, one device, one night; the light-cone count (2 t) is the brickwork's own bound, not the device's. The words
hold for chain 84..95 on that night only (the owner's decision 11 of 2026-12-21): the binomial SEs carry no spread from
one placement to another (on 2026-12-20 the chains' spread was larger than the shot SE), so no word is read beyond
this chain.
