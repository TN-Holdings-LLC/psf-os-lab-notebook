#!/usr/bin/env bash
# DRAFT 2026-12-25b (workplace Claude; author The Architect): the run script for a night of the readout job and the
# verdict batch only, on ibm_fez (prereg/verdict_accuracy_2026-12-24.md with prereg/drafts-2026-12-25b/verdict_accuracy_addendum.md). Made from notes/drafts_2026-12-23/run_demon_q90_vt.sh (kept): its
# head (versions, the declaration's commit, the notebook put back on every exit, OPENBLAS_CORETYPE=Haswell), its small
# readout job and its third-job block, with the demon night's joined job taken out. The readout job is read beside
# only; the batch does not depend on it (a readout job not sent or not collected does not stop the batch). Each job
# has its own fetch and queue check (at most 3 pending, or that job is not sent). The batch is built on the night's
# first fetch's record. No git network step (the GitHub step, VPN ON, comes before; this script runs with VPN OFF).
# It handles no API key and reads no calibration number.
#   NB        the notebook's git checkout (must hold DECL; clean)
#   PSFOS     psf-os at 0.4.1 (e617126, or the release commit 5343b0f)
#   PSFVERIFY psf-verify (psf-os 0.4.1 imports psf_verify.assent); leave empty if psf-verify is installed
#   OUT_ROOT  where the night's folder is made
#   DECL      the declaring commit
#   CONFIRM (1)       1: wait for Enter before each send; 0: send without asking
#   DRY_FETCH_IN      a recorded fetch_in folder: copied in place of the fetches; both jobs are built and checked on it
#                     and the script stops before sending (nothing reaches IBM)
#   NIGHT_MACHINE     written into versions.txt as "machine: ..."
# Copy this script out of the notebook before running it (it moves the notebook to DECL).
set -euo pipefail
STOPPED=0
stop() { echo "STOP: $*"; STOPPED=1; exit 1; }
for v in NB PSFOS OUT_ROOT DECL; do [ -n "${!v:-}" ] || stop "$v is not set (see the head of this script)"; done
PSFVERIFY=${PSFVERIFY:-}
CONFIRM=${CONFIRM:-1}
DRY_FETCH_IN=${DRY_FETCH_IN:-}
DEV=ibm_fez       # fixed by the declaration
MAX_PENDING=3     # at most 3 pending jobs: run
if [ -n "$DRY_FETCH_IN" ]; then DRY_FETCH_IN=$(cd "$DRY_FETCH_IN" 2>/dev/null && pwd) || stop "DRY_FETCH_IN is not a folder"; fi
NB=$(cd "$NB" 2>/dev/null && pwd) || stop "NB is not a folder"
PSFOS=$(cd "$PSFOS" 2>/dev/null && pwd) || stop "PSFOS is not a folder"

git -C "$NB" rev-parse --git-dir >/dev/null 2>&1 || stop "NB is not a git checkout"
test -z "$(git -C "$NB" status --porcelain)" || stop "the notebook checkout is not clean"
git -C "$NB" cat-file -e "$DECL^{commit}" 2>/dev/null || stop "the notebook does not hold the declaration's commit $DECL"
case "$(git -C "$PSFOS" rev-parse --short=7 HEAD)" in
  e617126|5343b0f) ;;
  *) stop "psf-os is not at 0.4.1 (e617126 or 5343b0f)";;
esac
export PYTHONPATH="$PSFOS${PSFVERIFY:+:$PSFVERIFY}:$NB"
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
python -c "import psf_verify.assent" 2>/dev/null || stop "psf-verify is not importable (psf-os 0.4.1 needs psf_verify.assent)"
QV=$(python -c "import qiskit; print(qiskit.__version__)" 2>/dev/null) || stop "qiskit is not installed"
case "$QV" in 2.6.*) ;; *) stop "qiskit is $QV; the declaration says 2.6.x";; esac
python -c "import qiskit_ibm_runtime" 2>/dev/null || [ -n "$DRY_FETCH_IN" ] || stop "qiskit-ibm-runtime is not installed"

