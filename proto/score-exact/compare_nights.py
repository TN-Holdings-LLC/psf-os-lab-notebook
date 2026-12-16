"""X1 to X3 on the three edge-scan nights (scratch copies; the records are read only).

    python proto/score-exact/compare_nights.py [--out FILE]
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE)
import edge_scan_exact as E                                 # noqa: E402

NIGHTS = ["results/edge-scan-2026-12-07/edges", "results/edge-repeat-K-2026-12-09/edges_kingston",
          "results/edge-repeat-F-2026-12-12/edges"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    lines, ok = [], True
    for n in NIGHTS:
        tmp = tempfile.mkdtemp()
        dst = os.path.join(tmp, "edges")
        shutil.copytree(os.path.join(ROOT, n), dst)
        E.cmd_write(argparse.Namespace(folder=dst))
        c = E.compare(dst)
        x1, x2, x3 = not c["x1_mismatch"], not c["x2_mismatch"], not c["unexplained"]
        ok &= x1 and x2 and x3
        lines.append(f"== {n}")
        lines.append(f"  X1 rounded fields and order equal score.json: {'PASS' if x1 else 'FAIL ' + str(c['x1_mismatch'][:5])}")
        lines.append(f"  X2 word from d_exact, se_exact equals the recorded word: {'PASS' if x2 else 'FAIL ' + str(c['x2_mismatch'])}")
        lines.append(f"     listed: edges whose word from the rounded d and SE differs: {c['word_from_rounded_differs'] or 'none'}")
        lines.append(f"  X3 rows that move when ranked by d_exact: {len(c['moved'])}; unexplained by equal rounded d: "
                     f"{c['unexplained'] or 'none'} ({'PASS' if x3 else 'FAIL'})")
        lines.append(f"     top quarter ({c['top_k']} edges): changes {c['top_changes'] or 'none'}; rows with the "
                     f"cut's rounded d: {c['ties_at_cut']}")
        shutil.rmtree(tmp)
    lines.append(f"X1 to X3 on the three nights: {'PASS' if ok else 'FAIL'}")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
