# DRAFT (not declared): Twirl 2: question 3's mirrors plain, merged with no Pauli ("identity") and twirled, in one job on ibm_fez, declared [DATE]

Workplace Claude, 2026-12-18; author The Architect. Home's instruction of 2026-12-18, item 2 (d), from the twirl
declaration of 2026-12-17 (`prereg/twirl_arrow_2026-12-17.md`, e7c78eba; the night's record
`results/twirl-arrow-2026-12-17/`). For after the deep wall (the order of nights, the owner, 2026-12-17). **Not
declared.** The owner's decision of 2026-12-18 (01:31 CET) written in: K = 32 x 250 shots, TW-3a and TW-3b as words,
and OpenBLAS's Haswell kernel for the build (`OPENBLAS_CORETYPE=Haswell`, set by the run script). Declared by home on
[DATE] at notebook commit [COMMIT]. Tool:
`gpu/twirl_arrow2.py` (new; it imports `gpu/twirl_arrow.py`, which is not changed) with `gpu/arrow_night.pair`,
`gpu/hyp_common.py` and `gpu/newq_common.py`; the small readout job is `gpu/readout_pre.py`. psf-os 0.4.1, psf-verify
0.1.0, qiskit 2.6.x. The record is physics only: "with these circuits, these numbers".

## Why

On 2026-12-17 the plain D was negative at both places (TW-1: PLAIN D NEGATIVE, -0.088 at A, -0.200 at B) and the
twirled D moved toward 0 (TW-2: TWIRL SHRINKS D TO NEAR 0 at A, +0.006; TWIRL SHRINKS D, NOT TO 0 at B, -0.035). That
declaration's limits name what it could not tell: the twirled circuits are also 72 dt shorter (their one-qubit gates
are merged), so a D that follows the length would move too. The third arm here has the twirled circuits' merging and
length with no Pauli at all, so plain -> identity changes only the merging and the length, and identity -> twirled only
the Paulis.

## Circuits

- As on 2026-12-17: the arrow night's mirrors F = U then U-dagger and B = U-dagger then U, s = 2, 12 qubits (88 CZ),
  at **places A and B as recorded** (`--chains-from results/arrow-night-2026-12-09/arrow/job/manifest.json`):
  A = 50-51-52-53-54-55-59-75-74-73-79-93, B = 155-139-135-134-133-119-113-114-115-99-95-94.
- **Plain** and **twirled** as on 2026-12-17 (`twirl_arrow.twirled`, the same pairs by CZ index in F and B, seed
  20261217). The pairs are drawn as twirl_arrow draws them: on the 2026-12-17 record, with K = 16, the 64 plain and the
  64 twirled circuits are gate for gate the 2026-12-17 night's (`notes/drafts_2026-12-18b/try_build_twirl2_2026-12-18.txt`).
  With K = 32 the draws go on in the same order: place A's first 16 blocks are those of K = 16, place B's are new.
- **Identity (new):** `twirl_arrow.twirled` with every pair (I, I): the same insertion points and the same one-qubit
  merging (to rz, sx, x), no Pauli. Noise free it is the same operation as the plain circuit (check).
- Per place and per k = 1..K, six circuits in this order: F plain, B plain, F identity, B identity, F twirled k,
  B twirled k. Plain and identity repeat K times (the same circuits), so the three arms alternate through the job.
- **K = 32 twirls, 250 shots per circuit** (the owner, 2026-12-18; the same total shots as K = 16 x 500): 384
  circuits x 250 shots, 2.6 + 2.69e-4 x 384 x 250 = **28.4 s** by the formula, **30.4 s** with ibm_fez's margin of 2 s
  (psf-os model 42.7 s), under max_seconds 120. The small readout job first (form B): 4.8 s (6.8 s with the margin).
  (Drafted beside: K = 16 x 500, 192 circuits, 28.4 s; K = 32 x 500, 54.2 s.)
- **The small readout job first (form B; beside only)**, as on 2026-12-17: used for no word, no place and no circuit;
  no main job when it did not run or was not collected; a second fetch before the main job, built on the first
  fetch's record.

