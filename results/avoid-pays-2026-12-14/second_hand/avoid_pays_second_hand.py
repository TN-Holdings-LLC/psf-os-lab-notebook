#!/usr/bin/env python3
# Second hand on the avoid-pays night of 2026-12-14 (prereg/avoid_pays_2026-12-14.md), home VS.
# Reads only pre/runs/*.json, pre/job/{manifest,raw_counts}.json, pays/runs/*.json, pays/job/{manifest,raw_counts}.json,
# and the 2026-12-12 fez scan's avoid_edges.json and score.json (reasons a, b, c and the scored edges); none of
# gpu/avoid_pays.py, gpu/readout_pre.py, tools/avoid_edges_e.py, tools/avoid_edges.py, gpu/newq_common.py.
# The night's pre/readout.json, avoid_edges_e.json and pays/score.json are read only at the end, to compare.
# Rule (e): per qubit P(0 | |0...0>) and P(1 | |1...1>); low when the smaller is below 0.90; every scored edge touching
# a low qubit gets reason e. The reading: m(chain) = mean over the interior qubits (all but the two ends) of P(reads 0)
# on the mirror; m(arm) = mean of its three chains; D = m(G) - m(W); SE = the six chains' SEs in quadrature, each
# chain's SE = sqrt(sum of the interior qubits' binomial variances) / number of interior qubits, and an arm's mean of
# three chains carries 1/3 of each; G KEEPS MORE when D > 2 SE, W KEEPS MORE when D < -2 SE, NO DIFFERENCE SEEN
# otherwise; AV-1 holds on G KEEPS MORE.
# usage: python avoid_pays_second_hand.py NIGHT_DIR SCAN_EDGES_DIR OUT.json
# Author: The Architect <love.os.architect@proton.me>
import json
import math
import os
import sys

N, SCAN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]


def as_list(v):
    return json.loads(v) if isinstance(v, str) else v


def key(e):
    a, b = sorted(int(x) for x in (e.split("-") if isinstance(e, str) else e))
    return a, b


def load_job(d):
    man = json.load(open(os.path.join(d, "job", "manifest.json")))
    raw = json.load(open(os.path.join(d, "job", "raw_counts.json")))
    cell = {c["cell"]: c["name"] for c in man["cells"]}
    names = [cell[p["cell"]] for p in man["pubs"]]
    rows = {int(r["pub"]): r["counts"] for r in raw["rows"]}
    out = {}
    for i, nm in enumerate(names):
        run = json.load(open(os.path.join(d, "runs", nm + ".json")))
        meas = [int(q) for q in as_list(run["measured"])]
        counts = rows[i]
        n = sum(counts.values())
        p0 = {}
        for j, q in enumerate(meas):
            zeros = sum(c for k, c in counts.items() if k.replace(" ", "")[-1 - j] == "0")
            p0[q] = zeros / n
        allzero = sum(c for k, c in counts.items() if set(k.replace(" ", "")) <= {"0"}) / n
        out[nm] = dict(run=run, n=n, p0=p0, p_all0=allzero, chain=[int(q) for q in as_list(run["chain"])])
    return out


# 1. rule (e) from the small readout job, and the 61-edge list
pre = load_job(os.path.join(N, "pre"))
ro0 = next(v for v in pre.values() if v["run"]["role"] == "readout0")
ro1 = next(v for v in pre.values() if v["run"]["role"] == "readout1")
shares = {q: dict(p0_given_0=ro0["p0"][q], p1_given_1=1 - ro1["p0"][q]) for q in ro0["p0"]}
low_e = sorted(q for q, v in shares.items() if min(v["p0_given_0"], v["p1_given_1"]) < 0.90)
base = json.load(open(os.path.join(SCAN, "avoid_edges.json")))
scored = [key(r["edge"]) for r in json.load(open(os.path.join(SCAN, "score.json")))["rows"]]
reasons = {key(i["edge"]): set(i["reasons"]) for i in base["edges"]}
for e in scored:
    if set(e) & set(low_e):
        reasons.setdefault(e, set()).add("e")
