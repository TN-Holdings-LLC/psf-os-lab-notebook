#!/usr/bin/env bash
# F3: (a) the committed avoid lists rebuilt from their committed folders; (b) beside, with score_raw.json made on a copy
cd "$NB"
for p in "results/edge-scan-2026-12-07/edges results/edge-scan-2026-12-07/avoid_edges.json" \
         "results/edge-repeat-K-2026-12-09/edges_kingston results/edge-repeat-K-2026-12-09/edges_kingston/avoid_edges.json" \
         "results/edge-repeat-F-2026-12-12/edges results/edge-repeat-F-2026-12-12/edges/avoid_edges.json"; do
  set -- $p; T=$(mktemp -d)
  python tools/avoid_edges.py score $1 $T/a.json > /dev/null
  python -c "import json,sys; a,b=(json.load(open(f)) for f in sys.argv[1:3]); [d.pop('source',None) for d in (a,b)]; print('(a)', 'SAME' if a==b else 'DIFF', sys.argv[3])" $2 $T/a.json $2
  cp -r $1/. $T/scan/ 2>/dev/null || { mkdir -p $T/scan; cp -r $1/. $T/scan/; }
  [ -f $T/scan/job/raw_counts.json ] || gunzip -k $T/scan/job/raw_counts.json.gz 2>/dev/null
  python gpu/edge_scan.py score $T/scan > /dev/null
  python tools/avoid_edges.py score $T/scan $T/b.json > /dev/null
  python -c "
import json,sys
a,b=(json.load(open(f)) for f in sys.argv[1:3])
ea={e['edge'] for e in a['edges'] if 'b' in e['reasons']}; eb={e['edge'] for e in b['edges'] if 'b' in e['reasons']}
print('(b) beside: reason b by d_raw against by rounded d: out', sorted(ea-eb), 'in', sorted(eb-ea), sys.argv[3])" $2 $T/b.json $1
  rm -rf $T
done
