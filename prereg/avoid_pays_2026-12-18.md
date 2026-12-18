# Does avoiding the listed edges pay, on a later night? G and W chains on ibm_fez, declared 2026-12-18 (the night of 2026-12-14 again, on another day)

Drafted by the workplace on 2026-12-08 (home's instructions b and c of 2026-12-08, item C;
`prereg/drafts-2026-12-08b/avoid_pays.md`, kept) and put in declaration form on 2026-12-14 (home's instruction of
2026-12-14, item 1; `prereg/drafts-2026-12-14/avoid_pays.md`, kept); declared by home on 2026-12-14 as
`prereg/avoid_pays_2026-12-14.md`, and again by home on 2026-12-18 in the notebook commit that adds this file from
`prereg/drafts-2026-12-18/avoid_pays_repeat.md`.
The owner's decisions written in: 2026-12-08 01:26 CET (G and W three chains each, the 12-qubit mirror, W with at
least 2 listed bonds, the prediction G KEEPS MORE with no size, psf-os 0.3.3); 2026-12-13 (the readout rule (e) at
0.90, from a small readout job run first); 2026-12-14 01:03 CET (W's listed bonds counted by a, b and c; run
tonight, after rule 6 learns the second fetch). Tools: `gpu/avoid_pays.py` (the 2026-12-08 draft tool with --w-reasons,
--scan, the readout-rule qubits and AV-1 added; with no new option its build is the 2026-12-08 one, gate for gate),
`gpu/readout_pre.py` (new) and `tools/avoid_edges_e.py` (new; it reads `tools/avoid_edges_v2.py`, the home VS's
draft of 2026-12-12, unchanged); no declared tool is changed. **psf-os 0.4.1 (e617126), psf-verify 0.1.0 and qiskit
2.6.x** (the owner moved the nights to 0.4.1 on 2026-12-15; the 2026-12-14 night ran on psf-os 0.3.3 and qiskit
2.5.2). Device: ibm_fez.

