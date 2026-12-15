#!/usr/bin/env bash
# PROPOSAL (workplace Claude, 2026-12-15; author The Architect): the version-check lines of home's run script for the
# first psf-os 0.4.1 night (the wall), in the form of notes/dd_night_2026-12-03/run_dd_night.sh and
# tools/run_declared_night.sh. Only the lines that change from the 0.3.3 nights are here; home puts them in its own
# run_*.sh. No git network step. psf-os 0.4.1 is e617126 (the release 5343b0f differs only in .zenodo.json,
# CHANGELOG and CITATION, so either commit passes the first test below; home chooses which one to name).
set -euo pipefail
PSFOS=${PSFOS:?set PSFOS to the psf-os 0.4.1 checkout}
PSFVERIFY=${PSFVERIFY:?set PSFVERIFY to the psf-verify 0.1.0 checkout}   # psf-os 0.4.1 imports psf_verify.assent
NB=${NB:?set NB to the notebook clone}
EXPECT_QISKIT_MINOR=${EXPECT_QISKIT_MINOR:-2.6}
stop() { echo "STOP: $*"; exit 1; }

case "$(git -C "$PSFOS" rev-parse --short=7 HEAD)" in
  e617126|5343b0f) ;;
  *) stop "psf-os is not at 0.4.1 (e617126 or 5343b0f)";;
esac
export PYTHONPATH="$PSFOS:$PSFVERIFY:$NB"
python -c "import psf_os; assert psf_os.__version__ == '0.4.1', psf_os.__version__; print('psf-os', psf_os.__version__)" \
  || stop "psf-os on the path is not 0.4.1"
python -c "import psf_verify.assent" || stop "psf-verify (0.1.0) is not importable; psf-os 0.4.1 needs psf_verify.assent"
QV=$(python -c "import qiskit; print(qiskit.__version__)") || stop "qiskit is not installed"
case "$QV" in
  "$EXPECT_QISKIT_MINOR".*) ;;
  *) stop "qiskit is $QV; the declaration says $EXPECT_QISKIT_MINOR.x";;
esac
echo "psf-os 0.4.1; qiskit $QV"
# ... the declaration's device procedure, as for the 0.3.3 nights ...
# at the end, as before, and one more line for psf-verify:
#   echo "psf-os 0.4.1 ($(git -C "$PSFOS" rev-parse --short=7 HEAD)); psf-verify $(git -C "$PSFVERIFY" rev-parse --short=7 HEAD); notebook $DECL" >> "$OUT/versions.txt"
