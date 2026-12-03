#!/usr/bin/env bash
# The DD night, 2026-12-03, ibm_fez fixed (prereg/ohm_ruler_dd_night_2026-12-03b.md, declared in 2af40763; the first declaration f90cbed6 stopped at its queue rule).
# Run with VPN OFF, after the GitHub step (VPN ON) is done. No git network step in here.
# The workplace's draft notes/dd_night_2026-12-03/run_dd_night.sh with DECL and the four folders filled in by home;
# nothing else changed. The lines from daily_fetch to score are the declaration's device procedure (rule 6 run at the
# workplace and at home: PASS 7, FAIL 0, SKIPPED 3). ibm_fez is fixed; the pick rule is recorded only; the queue rule
# stops the night at 4 or more pending jobs on ibm_fez; no run if ibm_fez does not build or a check fails.
set -euo pipefail
DECL=2af40763
P=/mnt/c/Users/Administrator/Desktop/psf_zero_project
NB=$HOME/or_nb             # notebook clone from GitHub (made in the GitHub step), at 2af40763 or later
PSFOS=$HOME/rel033b_psfos  # psf-os at v0.3.3 (e652257), the release clone
OUT=$P/dd_night_2026-12-03b
ANS=$P/ohm_ruler_answers_L9.json              # sealed, 9 pairs, sha256 e581df9d... (the 11-25 file)

cd "$NB"
git merge-base --is-ancestor "$DECL" HEAD || { echo "STOP: notebook does not hold $DECL"; exit 1; }
git checkout -q "$DECL"
test "$(git -C "$PSFOS" rev-parse --short=7 HEAD)" = "e652257" || { echo "STOP: psf-os is not at e652257"; exit 1; }
test -z "$(git status --porcelain)" || { echo "STOP: notebook worktree not clean"; exit 1; }
export PYTHONPATH="$PSFOS:$NB"
python -c "import psf_os; assert psf_os.__version__ == '0.3.3', psf_os.__version__; print('psf-os', psf_os.__version__)"
test "$(sha256sum "$ANS" | cut -c1-16)" = "e581df9d4fbb99ca" || { echo "STOP: answers file sha256"; exit 1; }
test ! -e "$OUT" || { echo "STOP: $OUT exists"; exit 1; }
mkdir -p "$OUT"

python gpu/daily_fetch.py "$OUT/fetch_in"
python gpu/ohm_ruler_night.py pick "$OUT/fetch_in/queue.json" > "$OUT/pick_rule.txt" || echo "pick rule not recorded (error); it decides nothing" > "$OUT/pick_rule_error.txt"   # recorded only; DEV is fixed below
DEV=ibm_fez   # fixed by the declaration
echo "ibm_fez (fixed by the declaration; the queue rule below may stop the night)" > "$OUT/pick.txt"
if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in/queue.json" $DEV --max-pending 3 2>&1 | tee "$OUT/queue.txt"; then
  echo "STOP: 4 or more pending jobs on ibm_fez: no run tonight (as declared)"; exit 1; fi
if ! python gpu/ohm_ruler_night5.py build5 "$OUT/fetch_in/$DEV/dev" "$OUT/base" "$ANS" "$OUT/base_answers" --pairs-t 1:7 3:7 4:9 2>&1 | tee "$OUT/build.txt"; then
  echo "STOP: ibm_fez does not build: no run, no other device (as declared)"; exit 1; fi
echo "$DEV" > "$OUT/device.txt"
python gpu/ohm_ruler_night5.py check5 "$OUT/base" "$OUT/base_answers" 2>&1 | tee "$OUT/check.txt" || true
tail -n 1 "$OUT/check.txt" | grep -q "^ALL .*PASS$" || { echo "STOP: check5 did not pass (its last line): not run"; exit 1; }
if ! python gpu/ohm_ruler_dd.py build "$OUT/base" "$OUT/fetch_in/$DEV/dev" "$OUT/dd" --seq xx --min-window 0 2>&1 | tee "$OUT/build_dd.txt"; then
  echo "STOP: the DD build failed: not run"; exit 1; fi
python gpu/ohm_ruler_dd.py check "$OUT/dd" 2>&1 | tee "$OUT/check_dd.txt" || true
tail -n 1 "$OUT/check_dd.txt" | grep -q "^dd check ALL PASS$" || { echo "STOP: the DD check did not pass: not run"; exit 1; }
python -m psf_os submit --job "$OUT/dd/job"
python -m psf_os collect --job "$OUT/dd/job" --wait-min 20
python gpu/ohm_ruler_dd.py score "$OUT/dd" "$OUT/base_answers" --tau 0.3 2>&1 | tee "$OUT/score.txt"
pip list 2>/dev/null | grep -i -E "^(qiskit|qiskit-aer|qiskit-ibm-runtime|numpy|quimb) " > "$OUT/versions.txt" || true
python --version >> "$OUT/versions.txt"
echo "DONE: $OUT"
