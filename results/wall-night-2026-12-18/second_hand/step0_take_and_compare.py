"""Step 0 of a second hand on second_hand_common: take bundles into the private clone, compare the night folders.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-17)
Usage: python step0_take_and_compare.py <private clone> <target commit> <out json> <bundle>... -- <pc folder> <notebook
       results folder> [<pc folder> <notebook results folder>]...
Each folder pair expects README.md and run_log.txt only in the notebook, plus any run_log_first_*.txt there.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402

nb, target, out = sys.argv[1:4]
rest = sys.argv[4:]
cut = rest.index("--")
bundles, pairs = rest[:cut], rest[cut + 1:]
head = C.take_bundles(nb, bundles, target)
res = dict(checked_out=head, folders=[])
for pc, rec in zip(pairs[::2], pairs[1::2]):
    rec_dir = os.path.join(nb, rec)
    extra = sorted(f for f in os.listdir(rec_dir) if f.startswith("run_log_first_") and f.endswith(".txt"))
    r = C.compare_folders(pc, rec_dir, ["README.md", "run_log.txt"] + extra)
    r.update(pc=os.path.basename(pc.rstrip("/")), notebook=rec)
    res["folders"].append(r)
    print(f"{r['pc']} vs {rec}: common {r['common']}, differing {len(r['differing'])}, only notebook {r['only_notebook']}, "
          f"only PC {r['only_pc']}, second_hand/ in notebook {len(r['notebook_second_hand'])}, as expected {r['as_expected']}")
print("checked out", head)
with open(out, "w") as f:
    json.dump(res, f, indent=1)
