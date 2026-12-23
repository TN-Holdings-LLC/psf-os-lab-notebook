"""Step 0 of the detection night's second hand: the PC folders against the record (count and sha256).

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-23)
The notebook clone was brought to c36676f3 beforehand by the instruction's two fetches (~/or_nb read only).
Usage: python step0_detect.py <private clone> <home_1223 folder> <out json>
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402

nb, base, out = sys.argv[1:4]
rec = "results/detect-night-2026-12-22"
night = os.path.join(base, "detect_nights")
res = dict(head=subprocess.run(["git", "-C", nb, "log", "--oneline", "-1"], capture_output=True, text=True).stdout.strip(),
           record_files=sum(len(f) for _, _, f in os.walk(os.path.join(nb, rec))), folders=[])
r = C.compare_folders(os.path.join(night, "detect_night_2026-12-23"), os.path.join(nb, rec), [])
stopped = [f for f in r["only_notebook"] if f.startswith("stopped_2026-12-2")]
other = [f for f in r["only_notebook"] if not f.startswith("stopped_2026-12-2")]
r.update(pc="detect_night_2026-12-23", only_notebook=other, only_notebook_stopped=len(stopped),
         as_expected=not r["differing"] and not r["only_pc"] and other == ["README.md", "run_log.txt"])
res["folders"].append(r)
for pc, sub in (("detect_night_2026-12-22_stop2_queue78", "stopped_2026-12-22/stop2_queue78"),
                ("detect_night_2026-12-22_stop3_queue4", "stopped_2026-12-22/stop3_queue4"),
                ("detect_night_2026-12-22_stop4_queue4", "stopped_2026-12-22/stop4_queue4"),
                ("detect_night_2026-12-23_stop5_queue4", "stopped_2026-12-23/stop5_queue4")):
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
