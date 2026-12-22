#!/usr/bin/env bash
# DRAFT 2026-12-23 (workplace Claude; author The Architect): the run script for the demon night with both riders: the
# qubit-90 part in the demon's joined job (prereg/drafts-2026-12-22g/demon_q90_night.md) and the third job of the
# verdict-accuracy count (prereg/drafts-2026-12-22l/verdict_accuracy.md). Made from
# notes/drafts_2026-12-22g/run_demon_q90.sh (kept) with notes/drafts_2026-12-22n/third_job_block.sh (kept) pasted in
# and called after the joined job is scored: the order is the readout job, the joined job, the third job, each after
# its own queue check; a stop of the third job leaves the first two untouched (it only leaves the third unsent). In a
# dry run all three are built and checked on the recorded fetch_in, then the script stops before sending.
# DECL is the commit that declares the three files (demon_q90_night, verdict_accuracy, check_cost).
# The lines below from the earlier scripts' heads still apply:
# DRAFT 2026-12-22g (workplace Claude; author The Architect): the run script for the demon night with the qubit-90
# part riding (prereg/drafts-2026-12-22g/demon_q90_night.md; DECL: the declaring commit, filled at home), made from
# notes/drafts_2026-12-17f/run_demon.sh (kept) with only the main job's lines changed: the qubit-90 part is built and
# checked first; the demon part is placed by the rule of notes/drafts_2026-12-22g/README.md (gpu/demon_place.py, not on
# the qubit-90 part's qubits) and checked; a beside line compares the night's B, A, C with the declaration's
# (placement_vs_expected.txt; a difference does not stop the night, the night's holds); the two parts are joined into
# one job (q90_rz.py ride); after collect, q90_rz.py score --unride writes each part's counts back and scores the
# qubit-90 part, then the demon part is scored by its own tool; beside steps (tools/beside_shares.py) for both parts.
# In a dry run, made-up readout counts (never a result) are scored and both beside lines are run on them.
# The lines below from the demon script's head still apply:
# DRAFT (workplace Claude, 2026-12-17 f; author The Architect): home's run script for the demon night, in form B
# (made from notes/drafts_2026-12-17/run_twirl_arrow.sh with only the main job's lines changed; prereg/drafts-2026-12-07/demon_night.md, decision E of
# 2026-12-17: the small readout job first, read beside only; then a second fetch and
# queue check, then the main job, built on the first fetch's record). psf-os 0.4.1 and qiskit 2.6.x
# (the owner, 2026-12-15 08:08 CET). In the form of tools/run_declared_night.sh and home's run scripts: the declaring
# commit and the versions checked, the queue checked before each job, a stop before each job is sent, no main job
# unless the readout job was collected, the notebook put back on every
# exit (trap). No git network step (the GitHub step, VPN ON, comes before; this script runs with VPN OFF). It handles
# no API key and reads no calibration number.
#   NB        the notebook's git checkout (must hold DECL; clean)
#   PSFOS     psf-os at 0.4.1 (e617126, or the release commit 5343b0f)
#   PSFVERIFY psf-verify 0.1.0 (psf-os 0.4.1 imports psf_verify.assent); leave empty if psf-verify is installed
#   OUT_ROOT  where the night's folder is made
#   DECL      the declaring commit
#   CONFIRM (1)       1: wait for Enter before sending; 0: send without asking
#   DRY_FETCH_IN      a recorded fetch_in folder: copied in place of the fetch; both jobs are built and checked on it
#                     and the script stops before sending (nothing reaches IBM)
#   NIGHT_MACHINE     written into versions.txt as "machine: ..." (home passes NIGHT_MACHINE=home; empty: unknown)
#   (2026-12-18 c) OPENBLAS_CORETYPE=Haswell is exported by the script itself (the owner's decision 1 of 2026-12-18)
# Copy this script out of the notebook before running it (it moves the notebook to DECL).
set -euo pipefail
STOPPED=0
stop() { echo "STOP: $*"; STOPPED=1; exit 1; }
for v in NB PSFOS OUT_ROOT DECL; do [ -n "${!v:-}" ] || stop "$v is not set (see the head of this script)"; done
PSFVERIFY=${PSFVERIFY:-}
CONFIRM=${CONFIRM:-1}
DRY_FETCH_IN=${DRY_FETCH_IN:-}
DEV=ibm_fez       # fixed by the declaration
EXPECTED_BAC="2 3 4"   # the declaration's B, A, C on the 2026-12-21 record (beside only)
PLACE="--place-readout results/echo-night-2026-12-21/pre/readout.json --place-avoid results/edge-repeat-F-2026-12-12/edges/avoid_edges.json --place-avoid results/avoid-pays-2026-12-18/avoid_edges_e.json"
MAX_PENDING=3     # at most 3 pending jobs: run
if [ -n "$DRY_FETCH_IN" ]; then DRY_FETCH_IN=$(cd "$DRY_FETCH_IN" 2>/dev/null && pwd) || stop "DRY_FETCH_IN is not a folder"; fi
NB=$(cd "$NB" 2>/dev/null && pwd) || stop "NB is not a folder"
PSFOS=$(cd "$PSFOS" 2>/dev/null && pwd) || stop "PSFOS is not a folder"

