"""Step 0 of the echo night's second hand: take the bundles, compare the PC folders with the record.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-21)
Usage: python step0_echo.py <private clone> <target> <out json> <00_今やること folder>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402

nb, target, out, base = sys.argv[1:5]
bundles = [os.path.join(base, b) for b in (
    "home_1220/notebook_6e4b474e..3178542b.bundle", "home_1221/notebook_3178542b..main_c38bf347.bundle",
    "home_1221/notebook_c38bf347..5418eae5.bundle", "home_1221/notebook_5418eae5..668d942f.bundle",
    "home_1221/notebook_668d942f..d528cc1c.bundle")]
res = {"checked_out": C.take_bundles(nb, bundles, target), "folders": []}
rec = "results/echo-night-2026-12-21"
r = C.compare_folders(os.path.join(base, "home_1221/echo_night_2026-12-21"), os.path.join(nb, rec), [])
stopped = [f for f in r["only_notebook"] if f.startswith("stopped_2026-12-21/")]
other = [f for f in r["only_notebook"] if not f.startswith("stopped_2026-12-21/")]
r.update(pc="echo_night_2026-12-21", only_notebook=other, only_notebook_stopped=stopped,
         as_expected=not r["differing"] and not r["only_pc"] and other == ["README.md", "run_log.txt"] and bool(stopped))
res["folders"].append(r)
s = os.path.join(rec, "stopped_2026-12-21/fetch1_stop_fez5")
r2 = C.compare_folders(os.path.join(base, "home_1221/echo_night_2026-12-21_stop1_queue5"), os.path.join(nb, s), [])
r2.update(pc="echo_night_2026-12-21_stop1_queue5", notebook=s)
res["folders"].append(r2)
res["stopped_dir"] = sorted(os.listdir(os.path.join(nb, rec, "stopped_2026-12-21")))
for x in res["folders"]:
    print(x["pc"], "common", x["common"], "differing", x["differing"], "only notebook", x["only_notebook"],
          "only PC", x["only_pc"], "as expected", x["as_expected"])
print("only-notebook files under stopped_2026-12-21/:", len(stopped), "; its entries:", res["stopped_dir"])
print("checked out", res["checked_out"])
with open(out, "w") as f:
    json.dump(res, f, indent=1)
