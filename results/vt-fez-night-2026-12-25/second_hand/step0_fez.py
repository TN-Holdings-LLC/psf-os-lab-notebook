"""Step 0 of the fez night (readout job and verdict batch, 2026-12-25)'s second hand: the PC folder against the record.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-25)
The notebook clone was brought to 8ea9f72f beforehand by the instruction's two fetches (~/or_nb read only).
Known differences: the record leaves out pre/logical/ and vt/logical/, and adds run_log.txt (the night's
vt_fez_run_log.txt, compared here by sha256 only, not read) and README.md. The record's .qpy are gzip -n; opened first.
Usage: python step0_fez.py <private clone> <home_1225 folder> <out json>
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
rec = os.path.join(nb, "results/vt-fez-night-2026-12-25")
rec1224 = os.path.join(nb, "results/demon-q90-vt-night-2026-12-24")
pc = os.path.join(base, "vt_night_fez_2026-12-25")
res = dict(head=subprocess.run(["git", "-C", nb, "log", "--oneline", "-1"], capture_output=True, text=True).stdout.strip(),
           record_files=sum(len(f) for _, _, f in os.walk(rec)))
r = C.compare_folders(pc, rec, ["README.md", "run_log.txt"])
logical = [f for f in r["only_pc"] if f.startswith(("pre/logical/", "vt/logical/"))]
other_pc = [f for f in r["only_pc"] if f not in logical]
r.update(only_pc_logical=logical, only_pc=other_pc,
         as_expected=not r["differing"] and not other_pc and r["only_notebook"] == ["README.md", "run_log.txt"])
res["folder"] = r
res["run_log_same_as_pc_vt_fez_run_log"] = sha(os.path.join(rec, "run_log.txt")) == sha(os.path.join(base, "vt_fez_run_log.txt"))
res["record_files_accounted"] = r["common"] + len(r["only_notebook"])
res["answers_same_as_2026_12_24_record"] = {n: sha(os.path.join(rec, n)) == sha(os.path.join(rec1224, n))
                                            for n in ("vt_answers.json", "vt_answers_twin.json")}
res["answers_sha256_file_matches"] = open(os.path.join(rec, "vt_answers.sha256")).read().split()[0] == sha(os.path.join(rec, "vt_answers.json"))
print("common", r["common"], "differing", r["differing"], "only notebook", r["only_notebook"], "only PC (other)", other_pc,
      "only PC logical", len(logical), "as expected", r["as_expected"])
print("run_log = PC vt_fez_run_log.txt:", res["run_log_same_as_pc_vt_fez_run_log"])
print("head", res["head"], "; record files", res["record_files"], "; accounted for", res["record_files_accounted"])
print("answers same bytes as 12-24:", res["answers_same_as_2026_12_24_record"], "; vt_answers.sha256 matches:", res["answers_sha256_file_matches"])
with open(out, "w") as f:
    json.dump(res, f, indent=1)