**Why a repeat.** The same declaration as `prereg/avoid_pays_2026-12-14.md` (the night's record
`results/avoid-pays-2026-12-14/`), word for word, on another day (the owner, 2026-12-17: the repeat nights keep the
declarations' form). Only the title's date, the declaring lines and versions above and this paragraph change; the
list's rule, the chains' rules, circuits, shots, prediction AV-1, reading and device procedure are unchanged. On the
2026-12-14 record with that night's own list, psf-os 0.4.1 and qiskit 2.6.2 give the night's six chains and the same
gates (gate hash c6c19343186fcd28 both; `notes/drafts_2026-12-18/r3_avoid_pays_041_2026-12-18.txt`).

## Why

A user who scans the couplers one night and avoids the bad ones on a later night is using the list as intended. This
asks whether that pays on the device, with one circuit placed both ways in one job. Both placements are by formula
(path_scan and consecutive chains); it is not a comparison with search.

Beside, not a prediction: 37 of the 43 edges of the 2026-12-07 top quarter were in the 2026-12-12 top quarter
(p = 0.860, five nights apart; `results/edge-repeat-F-2026-12-12/repeat.txt`).

## The list (the rule, not the chains)

- **Reasons a, b, c:** the list `tools/avoid_edges.py` made from the fez scan of 2026-12-12
  (`results/edge-repeat-F-2026-12-12/edges/avoid_edges.json`: 51 edges; a 3, b 43, c 15; the scan is the
  `score.json` beside it). (c) is a rule written after data were seen: for placing circuits only.
- **Reason e (readout):** on the night, before the main job, a small readout job on every working qubit of ibm_fez
  (`gpu/readout_pre.py`: |0...0> and |1...1>, each prepared and measured at once; 2 circuits x 4 000 shots:
  2.6 + 2.69e-4 x 2 x 4 000 = 4.8 s, psf-os model 5.2 s). Per qubit, P(0 | |0>) and P(1 | |1>) as
  `tools/avoid_edges_v2.readout_shares` defines them; a qubit is low when the smaller of the two is below **0.90**;
  every scored edge touching a low qubit gets reason e (`tools/avoid_edges_e.py score`). (e) is a rule written after
  data were seen (the size night's qubit 90): for placing circuits only, never a word of this declaration.
- **No main job if the small readout job did not run.** The main build stops when reason e is asked for and the list
  has no readout rule in it.
- The chains follow from the list and the night's device record by the rules below; they are not written here.
- This runs on a later night than 2026-12-12 (not necessarily the next); the night's README records the number of
  nights between the two fetches.

## Circuits

The mirror of the size question (2 symmetric Trotter steps of the transverse-field Ising chain, J = h = 0.25, then the
same steps backwards; noise-free every qubit returns to |0>), on 12-qubit chains, with each chain's readout pair
(|0...0>, |1...1>) in the same job.

- **G (3 chains):** `newq_common.path_scan` (a simple path that may bend, depth-first in a fixed order from the
  lowest qubit), avoiding the listed edges with reasons **a, b, c and e**; each next G chain also avoids the qubits of
  the earlier ones.
- **W (3 chains):** chains of consecutive qubit numbers on working couplers, ranked by how many of their bonds are
  listed (most first, then the lowest start); taken in that order, skipping one that shares a qubit with a W chain
  already taken, and only with at least 2 listed bonds. **W's listed bonds are counted by reasons a, b and c**
  (the owner, 2026-12-14 01:03 CET: option 1, as decided on 2026-12-08; on the try-build below the other choice,
  a, b, c and e, gives the same chains).
- A qubit may sit in a G chain and in a W chain (separate circuits); within an arm no qubit is shared.
- 18 circuits x 4 000 shots: 2.6 + 2.69e-4 x 18 x 4 000 = 22.0 s (with the delays' term 22.0 s; psf-os model 23.1 s).

## Prediction (written before the data)

- **AV-1: G KEEPS MORE.** No size is attached (the owner's decision). It holds when the reading below says G KEEPS
  MORE; it does not hold otherwise.
- Beside, the model's D (the existing view as a number): each interior qubit's <Z> after the mirror is 1 minus, over
  its two bonds, the bond's CZ count (16) times the 2026-12-12 scan's d / 16 (a straight line through k = 0 and
  k = 16, floored at -1). It ignores single-qubit errors and readout, which G and W share in kind. On the try-build
  D = +0.083; the night's D is computed at build and recorded before the job is sent. The expected SE of D is about
  0.001 (the dry runs).
- What would go against it: the bad edges of 2026-12-12 not being the bad edges of the night, giving NO DIFFERENCE
  SEEN.

## The reading (fixed before the data; binomial SEs, 2 SE)

- m(chain) = the mean over its interior qubits of P(reads 0) on the mirror; m(arm) = the mean of its three chains;
  D = m(G) - m(W); SE = the chains' SEs in quadrature (different qubits, not paired). **G KEEPS MORE** when D > 2 SE;
  **W KEEPS MORE** when D < -2 SE; **NO DIFFERENCE SEEN** otherwise.
- Beside, no word: P(all read 0) per chain; the listed bonds of each W chain; the qubits of each chain that the list
  marks low at k = 0 (reason c) and low at readout (reason e), so that a loss from edges and from a qubit already low
  can be read apart; the readout pair's interior mean per chain; the small readout job's per-qubit shares; the model's
  D.

## Checks, try-build, planted faults, dry runs (`notes/drafts_2026-12-14/`)

- `readout_pre.py check`: gates x, measure and barrier only; every working qubit measured once; readout1 one x on
  each working qubit before its measurement; readout0 no x; no failed qubit touched.
- `avoid_pays.py check`: gates, CZ count, time grid, only the chain's qubits and working couplers, the noise-free
  ideal outcome with probability 1; no CZ of a G mirror on a listed edge (a, b, c, e); every W mirror with at least 2
  listed bonds.
- Try-build on the 2026-12-12 ibm_fez record (`results/edge-repeat-F-2026-12-12/fetch_in`): the small readout job
  2 of 2 PASS (155 working qubits; qubit 72 failed). Reason e from the 2026-12-11 size night's readout pairs as a
  stand-in for the small readout job (they judge only the 32 qubits that night measured): only qubit 90 is low
  (P(0 | |0>) 0.529, P(1 | |1>) 0.91), adding edges 89-90 and 90-91; the same with made-up readout counts that lower
  qubit 90 alone. Chains (G by a, b, c, e; W by a, b, c):

  | chain | qubits | listed bonds | low (c) | low (e) | model m |
  |---|---|---|---|---|---|
  | G0 | 50-51-52-53-54-55-59-75-74-73-79-93 | 0 | none | none | 0.987 |
  | G1 | 91-98-111-110-109-108-107-106-105-117-125-124 | 0 | none | none | 0.989 |
  | G2 | 94-95-99-115-114-113-119-133-132-131-130-129 | 0 | none | none | 0.986 |
  | W0 | 40..51 | 6 | 41, 49 | none | 0.911 |
  | W1 | 144..155 | 6 | 148, 149, 154 | none | 0.962 |
  | W2 | 3..14 | 5 | none | none | 0.839 |

  18 of 18 PASS; model D = +0.083. Without reason e, G1 would be 64-65-77-85-86-87-88-89-90-91-98-111, through
  qubit 90.
- Planted faults each FAIL: in the small readout job an x in readout0, one x missing in readout1, an x moved after the
  measurements, one measurement missing, a cz, x on the failed qubit; in the main job a CZ pair on the (e) edge 90-91
  in G1 (count, qubits, listed), a CZ removed in W1 (count, ideal), an extra x in a readout (ideal). Reason e asked for
  with a list that has no readout rule: STOP.
- Made-up counts (never a result): the same return everywhere gives NO DIFFERENCE SEEN and AV-1 DOES NOT HOLD; W
  lowered by 0.03 gives G KEEPS MORE and AV-1 HOLDS. The small readout job with made-up shares 0.98 / 0.96 marks no
  qubit; with qubit 90 at 0.53 / 0.91 it marks 90 alone.
- Rule 6 (`tools/procedure_dry.py`): at the workplace (`notes/drafts_2026-12-14/procedure_dry_workplace.txt`) the
  tool put the recorded device folder at OUT/fetch_in only, so it stopped at the second queue line. Home taught it on
  2026-12-14 to copy the record under the folder each fetch line names, and gave it --put for a stand-in of what a
  skipped score line writes. On this file, with the 2026-12-12 record and OUT/avoid_edges_e.json from the size
  night's readout pairs as the stand-in: PASS 7, FAIL 0, SKIPPED 7 (`notes/avoid_pays_decl_2026-12-14/`).
- With qiskit 2.5.2 (the 2026-12-14 night's version) the same: both jobs PASS, the same chains and model m. With no new option,
  the 2026-12-07 record and list give the 2026-12-08 gate lists, 18 of 18 the same.

## Device procedure

The lines up to the small readout job's score are part 1; the second fetch reads the queue again before the main job
(part 2). The main job is built on the first fetch's device record, the one the small readout job ran on.

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/readout_pre.py build OUT/fetch_in/$DEV/dev OUT/pre
python gpu/readout_pre.py check OUT/pre OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/pre/job ; python -m psf_os collect --job OUT/pre/job --wait-min 20
python gpu/readout_pre.py score OUT/pre
python tools/avoid_edges_e.py score results/edge-repeat-F-2026-12-12/edges/avoid_edges.json results/edge-repeat-F-2026-12-12/edges OUT/pre OUT/avoid_edges_e.json
python gpu/daily_fetch.py OUT/fetch_in_main
python gpu/ohm_ruler_dd.py queue OUT/fetch_in_main/queue.json $DEV --max-pending 3
python gpu/avoid_pays.py build OUT/fetch_in/$DEV/dev OUT/pays --list OUT/avoid_edges_e.json --scan results/edge-repeat-F-2026-12-12/edges --reasons a,b,c,e --w-reasons a,b,c
python gpu/avoid_pays.py check OUT/pays OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/pays/job ; python -m psf_os collect --job OUT/pays/job --wait-min 20
python gpu/avoid_pays.py score OUT/pays
```

No run of either job when ibm_fez shows 4 or more pending jobs at its fetch (at most 3: run). No main job when the
small readout job did not run or was not collected.

## Limits

- Three chains per arm; a W chain runs through several listed edges at once, so the test says whether the list as a
  whole pays, not which edge does.
- The interior SE ignores correlations between qubits (P(all 0) is shown beside for that reason).
- The model is a straight line through two points of one earlier night; it is a number before the data, not a fit.
- (c) and (e) were written after data were seen; they decide placement only. The readout threshold 0.90 is the
  owner's choice, not derived.
