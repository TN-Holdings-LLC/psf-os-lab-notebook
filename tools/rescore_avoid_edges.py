"""Make a night's avoid list again in a copy, with tools/avoid_edges.py unchanged (for reproduce.py).

usage: python tools/rescore_avoid_edges.py COPY EDGES_SUB [--drop-top 0.25] [--z0-below 0.5]
COPY holds a copy of the record's EDGES_SUB/ (score.json, job/raw_counts.json, runs/). This tool runs
    tools/avoid_edges.py COPY/EDGES_SUB COPY/EDGES_SUB/avoid_edges.json
(the declaration's line) and then puts back the record's "source" field: avoid_edges.py writes there the path of the
folder it read, relative to the notebook, which in a copy is a temporary folder and on the night was the night
machine's folder. Every other field is the tool's own output, and reproduce.py compares them with the record. It
refuses to work inside the notebook's results/ folder. Author: The Architect (2026-12-10, home's instruction of
2026-12-10, item 1)."""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(copy, sub, extra):
    copy = os.path.realpath(copy)
    if copy.startswith(os.path.realpath(os.path.join(ROOT, "results")) + os.sep):
        raise SystemExit("STOP: give a copy, not the record itself")
    edges = os.path.join(copy, sub)
    out = os.path.join(edges, "avoid_edges.json")
    recorded = json.load(open(out))["source"] if os.path.isfile(out) else None
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "avoid_edges.py"), edges, out] + extra, check=True)
    if recorded is not None:
        doc = json.load(open(out))
        doc["source"] = recorded
        with open(out, "w", newline="\n") as fh:
            json.dump(doc, fh, indent=1)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3:]))