mkdir -p "$OUT_ROOT" && OUT_ROOT=$(cd "$OUT_ROOT" && pwd) || stop "OUT_ROOT cannot be made"
OUT="$OUT_ROOT/vt_night_fez_$(TZ=Europe/Zurich date +%F)"
if [ -e "$OUT" ]; then n=2; while [ -e "${OUT}_$n" ]; do n=$((n + 1)); done; OUT="${OUT}_$n"; fi
mkdir "$OUT"

BACK=$(git -C "$NB" symbolic-ref -q --short HEAD || git -C "$NB" rev-parse HEAD)
SENT=0
on_exit() {
  rc=$?
  if [ "$rc" != 0 ] && [ "$STOPPED" = 0 ] && [ "$SENT" = 0 ]; then echo "STOP: a line above failed (exit $rc): nothing was sent"; fi
  if [ "$rc" != 0 ] && [ "$STOPPED" = 0 ] && [ "$SENT" = 1 ]; then echo "STOP: a line above failed (exit $rc) after a send was started: see $OUT/pre/job and $OUT/vt/job"; fi
  git -C "$NB" checkout -q "$BACK" && echo "notebook back at $BACK"
}
trap on_exit EXIT
cd "$NB"
git checkout -q "$DECL"
echo "notebook at $(git rev-parse --short=8 HEAD) (declaration $DECL); psf-os 0.4.1; qiskit $QV; device $DEV"

# --- the first fetch (the batch is built on its record), then the small readout job (beside only)
if [ -n "$DRY_FETCH_IN" ]; then cp -r "$DRY_FETCH_IN" "$OUT/fetch_in" && echo "DRY RUN: the recorded fetch_in copied (daily_fetch not run)"
else python gpu/daily_fetch.py "$OUT/fetch_in"; fi
test -d "$OUT/fetch_in/$DEV/dev" || stop "the fetch holds no record of $DEV: nothing sent"
readout_job() {
  if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in/queue.json" $DEV --max-pending $MAX_PENDING 2>&1 | tee "$OUT/queue_pre.txt"; then
    echo "readout job not sent: 4 or more pending jobs on $DEV (the batch goes on, as declared)"; return 0; fi
  if ! python gpu/readout_pre.py build "$OUT/fetch_in/$DEV/dev" "$OUT/pre" 2>&1 | tee "$OUT/build_pre.txt"; then
    echo "readout job not sent: its build stopped (the batch goes on)"; return 0; fi
  python gpu/readout_pre.py check "$OUT/pre" "$OUT/fetch_in/$DEV/dev" 2>&1 | tee "$OUT/check_pre.txt" || true
  if ! tail -n 1 "$OUT/check_pre.txt" | grep -q "check ALL PASS$"; then
    echo "readout job not sent: its check did not pass (the batch goes on)"; return 0; fi
  if [ -n "$DRY_FETCH_IN" ]; then
    python gpu/readout_pre.py fake "$OUT/pre" --seed 20261222 2>&1 | tee "$OUT/dry_fake_pre.txt"
    python gpu/readout_pre.py score "$OUT/pre" 2>&1 | tee "$OUT/dry_score_pre.txt"
    echo "DRY RUN: the readout job built and checked; made-up counts scored (never a result); not sent"; return 0; fi
  if [ "$CONFIRM" = "1" ]; then read -r -p "Read the readout job's build line above. Enter sends it; Ctrl-C stops: " _; fi
  SENT=1
  python -m psf_os submit --job "$OUT/pre/job" || { echo "readout job: submit failed (the batch goes on)"; return 0; }
  python -m psf_os collect --job "$OUT/pre/job" --wait-min 20 || { echo "readout job: not collected (the batch goes on)"; return 0; }
  python gpu/readout_pre.py score "$OUT/pre" 2>&1 | tee "$OUT/score_pre.txt" || true
}
readout_job