## Check

As on 2026-12-17 for every circuit (the gate set, 88 CZ, chain qubits and working couplers only, the time grid, the
ideal return P(all 0) = 1, the plain pair's gates and length equal), and every identity and twirled circuit acting as
its plain circuit (the same state up to a phase from |0...0> and three random product states). Beside, and checked:
the identity circuit's length equals the twirled circuit's of the same block. On the 2026-12-17 record: plain 1 875 dt,
identity 1 803 dt, twirled 1 803 dt on every circuit (K = 16 and K = 32).

## What the computation says (written before the data)

The CZ-wise turn of `notes/coherent_cz_2026-12-17/` sits around the CZ; the identity arm does not touch it, so under
that explanation identity D stays near plain D and only the twirled arm moves (exact values as on 2026-12-17: plain
-0.077465 and -0.112768, twirled -0.002883 and -0.009349 at turns of 0.05 and 0.1). A D that followed the circuits'
length or the merging would move already from plain to identity (guess, not measured: no model of that was run).

## The reading (fixed before the data)

Per place and arm: P_F, P_B and D = P_F(all 0) - P_B(all 0), each the mean over the K blocks; SE = the spread of the K
block values / sqrt(K); SEs of differences in quadrature.

- **TW-1** and **TW-2**, word for word as on 2026-12-17, on the plain and twirled arms.
- **Beside, declared before the data, no word:** plain -> twirled, the change of P_F and of P_B (SE); identity ->
  twirled, the change of P_F and of P_B (SE); identity D (SE).
- **TW-3a** (the owner, 2026-12-18), plain against identity: **MERGING MOVES D** when |D_identity - D_plain| > 2 SE of
  the difference, **MERGING DOES NOT MOVE D** otherwise. **TW-3b**, identity against twirled: **PAULIS MOVE D** when
  |D_twirled - D_identity| > 2 SE of the difference, **PAULIS DO NOT MOVE D** otherwise. Read together: whether D moved
  with the length and merging, with the twirl, with both or with neither.
- **Beside, no word (K = 32):** the twirled blocks' D against the number of CZ in the block whose Pauli pair
  holds an X or Y (a letter that turns a Z error's sign), as a correlation r; not a word.
- Made-up counts (never a result) reach every word and line (`notes/drafts_2026-12-18b/try_build_twirl2_2026-12-18.txt`).

## Device procedure

The lines up to the small readout job's score are part 1; the second fetch reads the queue again before the main job
(part 2). The main job is built on the first fetch's device record, the one the readout job ran on.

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
python gpu/twirl_arrow2.py build OUT/fetch_in/$DEV/dev OUT/twirl2 --chains-from results/arrow-night-2026-12-09/arrow/job/manifest.json --steps 2 --k 32 --shots 250 --seed 20261217
python gpu/twirl_arrow2.py check OUT/twirl2 OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/twirl2/job ; python -m psf_os collect --job OUT/twirl2/job --wait-min 20
python gpu/twirl_arrow2.py score OUT/twirl2 --readout OUT/pre/readout.json
```

No run of either job when ibm_fez shows 4 or more pending jobs at its fetch (at most 3: run). No main job when the small
readout job did not run or was not collected. Run script draft: `notes/drafts_2026-12-18c/run_twirl_arrow2.sh` (it
sets `OPENBLAS_CORETYPE=Haswell` before any line). Rule 6: `notes/drafts_2026-12-18c/procedure_dry_2026-12-18c.txt`.

## Limits

- One evolution, one depth, one device, one night. A word on the arms says how D moved on these circuits; it does not
  name the device's error.
- The identity arm separates the merging and length from the Paulis only as far as the merging is the same; the
  twirled circuits' one-qubit gates differ from the identity ones gate by gate (the Paulis are merged into them).
- With 250 shots each block's D carries more shot noise than with 500; over 32 blocks the SE of the mean is about the
  same as with K = 16 x 500 (guess, not measured).