# --- versions and the notebook, before anything changes
git -C "$NB" rev-parse --git-dir >/dev/null 2>&1 || stop "NB is not a git checkout"
test -z "$(git -C "$NB" status --porcelain)" || stop "the notebook checkout is not clean"
git -C "$NB" cat-file -e "$DECL^{commit}" 2>/dev/null || stop "the notebook does not hold the declaration's commit $DECL"
case "$(git -C "$PSFOS" rev-parse --short=7 HEAD)" in
  e617126|5343b0f) ;;
  *) stop "psf-os is not at 0.4.1 (e617126 or 5343b0f)";;
esac
export PYTHONPATH="$PSFOS${PSFVERIFY:+:$PSFVERIFY}:$NB"
# the owner's decision of 2026-12-18 (01:31 CET): home and the workplace build the same bytes with OpenBLAS's
# Haswell kernel (notes/home_desk_diff_2026-12-18/); set before any Python line, and the kernel numpy reports checked
export OPENBLAS_CORETYPE=Haswell
KERNEL=$(python - 2>/dev/null <<'PYK' || echo unknown
import ctypes, glob, os, numpy
k = "unknown"
for lib in glob.glob(os.path.join(os.path.dirname(numpy.__file__), "..", "numpy.libs", "*openblas*")):
    L = ctypes.CDLL(lib)
    for fn in ("scipy_openblas_get_corename64_", "scipy_openblas_get_corename", "openblas_get_corename"):
        if hasattr(L, fn):
            f = getattr(L, fn)
            f.restype = ctypes.c_char_p
            k = f().decode()
            break
print(k)
PYK
)
case "$KERNEL" in
  Haswell) echo "OpenBLAS kernel: Haswell (OPENBLAS_CORETYPE=Haswell)";;
  unknown) echo "OpenBLAS kernel: could not be read here; going on with OPENBLAS_CORETYPE=Haswell set";;
  *) stop "OpenBLAS reports the kernel $KERNEL, not Haswell: the bytes would differ from the other machine";;
esac
python -c "import psf_os; assert psf_os.__version__ == '0.4.1', psf_os.__version__" 2>/dev/null || stop "psf-os on the path is not 0.4.1"
python -c "import psf_verify.assent" 2>/dev/null || stop "psf-verify 0.1.0 is not importable (psf-os 0.4.1 needs psf_verify.assent)"
QV=$(python -c "import qiskit; print(qiskit.__version__)" 2>/dev/null) || stop "qiskit is not installed"
case "$QV" in 2.6.*) ;; *) stop "qiskit is $QV; the declaration says 2.6.x";; esac
python -c "import qiskit_ibm_runtime" 2>/dev/null || [ -n "$DRY_FETCH_IN" ] || stop "qiskit-ibm-runtime is not installed"

mkdir -p "$OUT_ROOT" && OUT_ROOT=$(cd "$OUT_ROOT" && pwd) || stop "OUT_ROOT cannot be made"
OUT="$OUT_ROOT/demon_q90_vt_night_$(TZ=Europe/Zurich date +%F)"
if [ -e "$OUT" ]; then n=2; while [ -e "${OUT}_$n" ]; do n=$((n + 1)); done; OUT="${OUT}_$n"; fi
mkdir "$OUT"
if [ -n "$DRY_FETCH_IN" ]; then cp -r "$DRY_FETCH_IN" "$OUT/fetch_in" || stop "the recorded fetch_in could not be copied"; fi

# --- the declaration's commit; the notebook is put back on every exit
BACK=$(git -C "$NB" symbolic-ref -q --short HEAD || git -C "$NB" rev-parse HEAD)
SENT=0
on_exit() {
  rc=$?
  if [ "$rc" != 0 ] && [ "$STOPPED" = 0 ] && [ "$SENT" = 0 ]; then echo "STOP: a line above failed (exit $rc): nothing was sent"; fi
  if [ "$rc" != 0 ] && [ "$STOPPED" = 0 ] && [ "$SENT" = 1 ]; then echo "STOP: a line above failed (exit $rc) after a send was started: see $OUT/pre/job, $OUT/ride/job and $OUT/vt/job"; fi
  git -C "$NB" checkout -q "$BACK" && echo "notebook back at $BACK"
}
trap on_exit EXIT
cd "$NB"
git checkout -q "$DECL"
echo "notebook at $(git rev-parse --short=8 HEAD) (declaration $DECL); psf-os 0.4.1; qiskit $QV; device $DEV"

