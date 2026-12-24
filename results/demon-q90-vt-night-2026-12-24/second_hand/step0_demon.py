"""Step 0 of the demon night (with the qubit-90 part and the verdict batch)'s second hand: the PC folders against the record (count and sha256).

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-24)
The notebook clone was brought to c307f092 beforehand by the instruction's two fetches (~/or_nb read only).
Usage: python step0_detect.py <private clone> <home_1224 folder> <out json>
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402

nb, base, out = sys.argv[1:4]
rec = "results/demon-q90-vt-night-2026-12-24"
night = os.path.join(base, "demon_nights")
res = dict(head=subprocess.run(["git", "-C", nb, "log", "--oneline", "-1"], capture_output=True, text=True).stdout.strip(),
           record_files=sum(len(f) for _, _, f in os.walk(os.path.join(nb, rec))), folders=[])
r = C.compare_folders(os.path.join(night, "demon_q90_vt_night_2026-12-24"), os.path.join(nb, rec), [])
stopped = [f for f in r["only_notebook"] if f.startswith("stopped_2026-12-24/")]
other = [f for f in r["only_notebook"] if not f.startswith("stopped_2026-12-24/")]
r.update(pc="demon_q90_vt_night_2026-12-24", only_notebook=other, only_notebook_stopped=len(stopped),
         as_expected=not r["differing"] and not r["only_pc"] and other == ["README.md", "run_log.txt"])
res["folders"].append(r)
for pc, sub in (("demon_q90_vt_night_2026-12-24_stop1_queue24", "stopped_2026-12-24/stop1_queue24"),):
    r2 = C.compare_folders(os.path.join(night, pc), os.path.join(nb, rec, sub), ["run_log.txt"])
    r2.update(pc=pc, notebook=sub)
    res["folders"].append(r2)
n_pc = sum(x["common"] for x in res["folders"])
res["record_files_accounted"] = n_pc + len(res["folders"][0]["only_notebook"]) + sum(len(x["only_notebook"]) for x in res["folders"][1:])
for x in res["folders"]:
    print(x["pc"], "common", x["common"], "differing", x["differing"], "only notebook", x["only_notebook"],
          "only PC", x["only_pc"], "as expected", x["as_expected"])
print("head", res["head"], "; record files", res["record_files"], "; accounted for", res["record_files_accounted"])
with open(out, "w") as f:
    json.dump(res, f, indent=1)
