"""Twirl night 2026-12-17, second hand, last step: compare twirl_second_hand.json with the night's record.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-17)
Usage: python compare_with_record.py <night folder> <twirl_second_hand.json> <out folder>
"""
import json
import os
import re
import sys

NIGHT, MINE, OUT = sys.argv[1:4]
mine = json.load(open(MINE))
score = json.load(open(os.path.join(NIGHT, "twirl/score.json")))
sx = json.load(open(os.path.join(NIGHT, "twirl/score_exact.json")))["places"]
ro = json.load(open(os.path.join(NIGHT, "pre/readout.json")))
txt = open(os.path.join(NIGHT, "score.txt")).read()
diff, words = {}, []


def note(key, a, b):
    diff[key] = max(diff.get(key, 0.0), abs(float(a) - float(b)))


for src, rec in (("score.json", score), ("score_exact.json", sx)):
    for p in ("A", "B"):
        r, m = rec[f"{p}_s2"], mine["places"][p]
        for arm in ("plain", "twirled"):
            a, b = m["arms"][arm], r[arm]
            note(f"{src} D", a["D"], b["D"])
            note(f"{src} SE", a["SE"], b["se"])
            note(f"{src} P_F, P_B", a["PF_mean"], b["p_F"])
            note(f"{src} P_F, P_B", a["PB_mean"], b["p_B"])
            note(f"{src} 16 block values", 0, max(abs(x - y) for x, y in zip(a["d"], b["blocks"])))
        note(f"{src} diff", m["diff"], r["diff"])
        note(f"{src} SE of the difference", m["SE_diff"], r["se_diff"])
        words.append((f"{src} {p} TW-1", m["TW1"], r["word_TW1"]))
        words.append((f"{src} {p} TW-2", m["TW2"], r["word_TW2"]))
for p in ("A", "B"):
    for q, v in mine["readout"]["chains"][p].items():
        b = score["beside_readout"][p][str(q)]
        note("score.json beside readout", v["p0_given_0"], b["p0_given_0"])
        note("score.json beside readout", v["p1_given_1"], b["p1_given_1"])
assert set(ro["qubits"]) == set(mine["readout_all"]), "readout qubit sets differ"
for q, v in mine["readout_all"].items():
    note("readout.json P(0|0), P(1|1)", v["p0_given_0"], ro["qubits"][q]["p0_given_0"])
    note("readout.json P(0|0), P(1|1)", v["p1_given_1"], ro["qubits"][q]["p1_given_1"])
rec_below = sorted(int(q) for q, v in ro["qubits"].items() if min(v["p0_given_0"], v["p1_given_1"]) < ro.get("below", 0.9))
my_below = [q for q, _ in mine["readout"]["below_0_9"]]
# score.txt: the printed D and SE (4 decimals) and words
for p in ("A", "B"):
    m = mine["places"][p]
    line = next(l for l in txt.splitlines() if l.strip().startswith(f"{p} s2:"))
    nums = [float(x) for x in re.findall(r"[+-]?\d+\.\d{4}", line)]
    mine_nums = [m["arms"]["plain"]["D"], m["arms"]["plain"]["SE"], m["arms"]["twirled"]["D"], m["arms"]["twirled"]["SE"],
                 m["diff"], m["SE_diff"]]
    for a, b in zip(mine_nums, nums):
        note("score.txt (4 decimals)", round(a, 4), b)
    words.append((f"score.txt {p}", f"{m['TW1']} / {m['TW2']}", "present" if m["TW1"] in line and m["TW2"] in line else "MISSING"))

res = dict(max_abs_diff=diff, words=[dict(item=a, mine=b, record=c, same=(b == c or c == "present")) for a, b, c in words],
           below_0_9=dict(mine=my_below, record=rec_below, same=my_below == rec_below))
json.dump(res, open(os.path.join(OUT, "compare_with_record.json"), "w"), indent=1)
L = ["largest difference, mine vs record:"] + [f"  {k:34s} {v:.2e}" for k, v in diff.items()]
L += ["words:"] + [f"  {w['item']:26s} mine {w['mine']:28s} record {w['record']:28s} {'same' if w['same'] else 'DIFFERENT'}"
                   for w in res["words"]]
L += [f"below 0.9: mine {my_below} record {rec_below} {'same' if res['below_0_9']['same'] else 'DIFFERENT'}"]
open(os.path.join(OUT, "compare_with_record.txt"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
