#!/usr/bin/env bash
# DRAFT (workplace Claude, 2026-12-03; author The Architect): the run script for the DD night
# (prereg/ohm_ruler_dd_night_2026-12-03.md), in home's 11-27 form as kept in
# notes/ohm_ruler67_2026-11-30/run_ohm_ruler6_night_2026-12-01.sh. Home fills in DECL (the declaring commit) and the
# four folders below on the day; nothing else should need to change.
# Run with VPN OFF, after the GitHub step (VPN ON) is done. No git network step in here.
# The lines from daily_fetch to score are the declaration's device procedure, word for word but for OUT and the answers
# file (rule 6 checked them with tools/procedure_dry.py on the 12-01 ibm_fez record). ibm_fez is fixed; the pick rule
# is recorded only; the queue rule stops the night at 3 or more pending jobs on ibm_fez; no run if ibm_fez does not
# build or a check fails (no other device). Each stopping step is written as "if ! cmd | tee ...; then STOP" (or
# "|| true" before a check of the last line): under set -e and pipefail a bare failing pipeline would end the script
# before its STOP line (found by the workplace VS, 2026-12-03); home's 11-27 form has that pattern.
set -euo pipefail
DECL=${DECL:?set DECL to the declaring commit}
P=${P:?set P to the project folder}          # where OUT and the sealed answers are
NB=${NB:?set NB to the notebook clone}        # notebook clone from GitHub (made in the GitHub step)
PSFOS=${PSFOS:?set PSFOS to psf-os at v0.3.3} # the release clone, e652257
OUT=$P/dd_night_2026-12-03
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
if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in/queue.json" $DEV --max-pending 2 2>&1 | tee "$OUT/queue.txt"; then
  echo "STOP: 3 or more pending jobs on ibm_fez: no run tonight (as declared)"; exit 1; fi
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