# --- the main job's builds (both parts on the first fetch's record), checks and the joining; used by both paths
main_build() {
  python gpu/q90_rz.py build "$OUT/fetch_in/$DEV/dev" "$OUT/q90" 2>&1 | tee "$OUT/build_q90.txt" || return 1
  python gpu/q90_rz.py check "$OUT/q90" "$OUT/fetch_in/$DEV/dev" 2>&1 | tee "$OUT/check_q90.txt" || true
  tail -n 1 "$OUT/check_q90.txt" | grep -q "check ALL PASS$" || return 1
  python gpu/demon_night.py build "$OUT/fetch_in/$DEV/dev" "$OUT/demon" $PLACE --place-not-on "$OUT/q90" 2>&1 | tee "$OUT/build.txt" || return 1
  python gpu/demon_night.py check "$OUT/demon" "$OUT/fetch_in/$DEV/dev" 2>&1 | tee "$OUT/check.txt" || true
  tail -n 1 "$OUT/check.txt" | grep -q "check ALL PASS$" || return 1
  BAC=$(python -c "import json,sys; print(*json.load(open(sys.argv[1]))['chain'])" "$OUT/demon/placement.json")  || return 1
  if [ "$BAC" = "$EXPECTED_BAC" ]; then echo "B, A, C = $BAC: SAME AS THE DECLARATION'S ($EXPECTED_BAC)"
  else echo "B, A, C = $BAC: DIFFERENT FROM THE DECLARATION'S ($EXPECTED_BAC); the night's holds (beside, no word)"; fi | tee "$OUT/placement_vs_expected.txt"
  python gpu/q90_rz.py ride "$OUT/demon" "$OUT/q90" "$OUT/ride" "$OUT/fetch_in/$DEV/dev" 2>&1 | tee "$OUT/ride.txt" || return 1
}

third_job() {
  if [ -n "$DRY_FETCH_IN" ]; then cp -r "$DRY_FETCH_IN" "$OUT/fetch_in_vt" && echo "DRY RUN: the recorded fetch_in copied as fetch_in_vt"
  else python gpu/daily_fetch.py "$OUT/fetch_in_vt"; fi
  if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in_vt/queue.json" $DEV --max-pending $MAX_PENDING 2>&1 | tee "$OUT/queue_vt.txt"; then
    echo "STOP (third job only): 4 or more pending jobs on $DEV: the third job not sent (as declared)"; return 0; fi
  if ! python gpu/ffxx91.py "$OUT/fetch_in/$DEV/dev" "$OUT/vt" "$OUT/vt_answers.json" --n 33 --thetas 0.7853981633974483 \
       --steps 4,8,12 --twin --sentinel-fallback same_qubits 2>&1 | tee "$OUT/build_vt.txt"; then
    echo "STOP (third job only): its build stopped: not sent"; return 0; fi
  python gpu/twin_check.py "$OUT/vt" "$OUT/vt_answers_twin.json" 2>&1 | tee "$OUT/twin_check_vt.txt" || true
  python gpu/hub_check.py "$OUT/vt" "$OUT/vt_answers.json" --mps-steps 4 2>&1 | tee "$OUT/hub_check_vt.txt" || true
  if ! tail -n 1 "$OUT/twin_check_vt.txt" | grep -q "ALL PASS$" || ! tail -n 1 "$OUT/hub_check_vt.txt" | grep -q "ALL PASS$"; then
    echo "STOP (third job only): a check did not pass: not sent"; return 0; fi
  sha256sum "$OUT/vt_answers.json" "$OUT/vt_answers_twin.json" | sed "s#$OUT/##" | tee "$OUT/vt_answers.sha256"
  if [ -n "$DRY_FETCH_IN" ]; then echo "DRY RUN: the third job built and checked in $OUT/vt; stopped before sending"; return 0; fi
  if [ "$CONFIRM" = "1" ]; then read -r -p "Read the third job's build line above. Enter sends it; Ctrl-C stops: " _; fi
  python -m psf_os submit --job "$OUT/vt/job"
  python -m psf_os collect --job "$OUT/vt/job" --wait-min 20
  python gpu/verdict_night.py score "$OUT/vt" "$OUT/vt_answers.json" "$OUT/vt_answers_twin.json" 2>&1 | tee "$OUT/score_vt.txt"
}

