#!/usr/bin/env python3
# Second hand on the kingston edge scan of 2026-12-09: the avoid list by the rule written in home's instruction, from my
# own recount (edge_second_hand.json, made by edge_second_hand.py from the raw counts); tools/avoid_edges.py not used.
# Rule: (a) NEGATIVE AT K; (b) the top quarter of the scored edges by d (ties: the smaller edge numbers first);
# (c) an edge touching a qubit whose mean <Z> over its k = 0 readings is below 0.5.
# The recorded avoid_edges.json is read only at the end, to compare.
# usage: python avoid_second_hand.py MY_RECOUNT.json RECORD_AVOID.json OUT.json
# Author: The Architect <love.os.architect@proton.me>
import json
import math
import sys

MINE, REC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
m = json.load(open(MINE, encoding="utf-8"))
E = m["edges"]


def key(e):
    a, b = map(int, e.split("-"))
    return (a, b)


n = len(E)
top_n = round(0.25 * n)                       # 167 -> 41.75 -> 42 (the record states 42)
by_d = sorted(E, key=lambda e: (-E[e]["d"], key(e)))
rule_b = set(by_d[:top_n])
rule_a = {e for e, r in E.items() if r["negative_at_kmax"]}
# mean <Z> at k = 0 per qubit over every reading of it (one per edge it sits on)
z0 = {}
for e, r in E.items():
    a, b = key(e)
    z0.setdefault(a, []).append(r["z_ends"]["0"][0])
    z0.setdefault(b, []).append(r["z_ends"]["0"][1])
low = {q: v for q, v in z0.items() if sum(v) / len(v) < 0.5}
rule_c = {e for e in E if set(key(e)) & set(low)}
mine = sorted(rule_a | rule_b | rule_c, key=key)
reasons = {e: [x for x, s in (("a", rule_a), ("b", rule_b), ("c", rule_c)) if e in s] for e in mine}
# the d at the cut, to see whether a tie sits on the boundary
cut = dict(last_in=by_d[top_n - 1], d_last_in=E[by_d[top_n - 1]]["d"], first_out=by_d[top_n], d_first_out=E[by_d[top_n]]["d"])

rec = json.load(open(REC))
rec_edges = [x["edge"] for x in rec["edges"]]
rec_reasons = {x["edge"]: x["reasons"] for x in rec["edges"]}
out = dict(scored=n, top_quarter=top_n, counts=dict(a=len(rule_a), b=len(rule_b), c=len(rule_c), edges=len(mine)),
           low_qubits={str(q): v for q, v in low.items()}, cut=cut, edges=reasons,
           vs_record=dict(record_counts=rec["counts"], same_edges=mine == sorted(rec_edges, key=key),
                          only_mine=sorted(set(mine) - set(rec_edges), key=key),
                          only_record=sorted(set(rec_edges) - set(mine), key=key),
                          reason_differences={e: (reasons.get(e), rec_reasons.get(e)) for e in set(mine) | set(rec_edges)
                                              if sorted(reasons.get(e, [])) != sorted(rec_reasons.get(e, []))},
                          record_low_qubits=rec.get("low_qubits"), record_low_z0=rec.get("low_qubits_z0")))
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k != "edges"}, indent=1, ensure_ascii=False))
