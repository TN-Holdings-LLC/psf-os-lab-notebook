#!/usr/bin/env bash
# The edge scan, 2026-12-07, ibm_fez fixed (prereg/edge_scan_2026-12-07.md, declared in 4d660f04).
# Run with VPN OFF, after the GitHub step (VPN ON). No git network step in here. The lines from daily_fetch to score
# are the declaration's device procedure (rule 6 at home: PASS 4, FAIL 0, SKIPPED 3). Each stopping step is written
# as "if ! cmd | tee ...; then STOP" (or "|| true" before a check of the last line).
set -euo pipefail
DECL=4d660f04
P=/mnt/c/Users/Administrator/Desktop/psf_zero_project
NB=$HOME/or_nb             # notebook clone from GitHub, at 4d660f04 or later
PSFOS=$HOME/rel033b_psfos  # psf-os at v0.3.3 (e652257)
OUT=$P/edge_scan_2026-12-07

cd "$NB"
git merge-base --is-ancestor "$DECL" HEAD || { echo "STOP: notebook does not hold $DECL"; exit 1; }
git checkout -q "$DECL"
test "$(git -C "$PSFOS" rev-parse --short=7 HEAD)" = "e652257" || { echo "STOP: psf-os is not at e652257"; exit 1; }
test -z "$(git status --porcelain)" || { echo "STOP: notebook worktree not clean"; exit 1; }
export PYTHONPATH="$PSFOS:$NB"
python -c "import psf_os; assert psf_os.__version__ == '0.3.3', psf_os.__version__; print('psf-os', psf_os.__version__)"
test ! -e "$OUT" || { echo "STOP: $OUT exists"; exit 1; }
mkdir -p "$OUT"

python gpu/daily_fetch.py "$OUT/fetch_in"
DEV=ibm_fez   # fixed by the declaration
if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in/queue.json" $DEV --max-pending 3 2>&1 | tee "$OUT/queue.txt"; then
  echo "STOP: 4 or more pending jobs on ibm_fez: no run tonight (as declared)"; exit 1; fi
if ! python gpu/edge_scan.py build "$OUT/fetch_in/$DEV/dev" "$OUT/edges" --k 0,4,16 --spacing 1 --shots 4000 2>&1 | tee "$OUT/build.txt"; then
  echo "STOP: the build stopped (failed qubit or coupler, or a check): not run"; exit 1; fi
python gpu/edge_scan.py check "$OUT/edges" "$OUT/fetch_in/$DEV/dev" 2>&1 | tee "$OUT/check.txt" || true
tail -n 1 "$OUT/check.txt" | grep -q "^edge_scan check ALL PASS$" || { echo "STOP: check did not pass: not run"; exit 1; }
python -m psf_os submit --job "$OUT/edges/job"
python -m psf_os collect --job "$OUT/edges/job" --wait-min 20
python gpu/edge_scan.py score "$OUT/edges" 2>&1 | tee "$OUT/score.txt"
pip list 2>/dev/null | grep -i -E "^(qiskit|qiskit-aer|qiskit-ibm-runtime|numpy) " > "$OUT/versions.txt" || true
python --version >> "$OUT/versions.txt"
echo "DONE: $OUT"
