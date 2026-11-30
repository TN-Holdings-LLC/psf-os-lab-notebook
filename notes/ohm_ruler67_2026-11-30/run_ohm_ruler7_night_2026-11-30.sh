#!/usr/bin/env bash
# Ohm rulers, the seventh night, 2026-11-30, ibm_kingston fixed (prereg/ohm_ruler7_night_2026-11-30.md, declared in def0f9f1).
# Run with VPN OFF, after the GitHub step (VPN ON) is done. No git network step in here.
# The build line is the declaration's, word for word (rule 6 checked it on the 11-27 ibm_kingston record, at the workplace
# and at home). Home's 11-27 form, with the device fixed and "no run if ibm_kingston does not build or check5 fails".
set -euo pipefail
P=/mnt/c/Users/Administrator/Desktop/psf_zero_project
NB=$HOME/or_nb             # notebook clone from GitHub (made in the GitHub step), at def0f9f1 or later
PSFOS=$HOME/rel033b_psfos  # psf-os at v0.3.3 (e652257), the release clone
OUT=$P/or7_night_2026-11-30
ANS=$P/ohm_ruler_answers_L9.json   # sealed, 9 pairs, sha256 e581df9d... (the 11-25 file)

cd "$NB"
git merge-base --is-ancestor def0f9f1 HEAD || { echo "STOP: notebook does not hold def0f9f1"; exit 1; }
git checkout -q def0f9f1
test "$(git -C "$PSFOS" rev-parse --short=7 HEAD)" = "e652257" || { echo "STOP: psf-os is not at e652257"; exit 1; }
test -z "$(git status --porcelain)" || { echo "STOP: notebook worktree not clean"; exit 1; }
export PYTHONPATH="$PSFOS:$NB"
python -c "import psf_os; assert psf_os.__version__ == '0.3.3', psf_os.__version__; print('psf-os', psf_os.__version__)"
test "$(sha256sum "$ANS" | cut -c1-16)" = "e581df9d4fbb99ca" || { echo "STOP: answers file sha256"; exit 1; }
test ! -e "$OUT" || { echo "STOP: $OUT exists"; exit 1; }
mkdir -p "$OUT"

python gpu/daily_fetch.py "$OUT/fetch_in"
DEV=ibm_kingston   # fixed by the declaration; the queue is recorded in fetch_in/queue.json and decides nothing
echo "ibm_kingston (fixed by the declaration; queue recorded, not used)" > "$OUT/pick.txt"
python gpu/ohm_ruler_night5.py build5 "$OUT/fetch_in/$DEV/dev" "$OUT/or7" "$ANS" "$OUT/or7_answers" --pairs-t 1:7 3:7 4:9 2>&1 | tee "$OUT/build.txt"
test "${PIPESTATUS[0]}" -eq 0 || { echo "STOP: ibm_kingston does not build: no run, no other device (as declared)"; exit 1; }
echo "$DEV" > "$OUT/device.txt"
python gpu/ohm_ruler_night5.py check5 "$OUT/or7" "$OUT/or7_answers" 2>&1 | tee "$OUT/check.txt"
tail -n 1 "$OUT/check.txt" | grep -q "^ALL .*PASS$" || { echo "STOP: check5 did not pass (its last line): not run"; exit 1; }
python -m psf_os submit --job "$OUT/or7/job"
python -m psf_os collect --job "$OUT/or7/job" --wait-min 20
python gpu/ohm_ruler_night5.py score5 "$OUT/or7" "$OUT/or7_answers" --tau 0.3 2>&1 | tee "$OUT/score.txt"
pip list 2>/dev/null | grep -i -E "^(qiskit|qiskit-aer|qiskit-ibm-runtime|numpy|quimb) " > "$OUT/versions.txt" || true
python --version >> "$OUT/versions.txt"
echo "DONE: $OUT"