# --- the declaration's device procedure, part 1: the small readout job (beside only: no word, no placement)
if [ -n "$DRY_FETCH_IN" ]; then echo "DRY RUN: the recorded fetch_in was copied (daily_fetch not run)"
else python gpu/daily_fetch.py "$OUT/fetch_in"; fi
if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in/queue.json" $DEV --max-pending $MAX_PENDING 2>&1 | tee "$OUT/queue_pre.txt"; then
  stop "4 or more pending jobs on $DEV: neither job sent (as declared)"; fi
if ! python gpu/readout_pre.py build "$OUT/fetch_in/$DEV/dev" "$OUT/pre" 2>&1 | tee "$OUT/build_pre.txt"; then
  stop "the readout job's build stopped: nothing sent"; fi
python gpu/readout_pre.py check "$OUT/pre" "$OUT/fetch_in/$DEV/dev" 2>&1 | tee "$OUT/check_pre.txt" || true
tail -n 1 "$OUT/check_pre.txt" | grep -q "check ALL PASS$" || stop "the readout job's check did not pass: nothing sent"
if [ -n "$DRY_FETCH_IN" ]; then
  # dry run: the main job is built and checked on the same record too, then stop (nothing is sent)
  main_build || stop "the main job's build or check did not pass"
  # dry run only: made-up readout counts (never a result), so that the beside lines are seen to come out
  python gpu/readout_pre.py fake "$OUT/pre" --seed 20261222 2>&1 | tee "$OUT/dry_fake_pre.txt"
  python gpu/readout_pre.py score "$OUT/pre" 2>&1 | tee "$OUT/dry_score_pre.txt"
  python tools/beside_shares.py "$OUT/pre/readout.json" "$OUT/demon/job/manifest.json" 2>&1 | tee "$OUT/dry_beside.txt"
  python tools/beside_shares.py "$OUT/pre/readout.json" "$OUT/q90/job/manifest.json" 2>&1 | tee "$OUT/dry_beside_q90.txt"
  third_job
  echo "DRY RUN: stopped before sending. All three jobs built and checked in $OUT (the beside lines above are from made-up counts)"; exit 0; fi
if [ "$CONFIRM" = "1" ]; then read -r -p "Read the readout job's build line above. Enter sends it; Ctrl-C stops: " _; fi
SENT=1
python -m psf_os submit --job "$OUT/pre/job"
python -m psf_os collect --job "$OUT/pre/job" --wait-min 20
python gpu/readout_pre.py score "$OUT/pre" 2>&1 | tee "$OUT/score_pre.txt"
test -s "$OUT/pre/readout.json" || stop "the readout job was not collected and scored: no main job (as declared)"

# --- part 2: the second fetch and queue check, then the main job (on the first fetch's record)
python gpu/daily_fetch.py "$OUT/fetch_in_main"
if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in_main/queue.json" $DEV --max-pending $MAX_PENDING 2>&1 | tee "$OUT/queue_main.txt"; then
  stop "4 or more pending jobs on $DEV at the second fetch: the main job not sent (as declared)"; fi
main_build || stop "the main job's build or check did not pass: not sent"
if [ "$CONFIRM" = "1" ]; then read -r -p "Read the build lines above (B, A, C and the joined job). Enter sends the main job; Ctrl-C stops: " _; fi
python -m psf_os submit --job "$OUT/ride/job"
python -m psf_os collect --job "$OUT/ride/job" --wait-min 20
python gpu/q90_rz.py score "$OUT/q90" --unride "$OUT/ride" "$OUT/demon" 2>&1 | tee "$OUT/score_q90.txt"
python gpu/demon_night.py score "$OUT/demon" 2>&1 | tee "$OUT/score.txt"
python tools/beside_shares.py "$OUT/pre/readout.json" "$OUT/demon/job/manifest.json" 2>&1 | tee "$OUT/beside.txt"
python tools/beside_shares.py "$OUT/pre/readout.json" "$OUT/q90/job/manifest.json" 2>&1 | tee "$OUT/beside_q90.txt"
# --- part 3: the third job (verdict accuracy); its own fetch and queue check; a stop here leaves the jobs above as they are
third_job
pip list 2>/dev/null | grep -i -E "^(qiskit|qiskit-aer|qiskit-ibm-runtime|numpy) " > "$OUT/versions.txt" || true
python --version >> "$OUT/versions.txt"
echo "psf-os 0.4.1 ($(git -C "$PSFOS" rev-parse --short=7 HEAD)); notebook $DECL" >> "$OUT/versions.txt"
echo "openblas_coretype: ${OPENBLAS_CORETYPE}" >> "$OUT/versions.txt"
echo "openblas_kernel: ${KERNEL}" >> "$OUT/versions.txt"
echo "machine: ${NIGHT_MACHINE:-unknown}" >> "$OUT/versions.txt"
echo "DONE: $OUT"
