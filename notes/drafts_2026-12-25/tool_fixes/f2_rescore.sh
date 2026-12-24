#!/usr/bin/env bash
# F2 (a): every committed edge scan rescored on a copy with the working tree's gpu/edge_scan.py
cd "$NB"; n=0; bad=0
for s in $(git ls-files 'results/**/score.json' | xargs grep -l '"falls"' | xargs -n1 dirname | sort); do
  T=$(mktemp -d); cp -r $s/. $T/; [ -f $T/job/raw_counts.json ] || gunzip -k $T/job/raw_counts.json.gz 2>/dev/null
  python gpu/edge_scan.py score $T > /dev/null 2>&1 || { echo "FAILED $s"; bad=$((bad+1)); continue; }
  n=$((n+1)); r=SAME
  cmp -s $s/score.json $T/score.json || { r=DIFF; bad=$((bad+1)); }
  cmp -s $s/score.txt $T/score.txt || { r="$r txt-DIFF"; bad=$((bad+1)); }
  test -s $T/score_raw.json && raw="raw $(python -c "import json,sys;print(json.load(open(sys.argv[1]))['edges'])" $T/score_raw.json) edges" || { raw="NO RAW"; bad=$((bad+1)); }
  echo "$r  $s  ($raw)"; rm -rf $T
done
echo "f2: $n scans rescored, $bad problems"
