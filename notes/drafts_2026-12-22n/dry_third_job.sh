#!/usr/bin/env bash
# Dry run of third_job_block.sh alone on a recorded fetch_in (workplace, 2026-12-22n). Nothing reaches IBM.
#   NB  the notebook; FETCH_IN a recorded fetch_in folder; OUT a fresh folder
set -euo pipefail
stop() { echo "STOP: $*"; exit 1; }
DEV=ibm_fez; MAX_PENDING=3; CONFIRM=0
DRY_FETCH_IN=$(cd "$FETCH_IN" && pwd)
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
cp -r "$DRY_FETCH_IN" "$OUT/fetch_in"
export OPENBLAS_CORETYPE=Haswell
cd "$NB"
source "$NB/notes/drafts_2026-12-22n/third_job_block.sh"
third_job
