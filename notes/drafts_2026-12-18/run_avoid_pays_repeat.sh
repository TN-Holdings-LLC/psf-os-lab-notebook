#!/usr/bin/env bash
# DRAFT (workplace Claude, 2026-12-18; author The Architect): home's run script for the avoid-pays repeat night, form B
# (prereg/drafts-2026-12-18/avoid_pays_repeat.md: the 2026-12-14 declaration again, on another day, now on psf-os
# 0.4.1). Made from notes/drafts_2026-12-16/run_wall_B.sh with the avoid-pays lines of the declaration's device
# procedure (the list's reason e from the readout job, then G and W); after the score a beside step
# (tools/night_beside.py: the six chains' qubits below 0.9 in the readout job; no word); versions.txt gets
# "machine: $NIGHT_MACHINE". psf-os 0.4.1 and qiskit 2.6.x.
# In the form of tools/run_declared_night.sh and home's run scripts: the declaring commit and the versions checked,
# the queue checked before each job, a stop before each job is sent, no main job unless the readout job was collected,
# the notebook put back on every exit (trap). No git network step (the GitHub step, VPN ON, comes before; this script
# runs with VPN OFF). It handles no API key and reads no calibration number.
#   NB        the notebook's git checkout (must hold DECL; clean)
#   PSFOS     psf-os at 0.4.1 (e617126, or the release commit 5343b0f)
#   PSFVERIFY psf-verify 0.1.0 (psf-os 0.4.1 imports psf_verify.assent); leave empty if psf-verify is installed
#   OUT_ROOT  where the night's folder is made
#   DECL      the declaring commit
#   CONFIRM (1)       1: wait for Enter before sending; 0: send without asking
#   DRY_FETCH_IN      a recorded fetch_in folder: copied in place of the fetch; both jobs are built and checked on it
#                     and the script stops before sending (nothing reaches IBM)
#   DRY_PRE           with DRY_FETCH_IN: a recorded readout job folder (with counts), the stand-in for reason e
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
DRY_PRE=${DRY_PRE:-}
DEV=ibm_fez       # fixed by the declaration
MAX_PENDING=3     # at most 3 pending jobs: run
if [ -n "$DRY_FETCH_IN" ]; then DRY_FETCH_IN=$(cd "$DRY_FETCH_IN" 2>/dev/null && pwd) || stop "DRY_FETCH_IN is not a folder"; fi
if [ -n "$DRY_PRE" ]; then DRY_PRE=$(cd "$DRY_PRE" 2>/dev/null && pwd) || stop "DRY_PRE is not a folder"; fi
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
OUT="$OUT_ROOT/avoid_pays_repeat_$(TZ=Europe/Zurich date +%F)"
if [ -e "$OUT" ]; then n=2; while [ -e "${OUT}_$n" ]; do n=$((n + 1)); done; OUT="${OUT}_$n"; fi
mkdir "$OUT"
if [ -n "$DRY_FETCH_IN" ]; then cp -r "$DRY_FETCH_IN" "$OUT/fetch_in" || stop "the recorded fetch_in could not be copied"; fi

# --- the declaration's commit; the notebook is put back on every exit
BACK=$(git -C "$NB" symbolic-ref -q --short HEAD || git -C "$NB" rev-parse HEAD)
SENT=0
on_exit() {
  rc=$?
  if [ "$rc" != 0 ] && [ "$STOPPED" = 0 ] && [ "$SENT" = 0 ]; then echo "STOP: a line above failed (exit $rc): nothing was sent"; fi
  if [ "$rc" != 0 ] && [ "$STOPPED" = 0 ] && [ "$SENT" = 1 ]; then echo "STOP: a line above failed (exit $rc) after a send was started: see $OUT/pre/job and $OUT/pays/job"; fi
  git -C "$NB" checkout -q "$BACK" && echo "notebook back at $BACK"
}
trap on_exit EXIT
cd "$NB"
git checkout -q "$DECL"
echo "notebook at $(git rev-parse --short=8 HEAD) (declaration $DECL); psf-os 0.4.1; qiskit $QV; device $DEV"

# --- the declaration's device procedure, part 1: the small readout job (beside only)
if [ -n "$DRY_FETCH_IN" ]; then echo "DRY RUN: the recorded fetch_in was copied (daily_fetch not run)"
else python gpu/daily_fetch.py "$OUT/fetch_in"; fi
if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in/queue.json" $DEV --max-pending $MAX_PENDING 2>&1 | tee "$OUT/queue_pre.txt"; then
  stop "4 or more pending jobs on $DEV: neither job sent (as declared)"; fi
if ! python gpu/readout_pre.py build "$OUT/fetch_in/$DEV/dev" "$OUT/pre" 2>&1 | tee "$OUT/build_pre.txt"; then
  stop "the readout job's build stopped: nothing sent"; fi