listed = {f"{a}-{b}": sorted(r) for (a, b), r in sorted(reasons.items())}

# 2. the main job
pays = load_job(os.path.join(N, "pays"))
chains = {}
for nm, v in pays.items():
    r = v["run"]
    if r["role"] != "mirror":
        continue
    cid = f"{r['arm']}{r['index']}"
    ch = v["chain"]
    interior = ch[1:-1]
    m = sum(v["p0"][q] for q in interior) / len(interior)
    se = math.sqrt(sum(v["p0"][q] * (1 - v["p0"][q]) / v["n"] for q in interior)) / len(interior)
    r0 = pays[f"pays_{cid}_ro0"]
    r1 = pays[f"pays_{cid}_ro1"]
    bonds = [key((ch[i], ch[i + 1])) for i in range(len(ch) - 1)]
    chains[cid] = dict(arm=r["arm"], chain=ch, m=m, se=se, p_all=v["p_all0"],
                       readout_interior={"0": sum(r0["p0"][q] for q in interior) / len(interior),
                                         "1": sum(1 - r1["p0"][q] for q in interior) / len(interior)},
                       bonds_with_reasons={f"{a}-{b}": sorted(reasons[(a, b)]) for a, b in bonds if (a, b) in reasons},
                       listed_bonds_abc=[f"{a}-{b}" for a, b in bonds if reasons.get((a, b), set()) & {"a", "b", "c"}],
                       mirror_p0={str(q): v["p0"][q] for q in ch}, readout0_p0={str(q): r0["p0"][q] for q in ch},
                       readout1_p1={str(q): 1 - r1["p0"][q] for q in ch})
arm = {}
for A in ("G", "W"):
    cs = [c for c in chains.values() if c["arm"] == A]
    arm[A] = (sum(c["m"] for c in cs) / len(cs), math.sqrt(sum(c["se"] ** 2 for c in cs)) / len(cs))
D = arm["G"][0] - arm["W"][0]
se_D = math.sqrt(arm["G"][1] ** 2 + arm["W"][1] ** 2)
word = "G KEEPS MORE" if D > 2 * se_D else "W KEEPS MORE" if D < -2 * se_D else "NO DIFFERENCE SEEN"
# the instruction's wording: "the six chains' SEs in quadrature" without the 1/3; shown beside
se_D_plain = math.sqrt(sum(c["se"] ** 2 for c in chains.values()))

# 3. G avoids every edge with a, b, c or e; W's listed bonds counted by a, b, c
g_check = {cid: c["bonds_with_reasons"] for cid, c in chains.items() if c["arm"] == "G"}
w_counts = {cid: len(c["listed_bonds_abc"]) for cid, c in chains.items() if c["arm"] == "W"}

# 4. beside: where W's loss sits (mirror return per qubit, against the G mean of interior qubits)
g_mean_q = sum(sum(c["mirror_p0"][str(q)] for q in c["chain"][1:-1]) for c in chains.values() if c["arm"] == "G") / \
    sum(len(c["chain"]) - 2 for c in chains.values() if c["arm"] == "G")
w_loss = sorted(((g_mean_q - c["mirror_p0"][str(q)], q, cid) for cid, c in chains.items() if c["arm"] == "W"
                 for q in c["chain"][1:-1]), reverse=True)

# compare with the record (read only now)
rec_ro = json.load(open(os.path.join(N, "pre", "readout.json")))
rec_low = as_list(rec_ro["low_qubits"])
rec_q = rec_ro["qubits"] if isinstance(rec_ro["qubits"], dict) else json.loads(rec_ro["qubits"].replace("'", '"'))
worst_ro = max(max(abs(rec_q[str(q)]["p0_given_0"] - v["p0_given_0"]), abs(rec_q[str(q)]["p1_given_1"] - v["p1_given_1"]))
               for q, v in shares.items())
