#!/usr/bin/env bash
# F4: builds before (commit 6524bf1a's gpu/) and after (the working tree's gpu/) on the newest fez record
set -uo pipefail
cd "$NB"; F=${SCRATCH:?set SCRATCH to a scratch folder}/f4; rm -rf $F; mkdir -p $F/gpu_before
git archive 6524bf1a gpu | tar -x -C $F/gpu_before --strip-components=1; cp -r gpu $F/gpu_after
R=results/demon-q90-vt-night-2026-12-24/fetch_in/ibm_fez/dev; AV=results/edge-scan-2026-12-07/avoid_edges.json
# both builds write into the same folder ($F/run, then moved), so paths written into reports are the same
for v in before after; do G=$F/gpu_$v; O=$F/run; rm -rf $O; mkdir -p $O
  python $G/echo_night.py build $R $O/echo --avoid $AV --start-at 84 > $O/echo.log 2>&1
  python $G/wall_night.py build $R $O/wall --avoid $AV --start-at 84 > $O/wall.log 2>&1
  python $G/demon_night.py build $R $O/demon_old --avoid $AV > $O/demon_old.log 2>&1
  python $G/q90_rz.py build $R $O/q90 > $O/q90.log 2>&1
  python $G/demon_night.py build $R $O/demon_rule --place-readout results/echo-night-2026-12-21/pre/readout.json \
    --place-avoid results/edge-repeat-F-2026-12-12/edges/avoid_edges.json \
    --place-avoid results/avoid-pays-2026-12-18/avoid_edges_e.json --place-not-on $O/q90 > $O/demon_rule.log 2>&1
  python $G/readout_pre.py build $R $O/pre > $O/pre.log 2>&1
  python $G/ffxx91.py $R $O/vt $O/vt_answers.json --n 33 --thetas 0.7853981633974483 --steps 4,8,12 --twin \
    --sentinel-fallback same_qubits > $O/vt.log 2>&1
  mv $O $F/out_$v
done
python - "$F" <<'PY'
import json, os, sys, hashlib
F = sys.argv[1]; B, A = F + "/out_before", F + "/out_after"
def files(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs)
fb, fa = files(B), files(A)
diff = []
for f in fb:
    if f.endswith(".log"):
        continue
    if f not in fa:
        diff.append("MISSING AFTER " + f); continue
    x, y = open(B + "/" + f, "rb").read(), open(A + "/" + f, "rb").read()
    if x != y and f.endswith("job/manifest.json"):
        a, b = json.loads(x), json.loads(y); a.pop("written", None); b.pop("written", None); x, y = a == b, True
        if x is True: continue
    if x != y:
        diff.append("DIFF " + f)
new = [f for f in fa if f not in fb]
notlog = [f for f in new if "/logical/" not in "/" + f]
bad = []
for d in sorted({os.path.dirname(f) for f in new if f.endswith("SHA256SUMS")}):
    for line in open(A + "/" + d + "/SHA256SUMS"):
        h, n = line.split()
        if hashlib.sha256(open(A + "/" + d + "/" + n, "rb").read()).hexdigest() != h:
            bad.append(d + "/" + n)
per = {}
for f in new:
    per[f.split("/")[0]] = per.get(f.split("/")[0], 0) + 1
print(f"f4: {len([f for f in fb if not f.endswith('.log')])} files before; differing {len(diff)}; new {len(new)} "
      f"(outside logical/: {len(notlog)}); SHA256SUMS mismatches {len(bad)}; new per build {per}")
for x in diff + notlog + bad:
    print("  ", x)
PY
