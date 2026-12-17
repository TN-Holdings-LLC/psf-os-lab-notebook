"""Wall night 2026-12-17, second hand, last step: compare wall_second_hand.json with the night's record.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-17)
Usage: python compare_with_record.py <night folder> <wall_second_hand.json> <out folder>
"""
import hashlib
import json
import os
import sys

NIGHT, MINE, OUT = sys.argv[1:4]
mine = json.load(open(MINE))
ans = json.load(open(os.path.join(NIGHT, "wall/answers.json")))
score = json.load(open(os.path.join(NIGHT, "wall/score.json")))
sx = json.load(open(os.path.join(NIGHT, "wall/score_exact.json")))
ro = json.load(open(os.path.join(NIGHT, "pre/readout.json")))
beside = open(os.path.join(NIGHT, "beside_readout.txt")).read().splitlines()

diff = {}


def note(key, a, b):
    diff[key] = max(diff.get(key, 0.0), abs(float(a) - float(b)))


words = []
for name, e in mine["exact"].items():
    note("exact Z vs answers.json", 0, max(abs(a - b) for a, b in zip(e["Z"], ans[name]["z"])))
    note("exact M vs answers.json", e["M"], ans[name]["M"])
for row in score:
    t = row["steps"]
    w = mine["wq1"][f"t{t}"]
    note("WQ-1 d", w["d"], row["d"])
    note("WQ-1 SE", w["SE"], row["se"])
    note("WQ-1 exact d", w["exact_d"], row["d_exact"])
    rec_word = row["word"] + (f" ({row['sign']})" if row["word"] == "CHAINS DIFFER" else "")
    words.append((f"t{t}", w["word"], rec_word))
    for kind in ("xx", "xxz"):
        name = f"wall_{kind}_t{t}"
        c, d, r = row["chains"][kind], mine["device"][name], mine["reads"][name]
        note("device M", d["M"], c["M"])
        note("device SE", d["SE"], c["se"])
        note("exact M vs score.json", mine["exact"][name]["M"], c["M_exact"])
        note("READS mse", r["mse"], c["mse"])
        note("READS exact mean square", 2 * r["half_exact_mean_square"], c["mean_square"])
        words.append((f"{name} READS", r["word"], "READS" if c["reads"] else "DOES NOT READ"))
for row in sx["rows"]:
    w = mine["wq1"][f"t{row['steps']}"]
    note("score_exact d", w["d"], row["d"])
    note("score_exact SE", w["SE"], row["se"])
    words.append((f"score_exact t{row['steps']}", w["word"].split(" (")[0], row["word"]))
rq = ro["qubits"]
assert set(rq) == set(mine["readout_all"]), "readout qubit sets differ"
for q, v in mine["readout_all"].items():
    note("readout P(0|0)", v["p0_given_0"], rq[q]["p0_given_0"])
    note("readout P(1|1)", v["p1_given_1"], rq[q]["p1_given_1"])
rec_below = sorted(int(q) for q, v in rq.items() if min(v["p0_given_0"], v["p1_given_1"]) < ro.get("below", 0.9))
my_below = [q for q, _ in mine["readout"]["below_0_9"]]
for line in beside[1:]:
    q, a, b = line.replace(":", "").split()
    v = mine["readout"]["chain"][q]
    note("beside_readout.txt (3 decimals)", round(v["p0_given_0"], 3), float(a))
    note("beside_readout.txt (3 decimals)", round(v["p1_given_1"], 3), float(b))

sha = hashlib.sha256(open(os.path.join(NIGHT, "wall/answers.json"), "rb").read()).hexdigest()
res = dict(max_abs_diff=diff, words=[dict(item=a, mine=b, record=c, same=b == c) for a, b, c in words],
           below_0_9=dict(mine=my_below, record=rec_below, same=my_below == rec_below),
           answers_sha256=sha, answers_sha256_expected_prefix="4b3bdf1d", sha_ok=sha.startswith("4b3bdf1d"))
json.dump(res, open(os.path.join(OUT, "compare_with_record.json"), "w"), indent=1)
lines = ["largest difference, mine vs record:"] + [f"  {k:34s} {v:.2e}" for k, v in diff.items()]
lines += ["words:"] + [f"  {w['item']:22s} mine {w['mine']:22s} record {w['record']:22s} {'same' if w['same'] else 'DIFFERENT'}"
                       for w in res["words"]]
lines += [f"below 0.9: mine {my_below} record {rec_below} {'same' if res['below_0_9']['same'] else 'DIFFERENT'}",
          f"answers.json sha256 {sha} ({'starts 4b3bdf1d' if res['sha_ok'] else 'NOT 4b3bdf1d'})"]
open(os.path.join(OUT, "compare_with_record.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