rec_e = json.load(open(os.path.join(N, "avoid_edges_e.json")))
rec_list = {i["edge"]: sorted(i["reasons"]) for i in rec_e["edges"]}
rec_sc = json.load(open(os.path.join(N, "pays", "score.json")))
diff = []
for cid, c in chains.items():
    rc = rec_sc["chains"][cid]
    for f in ("m", "se", "p_all"):
        if abs(rc[f] - c[f]) > 1e-12:
            diff.append(f"{cid} {f} mine {c[f]} record {rc[f]}")
    for b in ("0", "1"):
        if abs(rc["readout_interior"][b] - c["readout_interior"][b]) > 1e-12:
            diff.append(f"{cid} readout_interior {b}")
    if sorted(map(tuple, rc["listed_bonds"])) != sorted(key(e) for e in c["listed_bonds_abc"]):
        diff.append(f"{cid} listed_bonds mine {c['listed_bonds_abc']} record {rc['listed_bonds']}")
for A in ("G", "W"):
    if abs(rec_sc[A][0] - arm[A][0]) > 1e-12 or abs(rec_sc[A][1] - arm[A][1]) > 1e-12:
        diff.append(f"arm {A} mine {arm[A]} record {rec_sc[A]}")
for f, v in (("D", D), ("se", se_D)):
    if abs(rec_sc[f] - v) > 1e-12:
        diff.append(f"{f} mine {v} record {rec_sc[f]}")
if rec_sc["word"] != word:
    diff.append(f"word mine {word} record {rec_sc['word']}")
if rec_sc["av1"] != ("HOLDS" if word == "G KEEPS MORE" else "DOES NOT HOLD"):
    diff.append("av1")

out = dict(readout=dict(judged=len(shares), low_e=low_e, record_low=rec_low, same_low=low_e == rec_low,
                        worst_share_diff=worst_ro, low_shares={str(q): shares[q] for q in low_e}),
           list61=dict(edges=len(listed), counts={x: sum(x in r for r in listed.values()) for x in "abce"},
                       e_only=sum(r == ["e"] for r in listed.values()), same_as_record=listed == rec_list,
                       only_mine=sorted(set(listed) - set(rec_list)), only_record=sorted(set(rec_list) - set(listed))),
           chains={cid: {k: v for k, v in c.items() if k not in ("mirror_p0", "readout0_p0", "readout1_p1")}
                   for cid, c in sorted(chains.items())},
           arms={A: dict(m=arm[A][0], se=arm[A][1]) for A in arm}, D=D, se=se_D, word=word,
           AV_1="HOLDS" if word == "G KEEPS MORE" else "DOES NOT HOLD",
           se_if_six_in_quadrature_without_thirds=se_D_plain,
           G_avoids_listed={cid: (len(v) == 0) for cid, v in g_check.items()}, G_listed_bonds=g_check,
           W_listed_bonds_abc=w_counts,
           per_qubit={cid: dict(mirror_p0=c["mirror_p0"], readout0_p0=c["readout0_p0"], readout1_p1=c["readout1_p1"])
                      for cid, c in sorted(chains.items())},
           W_loss_against_G_interior_mean=dict(g_interior_mean=g_mean_q,
                                               largest=[dict(qubit=q, chain=cid, loss=l) for l, q, cid in w_loss[:8]]),
           vs_record=dict(score_differences=diff))
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("rule e low:", low_e, "| record:", rec_low, "| worst share diff", worst_ro)
print("61-edge list:", len(listed), out["list61"]["counts"], "e only", out["list61"]["e_only"], "same:", listed == rec_list)
for cid, c in sorted(chains.items()):
    print(f"{cid} {c['chain'][0]}..{c['chain'][-1]} m {c['m']:.4f} se {c['se']:.4f} P(all 0) {c['p_all']:.4f} "
          f"listed(a,b,c) {len(c['listed_bonds_abc'])} with-reason bonds {c['bonds_with_reasons']}")
print(f"G {arm['G'][0]:.4f} W {arm['W'][0]:.4f} D {D:+.4f} SE {se_D:.4f} -> {word}; AV-1 {out['AV_1']}; "
      f"(six SEs in quadrature without the thirds: {se_D_plain:.4f})")
print("score differences:", len(diff), diff[:5])
print("W loss largest:", [(x['qubit'], x['chain'], round(x['loss'], 3)) for x in out['W_loss_against_G_interior_mean']['largest']])
