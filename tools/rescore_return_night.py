"""Re-score the return night (question 1) in a copy, with its declared tool unchanged, after checking the answers' seal.

usage: python tools/rescore_return_night.py COPY
COPY holds a copy of the record's ret/. This tool checks that the sha256 of COPY/ret/answers.json is the one written
in COPY/ret/answers.sha256 at build (the answers sealed before the night; it stops if not), then runs
    gpu/return_night.py score COPY/ret
(the run script's line). It refuses to work inside the notebook's results/ folder. reproduce.py calls it for the entry
return-night-2026-12-10. Author: The Architect (2026-12-11, home's instruction of 2026-12-11, item 1)."""
import hashlib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(copy):
    copy = os.path.realpath(copy)
    if copy.startswith(os.path.realpath(os.path.join(ROOT, "results")) + os.sep):
        raise SystemExit("STOP: give a copy, not the record itself")
    ret = os.path.join(copy, "ret")
    got = hashlib.sha256(open(os.path.join(ret, "answers.json"), "rb").read()).hexdigest()
    sealed = open(os.path.join(ret, "answers.sha256")).read().split()[0]
    if got != sealed:
        raise SystemExit(f"STOP: answers.json's sha256 {got} is not the sealed {sealed}")
    print(f"answers seal: the same ({sealed})")
    return subprocess.run([sys.executable, os.path.join(ROOT, "gpu", "return_night.py"), "score", ret]).returncode


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
