"""Step 0 of the three nights of 2026-12-26 (second detection night, fez batch 3, kingston batch 2): PC folders vs records.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-26)
The notebook clone was brought to a2156dbe beforehand by the instruction's two fetches (~/or_nb read only).
Known differences: the records leave out every logical/ folder and add run_log.txt (the PC's run logs, compared by
sha256 only, not read) and README.md. The records' .qpy are gzip -n; opened first.
Usage: python step0_1226.py <private clone> <home_1226 folder> <out json>
"""
import hashlib
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


nb, base, out = sys.argv[1:4]
res = dict(head=subprocess.run(["git", "-C", nb, "log", "--oneline", "-1"], capture_output=True, text=True).stdout.strip(), nights=[])
for pc, rec, log in (("detect_night2_2026-12-26", "results/detect-night2-2026-12-26", "detect2_run_log.txt"),
                     ("vt_night_fez_2026-12-26", "results/vt-fez-night-2026-12-26", "vt_fez_run_log_1226.txt"),
                     ("vt_night_kingston_2026-12-26", "results/vt-kingston-night-2026-12-26", "vt_kingston_run_log_1226.txt")):
    r = C.compare_folders(os.path.join(base, pc), os.path.join(nb, rec), ["README.md", "run_log.txt"])
    logical = [f for f in r["only_pc"] if "/logical/" in "/" + f]
    other = [f for f in r["only_pc"] if f not in logical]
    r.update(pc=pc, record=rec, only_pc_logical=len(logical), only_pc=other,
             record_files=sum(len(f) for _, _, f in os.walk(os.path.join(nb, rec))),
             run_log_same_as_pc=sha(os.path.join(nb, rec, "run_log.txt")) == sha(os.path.join(base, log)),
             as_expected=not r["differing"] and not other and r["only_notebook"] == ["README.md", "run_log.txt"])
    r["accounted"] = r["common"] + len(r["only_notebook"])
    res["nights"].append(r)
    print(pc, ": common", r["common"], "differing", r["differing"], "only record", r["only_notebook"], "only PC (other)", other,
          "logical", len(logical), "| record files", r["record_files"], "accounted", r["accounted"], "| run_log = PC log", r["run_log_same_as_pc"],
          "| as expected", r["as_expected"])
ans = {}
for dev in ("fez", "kingston"):
    for n in ("vt_answers.json", "vt_answers_twin.json"):
        a = sha(os.path.join(nb, f"results/vt-{dev}-night-2026-12-26", n))
        ans[f"{dev} {n}"] = dict(same_as_previous_night=a == sha(os.path.join(nb, f"results/vt-{dev}-night-2026-12-25", n)),
                                 same_as_2026_12_24=a == sha(os.path.join(nb, "results/demon-q90-vt-night-2026-12-24", n)))
res["answers"] = ans
print("answers:", ans)
print("head", res["head"])
with open(out, "w") as f:
    json.dump(res, f, indent=1)