# --- the batch: its own fetch and queue check; built on the first fetch's record
batch_job() {
  if [ -n "$DRY_FETCH_IN" ]; then cp -r "$DRY_FETCH_IN" "$OUT/fetch_in_vt" && echo "DRY RUN: the recorded fetch_in copied as fetch_in_vt"
  else python gpu/daily_fetch.py "$OUT/fetch_in_vt"; fi
  if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in_vt/queue.json" $DEV --max-pending $MAX_PENDING 2>&1 | tee "$OUT/queue_vt.txt"; then
    echo "STOP (batch): 4 or more pending jobs on $DEV: the batch not sent (as declared)"; return 0; fi
  if ! python gpu/ffxx91.py "$OUT/fetch_in/$DEV/dev" "$OUT/vt" "$OUT/vt_answers.json" --n 33 --thetas 0.7853981633974483 \
       --steps 4,8,12 --twin --sentinel-fallback same_qubits 2>&1 | tee "$OUT/build_vt.txt"; then
    echo "STOP (batch): its build stopped: not sent"; return 0; fi
  python gpu/twin_check.py "$OUT/vt" "$OUT/vt_answers_twin.json" 2>&1 | tee "$OUT/twin_check_vt.txt" || true
  python gpu/hub_check.py "$OUT/vt" "$OUT/vt_answers.json" --mps-steps 4 2>&1 | tee "$OUT/hub_check_vt.txt" || true
  if ! tail -n 1 "$OUT/twin_check_vt.txt" | grep -q "ALL PASS$" || ! tail -n 1 "$OUT/hub_check_vt.txt" | grep -q "ALL PASS$"; then
    echo "STOP (batch): a check did not pass: not sent"; return 0; fi
  sha256sum "$OUT/vt_answers.json" "$OUT/vt_answers_twin.json" | sed "s#$OUT/##" | tee "$OUT/vt_answers.sha256"
  if [ -n "$DRY_FETCH_IN" ]; then
    if [ -s "$OUT/pre/readout.json" ]; then python tools/beside_shares.py "$OUT/pre/readout.json" "$OUT/vt/job/manifest.json" 2>&1 | tee "$OUT/dry_beside_vt.txt" || true; fi
    echo "DRY RUN: the batch built and checked in $OUT/vt; stopped before sending"; return 0; fi
  if [ "$CONFIRM" = "1" ]; then read -r -p "Read the batch's build line above. Enter sends it; Ctrl-C stops: " _; fi
  SENT=1
  python -m psf_os submit --job "$OUT/vt/job"
  python -m psf_os collect --job "$OUT/vt/job" --wait-min 20
  python gpu/verdict_night.py score "$OUT/vt" "$OUT/vt_answers.json" "$OUT/vt_answers_twin.json" 2>&1 | tee "$OUT/score_vt.txt"
  # beside, no word: the readout shares of the batch's qubits from the small readout job, when it was scored
  if [ -s "$OUT/pre/readout.json" ]; then
    python tools/beside_shares.py "$OUT/pre/readout.json" "$OUT/vt/job/manifest.json" 2>&1 | tee "$OUT/beside_vt.txt" || true; fi
}
batch_job
pip list 2>/dev/null | grep -i -E "^(qiskit|qiskit-aer|qiskit-ibm-runtime|numpy) " > "$OUT/versions.txt" || true
python --version >> "$OUT/versions.txt"
echo "psf-os 0.4.1 ($(git -C "$PSFOS" rev-parse --short=7 HEAD)); notebook $DECL" >> "$OUT/versions.txt"
echo "openblas_coretype: ${OPENBLAS_CORETYPE}" >> "$OUT/versions.txt"
echo "openblas_kernel: ${KERNEL}" >> "$OUT/versions.txt"
echo "machine: ${NIGHT_MACHINE:-unknown}" >> "$OUT/versions.txt"
if [ -n "$DRY_FETCH_IN" ]; then echo "DRY RUN: stopped before sending. Both jobs built and checked in $OUT"; exit 0; fi
echo "DONE: $OUT"
