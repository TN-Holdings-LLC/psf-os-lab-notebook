#!/usr/bin/env bash
# Run one declared device night of this notebook, word for word, from any machine (template, workplace 2026-12-09).
#
# The flow is the one of the owner's run scripts (results/*/run_*.sh): check the machine, move the notebook to the
# declaration's commit, fetch the device records, read the queue rule, build, check (the check's last line must say
# ALL PASS), send, collect, score, write the versions. It makes no git network step, handles no API key (the IBM
# Quantum account must already be saved by its owner, for qiskit-ibm-runtime), and reads no calibration number.
#
# Everything machine-specific comes from the environment:
#   NB        the notebook's git checkout (it must hold DECL and be clean: nothing uncommitted, nothing untracked)
#   PSFOS     a psf-os git checkout (default expected commit e652257 = psf-os 0.3.3, the nights' version)
#   OUT_ROOT  where the night's folder is made (OUT_ROOT/NAME_<CET date>; it must not exist yet)
#   DECL      the declaration's commit (for example 4d660f04 for prereg/edge_scan_2026-12-07.md)
#   DEV       the device the declaration fixes (for example ibm_fez)
#   TOOL      the declared tool under gpu/ (for example edge_scan.py)
#   SUB       the job folder's name inside the night's folder (for example edges)
#   BUILD_ARGS the build line's arguments after DEV-record and OUT/SUB, exactly as the declaration's procedure writes
#             them (for example "--k 0,4,16 --spacing 1 --shots 4000")
#   NAME      the night's folder name (for example edge_scan)
# Optional:
#   MAX_PENDING (default 3)   the queue rule's limit, as the declaration writes it
#   EXPECT_PSFOS (e652257)    the psf-os commit to require
#   EXPECT_QISKIT (2.5.2)     the qiskit version to require (the nights were built with 2.5.2; results/ENVIRONMENT.md)
#   WATCH_QUBITS              space-separated qubits printed if a built chain holds them (a note, never a rule)
#   CONFIRM (1)               1: wait for Enter before sending (Ctrl-C stops); 0: send without asking
#   DRY_FETCH_IN              a recorded fetch_in folder (results/<night>/fetch_in): copied in place of the fetch, and
#                             the script stops before sending (a dry run; nothing reaches IBM)
#
# Copy this script out of the notebook before running it: it moves the notebook to the declaration's commit, which
# may not hold this file. Example (the edge scan of 2026-12-07 again; see docs/REPRODUCE.md, section 4):
#   cp ~/psf-os-lab-notebook/tools/run_declared_night.sh ~/
#   NB=~/psf-os-lab-notebook PSFOS=~/psf-os OUT_ROOT=~/nights DECL=4d660f04 DEV=ibm_fez TOOL=edge_scan.py SUB=edges \
#   BUILD_ARGS="--k 0,4,16 --spacing 1 --shots 4000" NAME=edge_scan bash ~/run_declared_night.sh
set -euo pipefail

stop() { echo "STOP: $*"; exit 1; }
for v in NB PSFOS OUT_ROOT DECL DEV TOOL SUB NAME; do
  [ -n "${!v:-}" ] || stop "$v is not set (see the head of this script)"
done
BUILD_ARGS=${BUILD_ARGS:-}
MAX_PENDING=${MAX_PENDING:-3}
EXPECT_PSFOS=${EXPECT_PSFOS:-e652257}
EXPECT_QISKIT=${EXPECT_QISKIT:-2.5.2}
CONFIRM=${CONFIRM:-1}
DRY_FETCH_IN=${DRY_FETCH_IN:-}
if [ -n "$DRY_FETCH_IN" ]; then DRY_FETCH_IN=$(cd "$DRY_FETCH_IN" && pwd); fi

# --- the machine, before anything changes
command -v git >/dev/null || stop "git is not installed"
command -v python >/dev/null || stop "python is not on the PATH"
git -C "$NB" rev-parse --git-dir >/dev/null 2>&1 || stop "NB=$NB is not a git checkout"
git -C "$PSFOS" rev-parse --git-dir >/dev/null 2>&1 || stop "PSFOS=$PSFOS is not a git checkout"
test -z "$(git -C "$NB" status --porcelain)" || stop "the notebook checkout is not clean (commit or move away what git status lists)"
git -C "$NB" cat-file -e "$DECL^{commit}" 2>/dev/null || stop "the notebook does not hold the declaration's commit $DECL (fetch it first)"
test "$(git -C "$PSFOS" rev-parse --short=7 HEAD)" = "$EXPECT_PSFOS" || \
  stop "psf-os is at $(git -C "$PSFOS" rev-parse --short=7 HEAD), not $EXPECT_PSFOS (git -C $PSFOS checkout $EXPECT_PSFOS)"
