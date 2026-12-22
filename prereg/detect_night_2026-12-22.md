# The detection night (form B), 2026-12-22

Declared by home on 2026-12-22 from `prereg/drafts-2026-12-22/detect_night.md` (kept, with `prereg/drafts-2026-12-22/detect_night_expected.json`), in the notebook commit that adds this file. Run script: `notes/drafts_2026-12-22/run_detect.sh` (unchanged). psf-os 0.4.1, psf-verify 0.1.0, qiskit 2.6.x, OPENBLAS_CORETYPE=Haswell.

Workplace Claude, 2026-12-21; author The Architect. Home's instruction of 2026-12-21, item 1; the owner's choice of
form B (2026-12-18). Tool: `gpu/detect_night.py`. Pre-check and its pass conditions: `notes/drafts_2026-12-21/`.
Revised 2026-12-21c (home's instruction of 2026-12-21c, item 2) with the owner's decisions 1 to 6 of 2026-12-21
(00:56 CET): the night comes right after the echo night and before the demon night; plants, strengths and seed as
drafted; 4 000 shots; the location line 0.5; the predictions as drafted, each a guess (推測（測っていない）); the coupler
kind read by reason a alone beside, no word. No open mark is left.
Revised 2026-12-22b (home's instruction of 2026-12-22b) from `prereg/drafts-2026-12-21/detect_night.md`, which is kept:
only section 3b is added (the owner's decision 1 of 2026-12-22, morning).

## 1. Question

When a fault with a known place is put on the device, do the tools this notebook already uses flag that place, how
often do they flag places where nothing was put, and does the flag land on the right place? Each number is written
beside "doing nothing". The reference is not Qiskit, nor any compiler's quality: it is a run of the same circuits
with no per-site check, by whatever flow and compiler. Such a run flags no site, so its detection rate is 0 and its
false-alarm rate is 0.

What this night is and is not:

- It measures the sensitivity and the false alarms of three existing rules on the real device's noise, with an
  answer key fixed before the job (the plan file).
- The faults are planted. The night does not show that real faults are missed by any other flow, and it does not
  compare quality with any other tool. The standard transpile-and-run flow chooses a layout from numbers reported by
  the provider and does not by itself run per-site checks at job time; on this night's plants it flags nothing (0 and
  0). That sentence describes what the flow does; it is not a measurement of it.
- No calibration number is read, here or in the pre-check.

## 2. How this differs from 2026-12-14's planted faults

`notes/drafts_2026-12-14/plant14.py` changed stored circuits and counts on disk to see that the build checks of the
avoid-pays draft stop on them: a check of the tools, with no device. Here the plants are circuits that run on the
device, and what is read is whether the device's counts, through the tools' rules, point at the planted places.

## 3. The job (one job, 34 circuits)

Two arms in one job, the same circuits apart from the plants: arm C (clean) and arm P (planted).

- Scan part (15 circuits per arm): `gpu/edge_scan.py`'s circuits, k = 0, 4, 16, spacing 1, every working edge once
  per k (173 edges on fez's record of 2026-12-20). Arm C is `edge_scan.circuit` itself (the check compares them).
- Readout part (2 circuits per arm): `gpu/readout_pre.py`'s readout0 and readout1 on every working qubit, with one
  delay of the same length on every qubit, placed while the qubit is in |0> (so both arms are equally long).

Plants, sites chosen by `random.Random(20261221)` from the device record's working edges and qubits (the owner's decision 2: as
drafted):

| kind | sites | what is planted in arm P | ideal operation | rule that reads it |
|---|---|---|---|---|
| coupler | 12 edges, no two sharing a qubit | each scan CZ of the edge played 2r + 1 = 3 times (barriers between) | unchanged (CZ^3 = CZ) | `tools/avoid_edges.py` reasons a (NEGATIVE AT K) or b (top quarter by d) |
| rotation | 12 qubits | rx(0.8) just before readout0's measurement | P(1) = sin^2(0.4) = 0.152 | rule e, share P(0 \| \|0>) below 0.90 |
| delay | 12 other qubits | readout1's delay of 10 000 dt (40 us) moved from before the x to after it | unchanged | rule e, share P(1 \| \|1>) below 0.90 |

Shots 4 000 (the owner's decision 3). Seconds: formula 2.6 + 2.69e-4 x 34 x 4 000 = 39.2 s, with the delays' term 40.0 s, with
fez's 2 s margin 42.0 s (psf-os model 41.7 s). Inside the open plan's 10 min a month.

The run script (`notes/drafts_2026-12-21c/run_detect.sh`) exports `OPENBLAS_CORETYPE=Haswell` before any Python line,
reads the kernel numpy's OpenBLAS reports and stops on any other, and writes `openblas_coretype:`, `openblas_kernel:`
and `machine:` into versions.txt (the owner's decision 1 of 2026-12-18), as every run script since 2026-12-18.

## 3b. The sites as they come out on the 2026-12-21 record (the owner's decision 1 of 2026-12-22)

The sites are drawn on the night, by the seed 20261221, from the night's own device record (section 3; unchanged).
Drawn the same way from the record of 2026-12-21 (`results/echo-night-2026-12-21/fetch_in`, the echo night's first
fetch), they come out as below; if the night's record is the same in what the draw reads (the couplers, the failed
qubits and couplers, the CZ lengths), the night's sites and circuits are these.

- coupler (12 edges): 1-2, 21-36, 26-27, 39-53, 58-71, 65-66, 81-82, 90-91, 93-94, 110-111, 133-134, 144-145
- rotation (12 qubits): 36, 39, 64, 68, 75, 85, 90, 91, 108, 113, 131, 154
- delay (12 qubits): 0, 6, 28, 45, 46, 49, 70, 84, 123, 132, 139, 153

The 34 circuits' sha256 (the qpy files as `gpu/detect_night.py build` writes them, psf-os 0.4.1, qiskit 2.6.2,
OPENBLAS_CORETYPE=Haswell), the same lists in `prereg/drafts-2026-12-22/detect_night_expected.json`:

```
4a00d7a057c7cede0ac86d7d720a52c72c66e5d84eb9d66a32c1819bdbf00f80  C_edges_g00_k00
c3256715b535bd10db81e6240fe07a5dcd059ac1c4edbfef2e3a943afd5e8e91  C_edges_g00_k04
2ad90068384a412938aa4350e22838729a06e099ec1876fa20315a755cfa374a  C_edges_g00_k16
b3b7206129d992b72b1d437bc55b155d45561821c3e5bd76af2c02c4f4bfe1ed  C_edges_g01_k00
d4725de9eec5ac42213f301a7066c60439c9a667218dc62b8d93c0bf8920d9dd  C_edges_g01_k04
e7113ba56a3a4d6574cd4863ef370f6cb601bf64402ee842d24f760625ce3cce  C_edges_g01_k16
fa6777226998cf12f69fa3da937c7a83ce0737992a05aebb259858ccc3e730cc  C_edges_g02_k00
c998b49cba4f5e8e75e30f6dcd42958870bf09b28172cec40ad7c21795d5ad1b  C_edges_g02_k04
0354f4c701e37de3eaad88c8be6aa971ef2189d3168604caf42e358e3b191cd1  C_edges_g02_k16
526d9bbe474888e733315cd02f5e38ef50f810542b84358e2116c3f31c6ca611  C_edges_g03_k00
9bb720329972701f0f844ff1c087575b6441f6283638120be5ad379f8c0130dd  C_edges_g03_k04
bd2f45b368ebeed00e3c621fb33546f1d8d7662816d3c26a4c703c1ac26e53be  C_edges_g03_k16
a41910603ca6da53daa5c5384a8450e80620ec3a236aafea670ea5ea00c85044  C_edges_g04_k00
d6c5c7ec5a9139400bbd993a5e8991591ae4ad4931b048d52f72686d755bc668  C_edges_g04_k04
c16c862fb5049380d2e167fe018210d19fbeca11f19384c459fc1b3cd7b8b57d  C_edges_g04_k16
ba0ebc82bfaaeaf20caaf52b3ceb6cea3659bcc4b9382f7ed725d011095cff28  C_readout_pre_ro0
caf8c90b116cf6ad662542bf153f94cec4c34de8be4d72361d7eb761e18075df  C_readout_pre_ro1
82c7273981f0ba9682287fbd3ff3561359ee3a00015887953b280a3b404ba9ca  P_edges_g00_k00
efc7069f2b98ba51763bc5c2e17222b38c8bbd759d07235e9fac7cfc44490f80  P_edges_g00_k04
2c7fd9ca8c836e14a5424c3911bb17a0372ad1e4c6de4c276ab98a04da84494a  P_edges_g00_k16
69934218ab425914f8d838f9390bcbe41038973c6a3a9c0a19c715eaad80e9c7  P_edges_g01_k00
497c3fe1e3b7365b9fde5a4fc9bff664f38b139be5cb7cd2bf64b45cae4d9843  P_edges_g01_k04
5f347615b850b8e5697fff140b7ea44201157109484562fca0bc018853bcb1fb  P_edges_g01_k16
af7d2f71d82e386c4e591af12489dcecbbc5d287235438082a7a092d60b177b5  P_edges_g02_k00
7cb9249983810448bce6d5390975ad281da0fb7f0ea3a12429ea86035118728a  P_edges_g02_k04
40b9208c4f1dcb0918a55220813558b50d966df4d3d5d7cb2884dfec861de911  P_edges_g02_k16
126adb556462bf1f2ef4d940307a32e3f7b3bf8c50cc9e2d7495448277b6b69e  P_edges_g03_k00
98eb64e815dd5b278c9c31136175802ceb822eda28b1230d43b2813a04f31b6d  P_edges_g03_k04
811538b5ca4e59b38c47406a60117cae543e525ae37a89c1dccb45aff4ab7992  P_edges_g03_k16
586494adb627a3a049a5747420b29b2a67fdebd97d636b3efc230c9ebcf945d6  P_edges_g04_k00
bb2e6f677e29ac5d25897ac13c4438e224882ea8b6daa6a94869d5bca7d580a9  P_edges_g04_k04
829a8febcdda2ca98247f783997b164c473aee73e618a2f5889c914fdb5c495d  P_edges_g04_k16
7a6a4d1fe94271d2d2fb8137c353bfcd2def675a90ce812c630fb6ce07832c82  P_readout_pre_ro0
0974e659c9c0538a0393eacaa188d20655d0cd7cfd8fe9b6fcddf5684a99b48b  P_readout_pre_ro1
```

**If the sites drawn on the night differ from these, the night's draw holds, and the difference is written into the
record.** The run script compares the night's plan and circuits with these lists after the build and writes the
comparison beside (`plan_vs_expected.txt`); a difference does not stop the night.

## 4. Reading (written before any data)

Per kind, each arm is scored by its tool unchanged (edge scan score, avoid_edges with drop-top 0.25, readout_pre
score at 0.90). A site's flag in arm C is the device's own flag. Only new flags (in P, not in C) are read:

- eligible planted sites: planted sites not flagged in C; eligible unplanted sites: the other sites not flagged in C;
- detection rate = eligible planted sites flagged in P / eligible planted sites;
- false-alarm rate = eligible unplanted sites flagged in P / eligible unplanted sites;
- location-hit rate = new flags on planted sites / all new flags (for the readout kinds the flag must be on the
  planted qubit and on the planted share; for the coupler kind on the planted edge, not on an edge beside it).

SE over sites, each site one unit (its 0/1 flag carries the shot noise and the site-to-site spread):
SE = sqrt(p(1 - p) / n) with p = (x + 0.5) / (n + 1), so that 0 of n and n of n keep a non-zero SE. This form is
fixed now (the lesson of 2026-12-20: an SE from shots alone is too small when sites differ).

Words, 2 SE:

- DN-1, per kind: FLAGS PLANTED SITES when detection rate - false-alarm rate > 2 SE (the two SEs in quadrature);
  otherwise NOT SHOWN.
- DN-2, per kind: FALSE ALARMS SEEN when the false-alarm rate > 2 SE; otherwise NO FALSE ALARM SEEN.
- DN-3, per kind: LANDS ON PLANTED SITES when location-hit rate - 2 SE > 0.5 (the owner's decision 4); otherwise LOCATION NOT
  SHOWN; NO NEW FLAG when there is no new flag.

How "doing nothing" enters (checked 2026-12-21c): it enters no word's formula. DN-1 sets the rule's detection
against the same rule's false alarms, since a rule that flagged sites at random would have the two equal; beating
0 alone would not be enough. DN-2 asks whether the false-alarm rate is above 0, which is the false-alarm rate of doing
nothing. "Doing nothing" (0 and 0) is written beside every number, so that a reader sees what a flow without per-site
checks would report on the same plants.

Beside, no word: each rate's numbers (x of n), the clean arm's own flags per kind and how many planted sites they
include, and the coupler false alarms on edges next to a planted edge. Also beside, no word (the owner's decision 6):
the coupler kind read by reason a alone (NEGATIVE AT K, which does not rank edges), with the same counts and SEs. On
the pre-check's made-up counts reason a flagged no edge in either arm (0 of 12; 0 of 161), so this line may read 0 on
the device too; that is written as it comes.

## 5. Predictions (the owner's decision 5: as drafted; each 推測（測っていない）, a guess, not measured)

- DN-1: FLAGS PLANTED SITES for all three kinds. 推測（測っていない）.
- DN-2: NO FALSE ALARM SEEN for the rotation and delay kinds; no prediction for the coupler kind (reason b ranks
  edges, and an edge near the cut can change sides between the arms by shot noise alone). 推測（測っていない）.
- DN-3: no prediction.

## 6. Pre-check (made-up counts, never a result)

`notes/drafts_2026-12-21/sim_detect.py`: this desk's own simple noise model (invented relaxation, readout, gate and
CZ errors, written in the file; no device number, no fake backend), three noise seeds, three scenarios. Pass
conditions were committed before any run (`notes/drafts_2026-12-21/README.md`, P1 to P6); all passed. The 9 score
files are in `notes/drafts_2026-12-21/sim/`.

| scenario | coupler | rotation | delay |
|---|---|---|---|
| default | FLAGS 3 of 3 (detection 0.62 to 0.80); false alarm 0 to 4 of ~120; LANDS 1 of 3 | FLAGS 3 of 3 (12 of 12); no false alarm; LANDS 3 of 3 | FLAGS 3 of 3; no false alarm; LANDS 3 of 3 |
| zero (strength 0) | NOT SHOWN 3 of 3; FALSE ALARMS SEEN 2 of 3 (6 of ~120) | NOT SHOWN 3 of 3; NO NEW FLAG | NOT SHOWN 3 of 3; NO NEW FLAG |
| drift (readout worse in arm P for a fifth of the qubits) | FLAGS 3 of 3 | FLAGS 3 of 3; FALSE ALARMS SEEN 3 of 3 | FLAGS 3 of 3; FALSE ALARMS SEEN 3 of 3 |

What the pre-check shows about the draft (inside the made-up model only): the readout kinds separate cleanly; the
coupler kind's false alarms come from reason b's ranking, up to about 5 % of unplanted edges even with nothing
planted, and they pull its location-hit rate to about 0.67. Neither is tuned here; both are for the owner.

## Device procedure (section 7; form B, as the echo night: the small readout job first; rule 6 run 2026-12-21 on the 2026-12-20 fez record, `notes/drafts_2026-12-21c/`, and 2026-12-22 on the 2026-12-21 record, `notes/drafts_2026-12-22b/`)

The small readout job runs first (`gpu/readout_pre.py`, unchanged): built and checked on the first fetch, sent,
collected and scored; a second fetch reads the queue again before the main job, which is built on the first fetch's
device record. The readout job is used for no word and no placement. No main job when the readout job did not run or
was not collected. The night comes right after the echo night and before the demon night (the owner's decision 1).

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
python gpu/detect_night.py build OUT/fetch_in/$DEV/dev OUT/detect
python gpu/detect_night.py check OUT/detect OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/detect/job ; python -m psf_os collect --job OUT/detect/job --wait-min 20
python gpu/detect_night.py score OUT/detect
```

Beside, no word: after the score, the run script runs `python tools/beside_shares.py OUT/pre/readout.json
OUT/detect/job/manifest.json` (undeclared, reads only): the planted sites' readout shares from the small readout job.

Seconds: readout job 4.8 s and main job 40.0 s by the formula (with the delays' term), 48.8 s with fez's 2 s margin
per job.

## 8. Limits

One device, one night, one set of sites. The rates are of these rules on these plants at these strengths; they say
nothing about faults of other kinds or sizes, and nothing about any other flow's sensitivity.
The faults are planted: finding a planted fault does not show that the rules find, as well, the faults that arise on
the device by themselves (crosstalk, relaxation, drifts of the day) (added by home on 2026-12-21, the owner's
approval of the same day). Beside, no word: the rules do not abstain (a site is flagged or not), so the abstention rate
is 0 by construction; it is written so the rates can be read beside tools that answer ACCEPT / FLAG / ABSTAIN.
