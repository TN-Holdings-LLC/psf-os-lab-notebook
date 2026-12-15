"""Score the avoid-pays night again in a copy, by the declaration's three score lines, unchanged (for reproduce.py).

usage: python tools/rescore_avoid_pays.py COPY PART
PART is one of
  pre    COPY holds pre/            runs `gpu/readout_pre.py score COPY/pre`
  list   COPY holds pre/            runs `tools/avoid_edges_e.py score <the 2026-12-12 list> <its scan> COPY/pre
                                    COPY/avoid_edges_e.json`, then puts back the record's "source" field (a path
                                    carried over from the 2026-12-12 list, the folder that list was made from on the
                                    night; a copy cannot give it), so that the comparison leaves that one field out
  pays   COPY holds pays/           runs `gpu/avoid_pays.py score COPY/pays`
The outputs in the copy (score.json, score.txt, readout.json, avoid_edges_e.json) are deleted first, so a scorer that
writes nothing fails instead of comparing the committed file with itself. It refuses to work inside the notebook's
results/ folder. The lines and their arguments are those of prereg/avoid_pays_2026-12-14.md. Author: The Architect
(workplace, 2026-12-15; home's instruction of 2026-12-15, item 1).
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "results", "avoid-pays-2026-12-14")
LIST = "results/edge-repeat-F-2026-12-12/edges/avoid_edges.json"
SCAN = "results/edge-repeat-F-2026-12-12/edges"


def _drop(*paths):
    for p in paths:
        if os.path.isfile(p):
            os.remove(p)


def main(copy, part):
    copy = os.path.realpath(copy)
    if copy.startswith(os.path.realpath(os.path.join(ROOT, "results")) + os.sep):
        raise SystemExit("STOP: give a copy, not the record itself")
    py = sys.executable
    if part == "pre":
        d = os.path.join(copy, "pre")
        _drop(os.path.join(d, "readout.json"), os.path.join(d, "score.txt"))
        cmd = [py, os.path.join(ROOT, "gpu", "readout_pre.py"), "score", d]
    elif part == "list":
        out = os.path.join(copy, "avoid_edges_e.json")
        _drop(out)
        cmd = [py, os.path.join(ROOT, "tools", "avoid_edges_e.py"), "score", LIST, SCAN, os.path.join(copy, "pre"), out]
    elif part == "pays":
        d = os.path.join(copy, "pays")
        _drop(os.path.join(d, "score.json"), os.path.join(d, "score.txt"))
        cmd = [py, os.path.join(ROOT, "gpu", "avoid_pays.py"), "score", d]
    else:
        raise SystemExit("PART is pre, list or pays")
    subprocess.run(cmd, cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    if part == "list":
        rec = json.load(open(os.path.join(REC, "avoid_edges_e.json")))
        if "source" in rec:
            doc = json.load(open(out))
            doc["source"] = rec["source"]
            with open(out, "w", newline="\n") as fh:
                json.dump(doc, fh, indent=1)
                fh.write("\n")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
