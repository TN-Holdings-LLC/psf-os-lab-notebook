#!/usr/bin/env bash
# F1 harness (workplace 2026-12-25): builds before/after the hyp_common patch on two records; prints DIFF lines.
set -uo pipefail
cd "$NB"; F=${SCRATCH:?set SCRATCH to a scratch folder}/f1; rm -rf $F/gpu_before $F/gpu_after $F/out_*
mkdir -p $F/gpu_before && git archive e09d4ad9 gpu | tar -x -C $F/gpu_before --strip-components=1; cp -r gpu $F/gpu_after
cmp -s $F/gpu_before/hyp_common.py $F/gpu_after/hyp_common.py && { echo "BEFORE == AFTER?"; exit 1; }
AV=results/edge-scan-2026-12-07/avoid_edges.json
for rec in detect-night-2026-12-22 demon-q90-vt-night-2026-12-24; do R=results/$rec/fetch_in/ibm_fez/dev
 for v in before after; do G=$F/gpu_$v; O=$F/out_${rec}_$v; mkdir -p $O
  python $G/echo_night.py build $R $O/echo --avoid $AV --start-at 84 > $O/echo.log 2>&1
  python $G/wall_night.py build $R $O/wall --avoid $AV --start-at 84 > $O/wall.log 2>&1
  python $G/demon_night.py build $R $O/demon_old --avoid $AV > $O/demon_old.log 2>&1
  python $G/q90_rz.py build $R $O/q90 > $O/q90.log 2>&1
  python $G/demon_night.py build $R $O/demon_rule --place-readout results/echo-night-2026-12-21/pre/readout.json \
    --place-avoid results/edge-repeat-F-2026-12-12/edges/avoid_edges.json \
    --place-avoid results/avoid-pays-2026-12-18/avoid_edges_e.json --place-not-on $O/q90 > $O/demon_rule.log 2>&1
 done
 n=0; d=0
 for b in echo wall demon_old q90 demon_rule; do
  B=$F/out_${rec}_before/$b; A=$F/out_${rec}_after/$b
  [ -d $B ] || { echo "NO BUILD $rec/$b (before)"; tail -2 $F/out_${rec}_before/$b.log; continue; }
  while read f; do n=$((n+1)); cmp -s $B/$f $A/$f || { d=$((d+1)); echo "DIFF $rec/$b/$f"; }; done < <(cd $B && find . -type f \( -name check.json -o -name answers.json -o -name placement.json -o -path './runs/*' \) | sort)
  nb=$(cd $B && find . -type f | wc -l); na=$(cd $A && find . -type f | wc -l); [ $nb = $na ] || echo "FILE COUNT $rec/$b $nb $na"
 done
 echo "$rec: $n files compared, $d differ"
done
