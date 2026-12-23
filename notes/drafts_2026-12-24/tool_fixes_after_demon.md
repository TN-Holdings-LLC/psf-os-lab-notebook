# Tools to fix after the demon night: the list, the changes and the checks (draft; nothing applied)

Workplace Claude, 2026-12-24, rewritten 2026-12-24b for the owner's decisions of the same morning: the order
hyp_common -> edge_scan with avoid_edges -> logical circuits; the unrounded d in a new file `score_raw.json`
(way (a)), `score.json` unchanged. Each fix goes in after the demon night, one at a time, each with the check below that
no other output changes by a byte. Nothing is applied today. Commands run from the notebook's root, in the 041
environment, `OPENBLAS_CORETYPE=Haswell`, `PYTHONPATH=<psf-os 0.4.1>:<psf-verify>:.`.

## 1. `gpu/hyp_common.py`: couplers undirected

- Change: `notes/drafts_2026-12-23/hyp_common_undirected.patch` (`working_pairs(dev)` in `chain_of`, `chain_avoiding`,
  `common_checks`).
- Check (already run on 2026-12-23 on the 12-21 record; repeat on the newest record when it goes in):

```
R=results/detect-night-2026-12-22/fetch_in/ibm_fez/dev; AV=results/edge-scan-2026-12-07/avoid_edges.json
cp -r gpu /tmp/gpu_before && git apply notes/drafts_2026-12-23/hyp_common_undirected.patch && cp -r gpu /tmp/gpu_after
for v in before after; do G=/tmp/gpu_$v; O=/tmp/out_$v
  python $G/echo_night.py build $R $O/echo --avoid $AV --start-at 84
  python $G/wall_night.py build $R $O/wall --avoid $AV --start-at 84
  python $G/demon_night.py build $R $O/demon_old --avoid $AV
  python $G/q90_rz.py build $R $O/q90
  python $G/demon_night.py build $R $O/demon_rule --place-readout results/echo-night-2026-12-21/pre/readout.json \
    --place-avoid results/edge-repeat-F-2026-12-12/edges/avoid_edges.json \
    --place-avoid results/avoid-pays-2026-12-18/avoid_edges_e.json --place-not-on $O/q90
done
for b in echo wall demon_old q90 demon_rule; do
  (cd /tmp/out_before/$b && find . -type f \( -name check.json -o -name answers.json -o -name placement.json -o -path './runs/*' \)) |
  while read f; do cmp -s /tmp/out_before/$b/$f /tmp/out_after/$b/$f || echo "DIFF $b/$f"; done; done   # expect no line
python reproduce.py                                                                                      # expect every entry SAME
python notes/drafts_2026-12-23/hyp_common_reversed_check.py /tmp/gpu_before /tmp/gpu_after <made-up record, [32, 33] reversed>
                                                                                                         # expect PASS then FAIL
```

## 2. `gpu/edge_scan.py` (score): add `score_raw.json`; `score.json` unchanged

- Change: after writing `score.json` (byte for byte as now), also write `score_raw.json`: per edge the unrounded
  `d_raw` and `se_raw` (and the unrounded mean <Z> at K and its SE), rows ordered by `d_raw` descending, ties by
  (a, b) ascending. Nothing in `score.json` or `score.txt` changes.
- Check:

```
for s in $(git ls-files 'results/**/score.json' | xargs grep -l '"falls"' | xargs -n1 dirname); do   # every committed edge scan
  T=$(mktemp -d); cp -r $s/. $T/; [ -f $T/job/raw_counts.json ] || gunzip -k $T/job/raw_counts.json.gz 2>/dev/null
  python gpu/edge_scan.py score $T
  cmp -s $s/score.json $T/score.json && cmp -s $s/score.txt $T/score.txt || echo "DIFF $s"
  test -s $T/score_raw.json || echo "NO RAW $s"; done                        # expect no line
python reproduce.py                                                          # expect every entry SAME
```

  The scans it covers: 2026-12-07, 12-09 (kingston), 12-12, the detection night's two arms (and any other committed
  scan the `git ls-files` line finds).

## 3. `tools/avoid_edges.py`: rank by `d_raw` where `score_raw.json` exists

- Change: when the scan folder holds `score_raw.json`, rank reason b by its `d_raw` (ties by (a, b)); else by
  `score.json`'s rounded `d`, as now. Records made before the fix have no `score_raw.json`, so they rebuild as before.
- Check:

```
for p in "results/edge-scan-2026-12-07/edges results/edge-scan-2026-12-07/avoid_edges.json" \
         "results/edge-repeat-K-2026-12-09/edges_kingston results/edge-repeat-K-2026-12-09/edges_kingston/avoid_edges.json" \
         "results/edge-repeat-F-2026-12-12/edges results/edge-repeat-F-2026-12-12/edges/avoid_edges.json"; do
  set -- $p; python tools/avoid_edges.py score $1 /tmp/avoid_check.json
  python -c "import json,sys; a,b=(json.load(open(f)) for f in sys.argv[1:]); [d.pop('source',None) for d in (a,b)]; print('SAME' if a==b else 'DIFF', sys.argv[1])" $2 /tmp/avoid_check.json
done                                                                          # expect SAME three times
```

  The "source" key is left out of the comparison: it records the folder the list was built from, and the 12-09 and
  12-12 lists were built at home from the PC's folder. Tried on 2026-12-24b with the tools as they are: SAME for all
  three (and `score.json` of all five committed scans rescored byte for byte the same).
  The lists of 2026-12-14 and 12-18 (`avoid_edges_e.json`) add reason e from a readout job; their own build lines are
  in their records and are rerun the same way. Beside, once `score_raw.json` exists for a scan: how many edges change
  sides at the top-quarter line between the rounded and the unrounded ranking (expected 0 or a tie at the line).

## 4. Logical circuits kept beside the compiled ones

- Change: the night tools that compile (`gpu/hyp_common.py` `write_records` through `to_device`, and the psf-os user2d
  builds through `gpu/ffxx91.py`) also write the logical circuit (before compilation) as `OUT/logical/<name>.qpy`, with
  its sha256 in a list `OUT/logical/SHA256SUMS`. **Not in `runs/`**: psf-os's `job.assemble` and `reproduce.py`'s gate
  check read `runs/*.qpy`, so a new file there would change what they read.
- Check: for each draft, build before and after on the newest record; every file under `runs/`, `job/` (apart from
  the manifest's "written" time), `answers.json` and `check.json` the same bytes; only `logical/` is new; then
  `python reproduce.py`, every entry SAME.

## 5. The VS's compare code (not a notebook tool)

Count entries and accept None. For the VS to do; listed so both sides agree on what is compared.

## Note: the other tools that ask psf-os the same way as 1

`gpu/edge_scan.py` (line 47, used by the detection nights), `gpu/split1014.py`, `gpu/avoid_pays.py`,
`gpu/newq_common.py`, `gpu/twirl_arrow.py`, `gpu/twirl_arrow2.py`, `gpu/weekend_shared_night.py`. On psf-os's records
(couplers and failed couplers as sorted pairs) nothing changes; each change would carry its own byte check.
