"""Step 0 of the kingston night (readout job and verdict batch, 2026-12-25)'s second hand: the PC folders against the record.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-25)
The notebook clone was brought to 5f342483 beforehand by the instruction's two fetches (~/or_nb read only).
Known differences: the record leaves out pre/logical/ and vt/logical/, and adds run_log.txt (the PC's
vt_kingston_run_log2.txt, compared by sha256 only, not read), README.md and stopped_2026-12-25/ (with the stopped
run's log as run_log.txt). The PC's main folder is the stopped run's old copy with tonight's folder copied over it,
so the stopped run's file names are checked for leftovers. The record's .qpy are gzip -n; opened first.
Usage: python step0_kingston.py <private clone> <home_1225 folder> <out json>
"""
import filecmp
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
rec = os.path.join(nb, "results/vt-kingston-night-2026-12-25")
recfez = os.path.join(nb, "results/vt-fez-night-2026-12-25")
pc = os.path.join(base, "vt_night_kingston_2026-12-25")
pc1 = os.path.join(base, "vt_night_kingston_2026-12-25_stop1_queue4_148")
res = dict(head=subprocess.run(["git", "-C", nb, "log", "--oneline", "-1"], capture_output=True, text=True).stdout.strip(),
           record_files=sum(len(f) for _, _, f in os.walk(rec)))
r = C.compare_folders(pc, rec, [])
stopped = [f for f in r["only_notebook"] if f.startswith("stopped_2026-12-25/")]
other_nb = [f for f in r["only_notebook"] if f not in stopped]
logical = [f for f in r["only_pc"] if f.startswith(("pre/logical/", "vt/logical/"))]
other_pc = [f for f in r["only_pc"] if f not in logical]
r.update(only_notebook=other_nb, only_notebook_stopped=len(stopped), only_pc_logical=logical, only_pc=other_pc,
         as_expected=not r["differing"] and not other_pc and other_nb == ["README.md", "run_log.txt"])
res["main"] = r
r1 = C.compare_folders(pc1, os.path.join(rec, "stopped_2026-12-25/stop1_queue4_148"), [])
res["stop1"] = r1
# leftovers: every stopped-run file name in the PC main folder, and whether its bytes are the stopped run's or tonight's
names = sorted(os.path.relpath(os.path.join(d, f), pc1).replace(os.sep, "/") for d, _, fs in os.walk(pc1) for f in fs)
left = {}
for n in names:
    p = os.path.join(pc, n)
    if not os.path.exists(p):
        left[n] = "absent from main"
    elif filecmp.cmp(p, os.path.join(pc1, n), shallow=False):
        left[n] = "same bytes as the stopped run"
    else:
        left[n] = "overwritten"
res["stopped_names_in_main"] = left
res["run_log_same_as_pc_vt_kingston_run_log2"] = sha(os.path.join(rec, "run_log.txt")) == sha(os.path.join(base, "vt_kingston_run_log2.txt"))
res["record_files_accounted"] = r["common"] + len(other_nb) + r1["common"] + len(r1["only_notebook"])
res["answers_same_as_fez_record"] = {n: sha(os.path.join(rec, n)) == sha(os.path.join(recfez, n))
                                     for n in ("vt_answers.json", "vt_answers_twin.json")}
res["answers_sha256_file_matches"] = open(os.path.join(rec, "vt_answers.sha256")).read().split()[0] == sha(os.path.join(rec, "vt_answers.json"))
print("main: common", r["common"], "differing", r["differing"], "only notebook", other_nb, "+ stopped", len(stopped),
      "only PC (other)", other_pc, "only PC logical", len(logical), "as expected", r["as_expected"])
print("stop1: common", r1["common"], "differing", r1["differing"], "only notebook", r1["only_notebook"], "only PC", r1["only_pc"])
print("stopped-run names in main:", {v: sum(1 for x in left.values() if x == v) for v in set(left.values())})
for n, v in left.items():
    if v != "overwritten":
        print("  ", n, ":", v)
print("run_log = PC vt_kingston_run_log2.txt:", res["run_log_same_as_pc_vt_kingston_run_log2"])
print("head", res["head"], "; record files", res["record_files"], "; accounted for", res["record_files_accounted"])
print("answers same bytes as fez:", res["answers_same_as_fez_record"], "; vt_answers.sha256 matches:", res["answers_sha256_file_matches"])
with open(out, "w") as f:
    json.dump(res, f, indent=1)
