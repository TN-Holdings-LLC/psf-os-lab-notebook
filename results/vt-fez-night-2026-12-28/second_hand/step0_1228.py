"""Step 0 of the two nights of 2026-12-28 (fez batch 5, kingston batch 4 second try): PC folders vs records.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-28)
The notebook clone was brought to b0a6a648 by fetching ~/or_nb (read only, at 8d6b8c31), the bundle
8d6b8c31..77a4dc53 of 2026-12-27 and the bundle 77a4dc53..b0a6a648 of 2026-12-28.
Known differences: the records leave out every logical/ folder and add run_log.txt (the PC's run logs, compared by
sha256 only, not read) and README.md. The records' .qpy are gzip -n; opened first.
Kingston's record also holds stopped_2026-12-28/stop1_batch_queue7/ (the first try, stopped before the batch at a queue
of 7): it is set apart from the second try and compared with the PC's folder of the first try, which already holds its
run_log.txt. The PC's _old_copy_kingston_stop1 is not used.
Usage: python step0_1228.py <private clone> <home_1228 folder> <out json>
"""
import hashlib
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402

STOP = "stopped_2026-12-28/"


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def count(d):
    return sum(len(f) for _, _, f in os.walk(d))


nb, base, out = sys.argv[1:4]
res = dict(head=subprocess.run(["git", "-C", nb, "log", "--oneline", "-1"], capture_output=True, text=True).stdout.strip(), nights=[])
for pc, rec, log, added in (
        ("vt_night_fez_2026-12-28", "results/vt-fez-night-2026-12-28", "vt_fez_run_log_1228.txt", ["README.md", "run_log.txt"]),
        ("vt_night_kingston_2026-12-28", "results/vt-kingston-night-2026-12-28", "vt_kingston_run_log_1228b.txt", ["README.md", "run_log.txt"]),
        ("vt_night_kingston_2026-12-28_stop1_batch_queue7", "results/vt-kingston-night-2026-12-28/" + STOP + "stop1_batch_queue7",
         "vt_kingston_run_log_1228.txt", [])):
    r = C.compare_folders(os.path.join(base, pc), os.path.join(nb, rec), added)
    stopped = [f for f in r["only_notebook"] if f.startswith(STOP)]
    r["only_notebook"] = [f for f in r["only_notebook"] if not f.startswith(STOP)]
    logical = [f for f in r["only_pc"] if "/logical/" in "/" + f]
    other = [f for f in r["only_pc"] if f not in logical]
    r.update(pc=pc, record=rec, only_pc_logical=len(logical), only_pc=other, record_files=count(os.path.join(nb, rec)),
             stopped_try_files_set_apart=len(stopped),
             run_log_same_as_pc=sha(os.path.join(nb, rec, "run_log.txt")) == sha(os.path.join(base, log)),
             as_expected=not r["differing"] and not other and r["only_notebook"] == added)
    r["accounted"] = r["common"] + len(r["only_notebook"]) + len(stopped)
    res["nights"].append(r)
    print(pc, ": common", r["common"], "differing", r["differing"], "only record", r["only_notebook"], "only PC (other)", other,
          "logical", len(logical), "| stopped try set apart", len(stopped), "| record files", r["record_files"], "accounted",
          r["accounted"], "| run_log = PC log", r["run_log_same_as_pc"], "| as expected", r["as_expected"])
ans = {}
for dev in ("fez", "kingston"):
    for n in ("vt_answers.json", "vt_answers_twin.json"):
        a = sha(os.path.join(nb, f"results/vt-{dev}-night-2026-12-28", n))
        ans[f"{dev} {n}"] = dict(same_as_previous_night=a == sha(os.path.join(nb, f"results/vt-{dev}-night-2026-12-27", n)),
                                 same_as_2026_12_24=a == sha(os.path.join(nb, "results/demon-q90-vt-night-2026-12-24", n)))
res["answers"] = ans
print("answers:", ans)
print("head", res["head"])
with open(out, "w") as f:
    json.dump(res, f, indent=1)