test -f "$NB/gpu/$TOOL" || stop "gpu/$TOOL is not in the notebook"
export PYTHONPATH="$PSFOS:$NB"
python -c "import psf_os; assert psf_os.__version__ == '0.3.3', psf_os.__version__" 2>/dev/null || \
  stop "psf-os on the path is not 0.3.3 (PYTHONPATH=$PYTHONPATH)"
QV=$(python -c "import qiskit; print(qiskit.__version__)" 2>/dev/null) || stop "qiskit is not installed"
test "$QV" = "$EXPECT_QISKIT" || stop "qiskit is $QV, the declaration's nights used $EXPECT_QISKIT (install it, or set EXPECT_QISKIT to say otherwise)"
python -c "import qiskit_ibm_runtime" 2>/dev/null || [ -n "$DRY_FETCH_IN" ] || stop "qiskit-ibm-runtime is not installed"

OUT="$OUT_ROOT/${NAME}_$(TZ=Europe/Zurich date +%F)"
test ! -e "$OUT" || stop "$OUT exists"

# --- the declaration's commit
cd "$NB"
git checkout -q "$DECL"
echo "notebook at $(git rev-parse --short=8 HEAD) (declaration $DECL); psf-os $EXPECT_PSFOS; qiskit $QV; device $DEV"
mkdir -p "$OUT"

# --- the declaration's device procedure, line by line
if [ -n "$DRY_FETCH_IN" ]; then
  cp -r "$DRY_FETCH_IN" "$OUT/fetch_in"
  echo "DRY RUN: the recorded fetch_in was copied from $DRY_FETCH_IN (daily_fetch not run)"
else
  python gpu/daily_fetch.py "$OUT/fetch_in"
fi
if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in/queue.json" "$DEV" --max-pending "$MAX_PENDING" 2>&1 | tee "$OUT/queue.txt"; then
  stop "more than $MAX_PENDING pending jobs on $DEV at this fetch: not sent (as declared)"; fi
# shellcheck disable=SC2086
if ! python "gpu/$TOOL" build "$OUT/fetch_in/$DEV/dev" "$OUT/$SUB" $BUILD_ARGS 2>&1 | tee "$OUT/build.txt"; then
  stop "the build stopped: not sent"; fi
python "gpu/$TOOL" check "$OUT/$SUB" "$OUT/fetch_in/$DEV/dev" 2>&1 | tee "$OUT/check.txt" || true
tail -n 1 "$OUT/check.txt" | grep -q "check ALL PASS$" || stop "check did not pass: not sent"
if [ -n "${WATCH_QUBITS:-}" ]; then
  python - "$OUT/$SUB" "$WATCH_QUBITS" <<'PY' | tee "$OUT/watch.txt"
import json, os, sys
d, watch = os.path.join(sys.argv[1], "runs"), {int(x) for x in sys.argv[2].split()}
seen = set()
for f in os.listdir(d):
    if f.endswith(".json"):
        seen.update(json.load(open(os.path.join(d, f))).get("chain", []))
print("watch-list qubits on a chain (a note, not a rule):", sorted(seen & watch) or "none")
PY
fi
if [ -n "$DRY_FETCH_IN" ]; then
  echo "DRY RUN: stopped before sending. Built and checked in $OUT"; exit 0; fi
if [ "$CONFIRM" = "1" ]; then
  read -r -p "Read the build line above. Enter sends the job; Ctrl-C stops: " _
fi
python -m psf_os submit --job "$OUT/$SUB/job"
python -m psf_os collect --job "$OUT/$SUB/job" --wait-min 20
python "gpu/$TOOL" score "$OUT/$SUB" 2>&1 | tee "$OUT/score.txt"
pip list 2>/dev/null | grep -i -E "^(qiskit|qiskit-aer|qiskit-ibm-runtime|numpy) " > "$OUT/versions.txt" || true
python --version >> "$OUT/versions.txt"
echo "psf-os $EXPECT_PSFOS; notebook $DECL" >> "$OUT/versions.txt"
echo "DONE: $OUT"
