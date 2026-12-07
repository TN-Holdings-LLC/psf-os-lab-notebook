"""Re-score the DD night of 2026-12-03 (results/dd-night-2026-12-03b) in a copy, with its declared tool unchanged.

usage: python tools/rescore_dd_night.py COPY
COPY holds copies of the record's dd/, base/ and base_answers. The record's dd/dd.json names the base folder by the
absolute path it had on the night's machine; in the copy this tool points it at COPY/base, removes the copy's
dd/arms/ and dd/dd_side.* (the scorer writes them again), and runs
    gpu/ohm_ruler_dd.py score COPY/dd COPY/base_answers --tau 0.3
(the run script's line). It refuses to work inside the notebook's results/ folder. reproduce.py calls it for the
entry dd-night-2026-12-03b. Author: The Architect (2026-12-07, home's instruction f)."""
import glob
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(copy):
    copy = os.path.realpath(copy)
    if copy.startswith(os.path.realpath(os.path.join(ROOT, "results")) + os.sep):
        raise SystemExit("STOP: give a copy, not the record itself")
    p = os.path.join(copy, "dd", "dd.json")
    info = json.load(open(p))
    info["base"] = os.path.join(copy, "base")
    with open(p, "w") as fh:
        json.dump(info, fh, indent=1)
    shutil.rmtree(os.path.join(copy, "dd", "arms"), ignore_errors=True)
    for f in glob.glob(os.path.join(copy, "dd", "dd_side.*")):
        os.remove(f)
    return subprocess.run([sys.executable, os.path.join(ROOT, "gpu", "ohm_ruler_dd.py"), "score",
                           os.path.join(copy, "dd"), os.path.join(copy, "base_answers"), "--tau", "0.3"]).returncode


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