python gpu/readout_pre.py check "$OUT/pre" "$OUT/fetch_in/$DEV/dev" 2>&1 | tee "$OUT/check_pre.txt" || true
tail -n 1 "$OUT/check_pre.txt" | grep -q "check ALL PASS$" || stop "the readout job's check did not pass: nothing sent"
if [ -n "$DRY_FETCH_IN" ]; then
  # dry run: the list's reason e from a recorded readout job (DRY_PRE, a stand-in, never a result), then the main job
  # built and checked on the same record, then stop (nothing is sent)
  [ -n "$DRY_PRE" ] || stop "a dry run needs DRY_PRE (a recorded readout job folder) as the stand-in for reason e"
  echo "DRY RUN: reason e from the recorded readout job $DRY_PRE (stand-in, never a result)"
  python tools/avoid_edges_e.py score results/edge-repeat-F-2026-12-12/edges/avoid_edges.json results/edge-repeat-F-2026-12-12/edges "$DRY_PRE" "$OUT/avoid_edges_e.json" 2>&1 | tee "$OUT/list_e.txt"
  python gpu/avoid_pays.py build "$OUT/fetch_in/$DEV/dev" "$OUT/pays" --list "$OUT/avoid_edges_e.json" --scan results/edge-repeat-F-2026-12-12/edges --reasons a,b,c,e --w-reasons a,b,c 2>&1 | tee "$OUT/build.txt"
  python gpu/avoid_pays.py check "$OUT/pays" "$OUT/fetch_in/$DEV/dev" 2>&1 | tee "$OUT/check.txt" || true
  tail -n 1 "$OUT/check.txt" | grep -q "check ALL PASS$" || stop "the main job's check did not pass"
  echo "DRY RUN: stopped before sending. Both jobs built and checked in $OUT"; exit 0; fi
if [ "$CONFIRM" = "1" ]; then read -r -p "Read the readout job's build line above. Enter sends it; Ctrl-C stops: " _; fi
SENT=1
python -m psf_os submit --job "$OUT/pre/job"
python -m psf_os collect --job "$OUT/pre/job" --wait-min 20
python gpu/readout_pre.py score "$OUT/pre" 2>&1 | tee "$OUT/score_pre.txt"
test -s "$OUT/pre/readout.json" || stop "the readout job was not collected and scored: no main job (as declared)"
python tools/avoid_edges_e.py score results/edge-repeat-F-2026-12-12/edges/avoid_edges.json results/edge-repeat-F-2026-12-12/edges "$OUT/pre" "$OUT/avoid_edges_e.json" 2>&1 | tee "$OUT/list_e.txt"
test -s "$OUT/avoid_edges_e.json" || stop "the list with reason e was not written: no main job"

# --- part 2: the second fetch and queue check, then the main job (on the first fetch's record)
python gpu/daily_fetch.py "$OUT/fetch_in_main"
if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in_main/queue.json" $DEV --max-pending $MAX_PENDING 2>&1 | tee "$OUT/queue_main.txt"; then
  stop "4 or more pending jobs on $DEV at the second fetch: the main job not sent (as declared)"; fi
if ! python gpu/avoid_pays.py build "$OUT/fetch_in/$DEV/dev" "$OUT/pays" --list "$OUT/avoid_edges_e.json" --scan results/edge-repeat-F-2026-12-12/edges --reasons a,b,c,e --w-reasons a,b,c 2>&1 | tee "$OUT/build.txt"; then
  stop "the main job's build stopped: not sent"; fi
python gpu/avoid_pays.py check "$OUT/pays" "$OUT/fetch_in/$DEV/dev" 2>&1 | tee "$OUT/check.txt" || true
tail -n 1 "$OUT/check.txt" | grep -q "check ALL PASS$" || stop "the main job's check did not pass: not sent"
if [ "$CONFIRM" = "1" ]; then read -r -p "Read the main job's build line above. Enter sends the main job; Ctrl-C stops: " _; fi
python -m psf_os submit --job "$OUT/pays/job"
python -m psf_os collect --job "$OUT/pays/job" --wait-min 20
python gpu/avoid_pays.py score "$OUT/pays" 2>&1 | tee "$OUT/score.txt"
# beside only (no word; home's instruction of 2026-12-18): the qubits of the six G and W chains below 0.9
python tools/night_beside.py chains-low "$OUT/pre/readout.json" "$OUT/pays/job/manifest.json" 2>&1 | tee "$OUT/beside.txt"
pip list 2>/dev/null | grep -i -E "^(qiskit|qiskit-aer|qiskit-ibm-runtime|numpy) " > "$OUT/versions.txt" || true
python --version >> "$OUT/versions.txt"
echo "psf-os 0.4.1 ($(git -C "$PSFOS" rev-parse --short=7 HEAD)); notebook $DECL" >> "$OUT/versions.txt"
echo "openblas_coretype: ${OPENBLAS_CORETYPE}" >> "$OUT/versions.txt"
echo "openblas_kernel: ${KERNEL}" >> "$OUT/versions.txt"
echo "machine: ${NIGHT_MACHINE:-unknown}" >> "$OUT/versions.txt"
echo "DONE: $OUT"
