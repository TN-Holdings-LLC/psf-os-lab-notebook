"""Second hand (workplace VS), 2026-12-17c item 1: paper 13's numbers again from the raw counts.

Reads, under the notebook: job/raw_counts.json, job/manifest.json, job/circuits.qpy (which qubit goes to which bit),
runs/*.json, queue.json, submission.json; the rules are read from prereg/*.md and written here. No tool of the notebook
is imported or run and no calibration number is read. The sealed answers (base_answers, answers.json) are not opened:
DQ1 is pooled from the arms' recorded scores (marked RECORD), the return night's exact values come from my own state
vector. My values are written as numbers.md writes them and compared as text with it, with tables.md and with draft.md.

  python vs_paper13.py NOTEBOOK     (output: one line per row; nothing is written to the notebook)
"""
import gzip
import io
import json
import math
import os
import re
import sys

import numpy as np
from qiskit import qpy

R = sys.argv[1]
OK = BAD = 0
DIFF = []


def P(*a):
    return os.path.join(R, *a)


def J(*a):
    return json.load(open(P(*a), encoding="utf-8"))


NUM = [x.rstrip("\n") for x in open(P("notes/paper13/numbers.md"), encoding="utf-8")]
TAB = open(P("notes/paper13/tables.md"), encoding="utf-8").read()
DRA = " ".join(open(P("notes/paper13/draft.md"), encoding="utf-8").read().split())


def show(x):                                   # the output keeps at most 3 decimals (the records' rule)
    return re.sub(r"(\d\.\d{3})\d+", r"\1..", x)


def cmp_(where, name, mine, theirs):
    global OK, BAD
    if mine == theirs:
        OK += 1
        print(f"same  {where}: {name}: {show(mine)}")
    else:
        BAD += 1
        DIFF.append((where, name, mine, theirs))
        print(f"DIFF  {where}: {name}: mine {show(mine)} | there {show(str(theirs))}")


SEC = {}
cur = None
for ln in NUM:
    if ln.startswith("## "):
        cur = ln[3:]
    elif ln.startswith("| ") and not ln.startswith("| number"):
        c = [x.strip().replace("\x00", "|") for x in ln.replace("\\|", "\x00").strip("| ").split(" | ")]
        SEC.setdefault(cur, []).append([c[0], c[1], c[2] if len(c) > 2 else "", False])


def num(sec, start, mine):
    h = [r for r in SEC[sec] if r[0].startswith(start)]
    if len(h) != 1:
        raise SystemExit(f"row? {sec} / {start}: {len(h)}")
    h[0][3] = True
    cmp_("numbers.md [" + sec + "]", h[0][0][:90], mine, h[0][1])


def says(name, *texts):
    for t in texts:
        cmp_("draft.md", name, t, t if t in DRA else "not in the text")


# ---- counts -> <Z> and joint outcomes
class Job:
    def __init__(self, *d):
        self.m, self.raw = J(*d, "job/manifest.json"), J(*d, "job/raw_counts.json")
        f = P(*d, "job/circuits.qpy")
        b = open(f, "rb").read() if os.path.exists(f) else gzip.open(f + ".gz").read()
        cs = qpy.load(io.BytesIO(b))
        cell = {c["cell"]: c["name"] for c in self.m["cells"]}
        cnt = {r["pub"]: r["counts"] for r in self.raw["rows"]}
        self.c, self.bit = {}, {}
        for i, p in enumerate(self.m["pubs"]):
            n = cell[p["cell"]]
            self.c[n] = cnt[i]
            self.bit[n] = {cs[i].find_bit(x.qubits[0]).index: cs[i].find_bit(x.clbits[0]).index
                           for x in cs[i].data if x.operation.name == "measure"}
        self.rec = {}
        rd = P(*d, "runs")
        for f in os.listdir(rd):
            if f.endswith(".json"):
                self.rec[f[:-5]] = json.load(open(os.path.join(rd, f)))
        self.sec = self.raw["metrics"]["usage"]["qpu_charge_time_seconds"]
        s = open(P(*d, "job/submission.json")).read()
        self.sub = s

    def n(self, name):
        return sum(self.c[name].values())

    def z(self, name, q):
        k = self.bit[name][q]
        return sum(v * (1 - 2 * int(s.replace(" ", "")[-1 - k])) for s, v in self.c[name].items()) / self.n(name)

    def p0(self, name, q):
        return (1 + self.z(name, q)) / 2

    def joint(self, name, chain, bits):
        """share of shots in which chain[i] reads bits[i]"""
        ks = [self.bit[name][q] for q in chain]
        return sum(v for s, v in self.c[name].items()
                   if all(s.replace(" ", "")[-1 - k] == b for k, b in zip(ks, bits))) / self.n(name)


def vz(z, n):
    return (1 - z * z) / n


def vp(p, n):
    return p * (1 - p) / n


def q_(a):
    return math.sqrt(a)


# ---- DD night
s = "DD night"
pend = J("results/dd-night-2026-12-03/fetch_in/queue.json")
print("queue.json of the stopped first run, ibm_fez:", json.dumps(pend)[:0] or [v for k, v in (pend.items() if isinstance(pend, dict) else [])][:0] or str(re.findall(r'"ibm_fez"[^}]*', json.dumps(pend))[:1])[:160])
dd = Job("results/dd-night-2026-12-03b/dd")
ARM = ("A0", "A1", "A2")
for q in (101, 102, 103, 104):
    d, v = 0, 0
    for a in ARM:
        n0, n1 = f"p2d_{a}_t4_L_s00_mirror", f"p2d_{a}_t4_L_s00_mirror_dd"
        z0, z1 = dd.z(n0, q), dd.z(n1, q)
        d += (z1 - z0) / 3
        v += (vz(z0, dd.n(n0)) + vz(z1, dd.n(n1))) / 9
    w = "RAISED BY DD" if d > 2 * q_(v) else "LOWERED BY DD" if d < -2 * q_(v) else "NO CHANGE SEEN"
    num(s, f"DQ2 q{q}", f"{d:+.3f} ({q_(v):.3f}), {w}")
    if q == 104:
        says("q104 DD", f"q104 {d:+.3f} ({q_(v):.3f})")
S5 = {a: J(f"results/dd-night-2026-12-03b/dd/arms/{a}/scores5.json")["cells"] for a in ("nodd", "dd")}
S3 = {a: J(f"results/dd-night-2026-12-03b/dd/arms/{a}/scores3.json")["cells"] for a in ("nodd", "dd")}


def find(cell, r):
    if r == "W":
        return tuple(S3[a][cell][k] for a in ("nodd", "dd") for k in ("W_excess", "W_excess_se"))
    for src in (S5, {a: {cell: S3[a][cell]["rulers"]} for a in S3}):
        c = {a: src[a][cell] for a in src}
        if isinstance(c["dd"].get(r), dict) and "d" in c["dd"][r]:
            return c["nodd"][r]["d"], c["nodd"][r]["se"], c["dd"][r]["d"], c["dd"][r]["se"]
    return None


for r in ("d", "de", "W"):
    x = [find(f"{a}_t3_L", r) for a in ARM]
    if None in x:
        print("RECORD: ruler", r, "not found in scores5/scores3")
        continue
    m0, m1 = np.mean([i[0] for i in x]), np.mean([i[2] for i in x])
    se = q_(sum(i[1] ** 2 + i[3] ** 2 for i in x)) / 3
    w = "NO CHANGE SEEN" if abs(m1 - m0) <= 2 * se else ("SMALLER" if abs(m1) < abs(m0) else "LARGER") + " WITH DD"
    print("(next row pooled from the RECORD's per-arm rulers, not from the counts)")
    num(s, f"DQ1 {dict(W='raw_W_excess').get(r, r)}:", f"{m1 - m0:+.3f} ({se:.3f}), {w}")
print("circuits in the job:", len(dd.m["pubs"]), "shots", set(sum(c.values()) for c in dd.c.values()), "charged", dd.sec,
      "s; formula", round(2.6 + 2.69e-4 * 350 * 1000, 1))

# ---- split night
s = "split night"
sp = Job("results/split-2026-12-04/split")


def diff(j, n1, q1, n0, q0):
    a, b = j.z(n1, q1), j.z(n0, q0)
    return a - b, vz(a, j.n(n1)) + vz(b, j.n(n0))


tau = {}
for f, r in sp.rec.items():
    if f.startswith("a_wait"):
        tau[f] = {k: v for k, v in r.items() if "tau" in k}
print("tau fields:", tau.get("a_wait_s1_tau2"), tau.get("a_wait_s1_tau3"))
mv = []
for q in (101, 102, 103, 104):
    d, v = diff(sp, "a_wait_s1_tau3", q, "a_wait_s1_tau0", q)
    d0, v0 = diff(sp, "a_wait_s0_tau3", q, "a_wait_s0_tau0", q)
    w = "NOT READ" if abs(d0) > 2 * q_(v0) else "MOVES WITH THE WAIT" if d > 2 * q_(v) else "NO MOVE SEEN"
    mv.append(d)
    num(s, f"SQ-A q{q}", f"{d:+.3f} ({q_(v):.3f}), {w}")
    d, v = diff(sp, "a2_plus_dd", q, "a2_plus_nodd", q)
    w = "RAISED BY DD" if d > 2 * q_(v) else "LOWERED BY DD" if d < -2 * q_(v) else "NO CHANGE SEEN"
    num(s, f"SQ-A' q{q}", f"{d:+.3f} ({q_(v):.3f}), {w}")
says("SQ-A range", f"{min(mv):+.3f} to {max(mv):+.3f}")
ret = []
for a, b in ((101, 102), (102, 103), (103, 104)):
    n = [f"b_cz_{a}_{b}_k{k}" for k in (0, 16)]
    (d1, v1), (d2, v2) = diff(sp, n[0], a, n[1], a), diff(sp, n[0], b, n[1], b)
    d, se = (d1 + d2) / 2, q_(v1 + v2) / 2
    num(s, f"SQ-B {a}-{b}", f"{d:+.3f} ({se:.3f}), " + ("FALLS WITH CZ" if d > 2 * se else "NO FALL SEEN"))
    z16 = [sp.z(n[1], x) for x in (a, b)]
    z0 = [sp.z(n[0], x) for x in (a, b)]
    print(f"   {a}-{b} ends at k = 16: {z16[0]:+.3f} {z16[1]:+.3f}")
    if a != 102:
        ret.append((sum(z16) / sum(z0)) ** (1 / 16))
says("split, SQ-B", "102-103 by d +1.163 (0.012) against +0.090 and +0.028")
num(s, "charged seconds", f"{sp.sec} s (formula {2.6 + 2.69e-4 * 35 * 4000:.1f} s)")


# ---- edge scans
def scan(*d):
    j = Job(*d)
    rows, z0q = {}, {}
    for f, r in j.rec.items():
        if r["k"] == 0:
            for q in r["measured"]:
                z0q.setdefault(q, []).append(j.z(f, q))
    for f, r in j.rec.items():
        if r["k"] != 16:
            continue
        f0 = f.replace("_k16", "_k00")
        for a, b in r["edges"]:
            x = [(j.z(f0, q), j.z(f, q)) for q in (a, b)]
            dd_ = sum(u - w for u, w in x) / 2
            se = q_(sum(vz(u, 4000) + vz(w, 4000) for u, w in x)) / 2
            m = sum(w for _, w in x) / 2
            sm = q_(sum(vz(w, 4000) for _, w in x)) / 2
            rows[(min(a, b), max(a, b))] = dict(d=round(dd_, 4), dx=dd_, se=se, m=m, falls=dd_ > 2 * se, neg=m < -2 * sm, ends=x)
    rank = sorted(rows, key=lambda e: (-rows[e]["d"], e))
    top = rank[:round(len(rows) / 4)]
    low = sorted(q for q, v in z0q.items() if np.mean(v) < 0.5)
    rs = {e: "".join(k for k, t in (("a", rows[e]["neg"]), ("b", e in top), ("c", bool(set(e) & set(low)))) if t) for e in rows}
    return j, rows, rank, top, low, {e: r for e, r in rs.items() if r}


nm = lambda e: f"{e[0]}-{e[1]}"


def quant(rows, how=lambda p, n: int(p * (n - 1))):
    v = sorted(r["d"] for r in rows.values())
    return [v[how(p, len(v))] for p in (.25, .5, .75)]


def neg2(rows):
    return ", ".join(f"{nm(e)} {rows[e]['d']:+.3f}" for e in sorted(rows, key=lambda e: rows[e]["d"]) if rows[e]["dx"] < -2 * rows[e]["se"])


def lst(L, k="abc"):
    return f"{len(L)} (" + ", ".join(str(sum(x in r for r in L.values())) for x in k)


s = "edge scan"
e1 = scan("results/edge-scan-2026-12-07/edges")
j, rows, rank, top, low, L1 = e1
num(s, "scored edges", f"{len(rows)}; {sum(r['falls'] for r in rows.values())}")
num(s, "NEGATIVE AT K", ", ".join(nm(e) for e in rank if rows[e]["neg"]))
r = rows[(102, 103)]
num(s, "ES-1 102-103", f"{r['d']:+.3f} ({r['se']:.3f}), FALLS WITH CZ, {r['m']:.4f}")
says("ES-1", f"d {r['d']:+.3f} ({r['se']:.3f}), mean <Z> at k = 16 {r['m']:.4f}")
v = sorted(x["d"] for x in rows.values())
num(s, "d over the edges", f"{v[0]:.3f}, " + ", ".join(f"{x:.3f}" for x in quant(rows)) + f", {v[-1]:.3f}")
says("d range", f"d from {v[0]:.3f} to {v[-1]:.3f}, median {quant(rows)[1]:.3f}")
num(s, "beside: edges with d below 0", neg2(rows))
num(s, "charged seconds", f"{j.sec} s")
num(s, "avoid list", lst(L1) + f"); {low}")
(a0, a16), (b0, b16) = rows[(82, 83)]["ends"] if 82 in j.rec else rows[(82, 83)]["ends"]
f = [f for f, r in j.rec.items() if [82, 83] in r["edges"] or [83, 82] in r["edges"]]
z = {(q, k): j.z(f[0][:-2] + f"{k:02d}", q) for q in (82, 83) for k in (0, 16)}
num(s, "beside: own <Z> of 82 and 83 on 82-83, k= 0", f"82 {z[82, 0]:+.3f}, 83 {z[83, 0]:+.3f}")
num(s, "beside: own <Z> of 82 and 83 on 82-83, k=16", f"82 {z[82, 16]:+.3f}, 83 {z[83, 16]:+.3f}")
n6 = [e for e in rows if rows[e]["dx"] < -2 * rows[e]["se"]]
print("   edges below 0 by more than 2 SE:", len(n6), "of them touching 57 or 82:", sum(bool(set(e) & {57, 82}) for e in n6))

s = "kingston scan"
k1 = scan("results/edge-repeat-K-2026-12-09/edges_kingston")
j, rows, rank, top, low, L = k1
num(s, "scored edges", f"{len(rows)}; {sum(r['falls'] for r in rows.values())}")
num(s, "NEGATIVE AT K", ", ".join(nm(e) for e in rank if rows[e]["neg"]))
r = rows[(37, 45)]
num(s, "37-45", f"{r['d']:+.3f} ({r['se']:.3f}), FALLS WITH CZ, {r['m']:.4f}")
v = sorted(x["d"] for x in rows.values())
num(s, "d over the edges", f"{v[0]:.3f}, " + ", ".join(f"{x:.3f}" for x in quant(rows)) + f", {v[-1]:.3f}")
print("   three quarters by three methods: int(p(n-1))", f"{quant(rows)[2]:.3f}", "int(p n)", f"{quant(rows, lambda p, n: int(p * n))[2]:.3f}",
      "linear", f"{np.quantile(v, .75):.3f}")
num(s, "beside: edges with d below 0", neg2(rows))
num(s, "charged seconds", f"{j.sec} s")
num(s, "avoid list", lst(L) + f"); {low}")

s = "fez repeat scan"
e2 = scan("results/edge-repeat-F-2026-12-12/edges")
j, r2, rank2, top2, low2, L2 = e2
three = [(63, 64), (102, 103), (27, 28)]
num(s, "ER-1", ("HOLDS" if all(e in top2 for e in three) else "FAILS") + "; " + ", ".join(
    f"{nm(e)} {r2[e]['d']:+.3f}" for e in sorted(three, key=lambda e: -r2[e]["d"])))
kept = len(set(e1[3]) & set(top2))
p = kept / len(e1[3])
wd = {str(t): "STAYS" if p >= t else "?" for t in (.4, .5, .6)}
num(s, "ER-2", f"{kept} of {len(e1[3])}, {p:.3f} ({q_(p * (1 - p) / 43):.3f}), {wd}")
num(s, "FALLS WITH CZ", f"{sum(r['falls'] for r in r2.values())} of {len(r2)}; {[nm(e) for e in rank2 if r2[e]['neg']]}")
num(s, "charged seconds", f"{j.sec} s")
num(s, "avoid list", lst(L2) + f"); {low2}")
print("   low at k = 0: first", e1[4], "second", low2, "both", sorted(set(e1[4]) & set(low2)))
for t, rr in (("first", e1[1]), ("second", r2)):
    v = [x["d"] for x in rr.values()]
    print(f"   {t} night: the 43rd largest d (the last of the top quarter) {sorted(v)[-43]:.3f}, the 43rd smallest {sorted(v)[42]:.3f}")
    print(f"   quartiles, {t} night: int(p(n-1))", [f"{x:.3f}" for x in quant(rr)], "int(p n)",
          [f"{x:.3f}" for x in quant(rr, lambda p, n: int(p * n))], "linear", [f"{np.quantile(v, p_):.3f}" for p_ in (.25, .5, .75)])


def ranks(x):
    x = np.asarray(x)
    return np.array([(x < a).sum() + ((x == a).sum() + 1) / 2 for a in x])


es = sorted(r2)
print(f"   Spearman over {len(es)}: {np.corrcoef(ranks([e1[1][e]['d'] for e in es]), ranks([r2[e]['d'] for e in es]))[0, 1]:.2f}")
o1, o2 = sorted(set(L1) - set(L2)), sorted(set(L2) - set(L1))
print("   lists: shared", len(set(L1) & set(L2)), "only first", [(nm(e), L1[e]) for e in o1], "only second", [(nm(e), L2[e]) for e in o2])
T = TAB
for e in three:
    cmp_("tables.md 9", nm(e), f"{nm(e)} d {r2[e]['d']:+.3f}", f"{nm(e)} d {r2[e]['d']:+.3f}" if f"{nm(e)} d {r2[e]['d']:+.3f}" in T else "not there")

# ---- arrow night
s = "arrow night (question 3)"
ar = Job("results/arrow-night-2026-12-09/arrow")
sg = {}
for pl in "AB":
    for st in (1, 2, 4):
        n = {f: f"arrow_{pl}_s{st}_{f}" for f in "FB"}
        x = {f: ar.joint(n[f], ar.rec[n[f]]["chain"], "0" * 12) for f in "FB"}
        d, se = x["F"] - x["B"], q_(sum(vp(x[f], ar.n(n[f])) for f in "FB"))
        w = "SAME BOTH WAYS" if abs(d) <= 2 * se else ("FORWARD" if d > 0 else "BACKWARD") + " FIRST RETURNS MORE"
        sg[pl, st] = d > 0
        num(s, f"{pl}, s = {st}", f"{x['F']:.4f}, {x['B']:.4f}, {d:+.3f} ({se:.3f}), {w}")
num(s, "beside (declared, no word)", ", ".join("same" if sg["A", t] == sg["B", t] else "opposite" for t in (1, 2, 4)))
num(s, "charged seconds", f"{ar.sec} s")

# ---- arrow-phase
s = "arrow-phase test"
ph = Job("results/arrow-phase-2026-12-11/phase")
tab8 = {x.split("|")[1].strip(): x for x in TAB.splitlines() if x.startswith("| A |") or x.startswith("| B |")}
words = {}
for pl in "AB":
    pts = []
    for phi in (-.2, -.1, -.05, 0, .05, .1, .2):
        t = {r["first"]: n for n, r in ph.rec.items() if r["place"] == pl and abs(r["phi"] - phi) < 1e-9}
        x = {f: ph.joint(t[f], ph.rec[t[f]]["chain"], "0" * 12) for f in "FB"}
        pts.append((phi, x["F"] - x["B"], q_(sum(vp(x[f], ph.n(t[f])) for f in "FB"))))
    X = np.array([i for i in pts if abs(i[0]) <= .1])
    w = 1 / X[:, 2] ** 2
    xm, ym = (w * X[:, 0]).sum() / w.sum(), (w * X[:, 1]).sum() / w.sum()
    sxx = (w * (X[:, 0] - xm) ** 2).sum()
    b = (w * (X[:, 0] - xm) * (X[:, 1] - ym)).sum() / sxx
    sb = 1 / q_(sxx)
    d0 = pts[3]
    w1 = "D MOVES WITH THE PHASE" if abs(b) > 2 * sb else "D DOES NOT MOVE WITH THE PHASE"
    w2 = "NO SIGN AT 0" if abs(d0[1]) <= 2 * d0[2] else "THE SIGN TURNS" if any(abs(i[1]) > 2 * i[2] and i[1] * d0[1] < 0 for i in pts) else "THE SIGN DOES NOT TURN"
    words[pl] = w1
    num(s, f"{pl}: slope", f"{b:+.3f} ({sb:.3f}), {w1}, {w2}")
    num(s, f"{pl}: D at phi = 0", f"{d0[1]:+.3f} ({d0[2]:.3f})")
    num(s, f"beside (declared): {pl}", f"phi = {xm - ym / b:+.2f}")
    cmp_("tables.md 8", pl, f"| {pl} | " + " | ".join(f"{d:+.3f} ({e:.3f})" for _, d, e in pts) + f" | {b:+.3f} ({sb:.3f}) | {w1}; {w2} |", tab8[pl])
num(s, "AP-1", "HOLDS" if all(w == "D MOVES WITH THE PHASE" for w in words.values()) else "DOES NOT HOLD")
num(s, "charged seconds", f"{ph.sec} s")


# ---- return night (exact values: own state vector; the sealed answers are not opened)
def ising_return(n, st, bits):
    t = np.zeros((2,) * n, complex)
    t[tuple(int(b) for b in bits)] = 1
    c, i = math.cos(.125), -1j * math.sin(.125)          # rx(0.25)
    sgn = np.zeros((2,) * n)
    zz = [np.array([1, -1]).reshape([2 if a == k else 1 for a in range(n)]) for k in range(n)]
    for k in range(n - 1):
        sgn = sgn + zz[k] * zz[k + 1]
    for _ in range(st):
        for half in (0, 1):
            for k in range(n):
                t = c * t + i * np.flip(t, k)
            if not half:
                t = t * np.exp(-.25j * sgn)                # rzz(0.5) on every bond
    return float(abs(t[tuple(int(b) for b in bits)]) ** 2)


s = "return night (question 1)"
rt = Job("results/return-night-2026-12-10/ret")
lo, hi = min(ret), max(ret)
print(f"   retention per CZ from my split numbers: 1 - {(1 - lo) * 1e3:.1f}e-3 and 1 - {(1 - hi) * 1e3:.1f}e-3")
tb, allw, rp = {"alt01": "0101...", "alt10": "1010...", "zeros": "00...0"}, set(), {}
for st_, lab in tb.items():
    for t in (1, 2, 4, 6, 8):
        n = f"ret_{st_}_s{t}"
        r = rt.rec[n]
        p = rt.joint(n, r["chain"], r["start_bits"][::-1])   # start_bits is written from the chain's far end (bit 0 last)
        rp[st_, t] = p
        ex, cz = ising_return(12, t, r["start_bits"]), 22 * t
        se = q_(vp(p, rt.n(n)))
        m = [x ** (2 * cz) * ex + (1 - x ** (2 * cz)) / 4096 for x in (lo, hi)]
        w = "FOLLOWS THE EXACT" if abs(p - ex) <= 2 * se else "BELOW THE EXACT" if p < ex else "ABOVE THE EXACT"
        allw.add(w)
        num(s, f"{lab}, s = {t}", f"{p:.3f} ({se:.3f}), {ex:.3f}, {m[0]:.3f}..{m[1]:.3f}, {w}")
    n = f"ret_{st_}_readout"
    p = rt.joint(n, rt.rec[n]["chain"], rt.rec[n]["start_bits"][::-1])
    num(s, f"{lab}, readout", f"{p:.3f} ({q_(vp(p, rt.n(n))):.3f})")
print("   words:", allw, "; |00...0> above both alternating starts at every s:", all(rp["zeros", t] > max(rp["alt01", t], rp["alt10", t]) for t in (1, 2, 4, 6, 8)))
num(s, "charged seconds", f"{rt.sec} s")

# ---- size night
s = "size night (question 2)"
sz = Job("results/size-night-2026-12-11/size")
t7 = {}
for a in "AB":
    def mean(n, ks, ch=sz.rec[f"size_{a}_n16_mirror"]["chain"]):
        p = [sz.p0(n, ch[k]) for k in ks]
        return float(np.mean(p)), sum(vp(x, sz.n(n)) for x in p) / len(p) ** 2
    m4, v4 = mean(f"size_{a}_n4_mirror", (1, 2))
    num(s, f"{a}, n = 4:", f"{m4:.4f} ({q_(v4):.4f})")
    t7[a] = [f"{m4:.4f} ({q_(v4):.4f})"]
    bi = [1, 2, 5, 6, 9, 10, 13, 14]
    fol, f2 = [], []
    for lab, n, ks in [(f"n = {k}", f"size_{a}_n{k}_mirror", range(1, k - 1)) for k in (8, 12, 16)] + [("n = 16 in blocks of 4", f"size_{a}_n16_blocks4", bi)]:
        m, v = mean(n, list(ks))
        d, se = m - m4, q_(v + v4)
        w = "SAME PER QUBIT" if abs(d) <= 2 * se else "MORE LOSS AT LARGER n" if d < 0 else "LESS LOSS AT LARGER n"
        num(s, f"{a}, {lab}:", f"{m:.4f} ({q_(v):.4f}), {d:+.4f} ({se:.4f}), {w}")
        t7[a].append(f"{m:.4f} ({q_(v):.4f}) | {d:+.4f} ({se:.4f}) | {w}")
        m2, v2 = mean(n, (1, 2))
        f2.append(f"{(m2 - m4) * 1e3:+.4f} ({q_(v2 + v4) * 1e3:.4f})")
        fol.append(f"{m2 - m4:+.4f} ({q_(v2 + v4):.4f})")
    print(f"   {a} positions 1-2 in 1e-3:", "; ".join(f2))
    num(s, "beside: the same qubits (positions 1-2)" if a == "A" else "beside: the same qubits followed across n, B", f"| {a} | " + " | ".join(fol) + " |")
    (m, v), (mb, vb) = mean(f"size_{a}_n16_mirror", bi), mean(f"size_{a}_n16_blocks4", bi)
    t = f"{m - mb:+.4f} ({q_(v + vb):.4f})".lstrip("+")
    says(f"{a} whole minus blocks", f"{a} {t}")
    ch = sz.rec[f"size_{a}_n16_mirror"]["chain"]
    if 90 in ch:
        b2 = [k for k in bi if ch[k] != 90]
        (m, v), (mb, vb) = mean(f"size_{a}_n16_mirror", b2), mean(f"size_{a}_n16_blocks4", b2)
        print(f"   {a} without qubit 90: {(m - mb) * 1e3:+.1f}e-3 ({q_(v + vb) * 1e3:.1f}e-3)")
        print("   qubit 90 P(0):", {n: f"{sz.p0(n, 90):.3f}" for n in (f"size_{a}_n16_ro0", f"size_{a}_n16_ro1", f"size_{a}_n16_mirror", f"size_{a}_n16_blocks4")})
for k, lab in enumerate(("n = 4", "n = 8", "n = 12", "n = 16", "n = 16 in blocks of 4")):
    line = next(x for x in TAB.splitlines() if x.startswith(f"| {lab} |"))
    cmp_("tables.md 7", lab, f"| {lab} | {t7['A'][k]} | " + ("reference |  | " if k == 0 else "") + f"{t7['B'][k]} |" + (" reference |  |" if k == 0 else ""), line)
num(s, "charged seconds", f"{sz.sec} s")

# ---- does avoiding pay
s = "does avoiding pay"
pr = Job("results/avoid-pays-2026-12-14/pre")
n0 = next(n for n in pr.c if n.endswith("0"))
n1 = next(n for n in pr.c if n.endswith("1"))
sh = {q: min(pr.p0(n0, q), 1 - pr.p0(n1, q)) for q in pr.bit[n0]}
le = sorted(q for q, v in sh.items() if v < .9)
LE = {e: r for e, r in {e: L2.get(e, "") + ("e" if set(e) & set(le) else "") for e in r2}.items() if r}
num(s, "the list", lst(LE, "abce") + f", {sum(r == 'e' for r in LE.values())}); {le}")
ap = Job("results/avoid-pays-2026-12-14/pays")
m, v, ro, mod, lit16, nocap, ch = {}, {}, {}, {}, {}, {}, {}
for c in ("G0", "G1", "G2", "W0", "W1", "W2"):
    n = f"pays_{c}_mirror"
    ch[c] = ap.rec[n]["chain"]
    p = [ap.p0(n, q) for q in ch[c][1:-1]]
    m[c], v[c] = float(np.mean(p)), sum(vp(x, 4000) for x in p) / 100
    ro[c] = float(np.mean([ap.p0(f"pays_{c}_ro0", q) for q in ch[c][1:-1]]))
    al = ap.joint(n, ch[c], "0" * 12)
    num(s, f"{c}: m", f"{m[c]:.4f} ({q_(v[c]):.4f}), {al:.3f}")
    cmp_("tables.md 10", c, f"| {c} | {m[c]:.4f} ({q_(v[c]):.4f}) | {al:.3f} |", next(x for x in TAB.splitlines() if x.startswith(f"| {c} |")))
    dd_ = [r2[tuple(sorted(e))]["d"] for e in zip(ch[c], ch[c][1:])]
    # the mirror holds 8 CZ on each bond (88 over 11 bonds), 16 on each interior qubit; `lit16` is 16 on each bond
    mod[c] = np.mean([(1 + max(-1, min(1, 1 - (dd_[k - 1] + dd_[k]) * 8 / 16))) / 2 for k in range(1, 11)])
    nocap[c] = np.mean([(1 + max(-1, 1 - (dd_[k - 1] + dd_[k]) * 8 / 16)) / 2 for k in range(1, 11)])
    lit16[c] = np.mean([(1 + max(-1, 1 - dd_[k - 1] - dd_[k])) / 2 for k in range(1, 11)])
    print(f"   {c}: listed bonds by a, b, c {sum(bool(set(L2.get(tuple(sorted(e)), ''))) for e in zip(ch[c], ch[c][1:]))}, by a, b, c, e "
          f"{sum(tuple(sorted(e)) in LE for e in zip(ch[c], ch[c][1:]))}; readout |0...0> interior {ro[c]:.3f}; minus mirror {ro[c] - m[c]:.3f}")
g, w_ = (np.mean([m[a + str(i)] for i in range(3)]) for a in "GW")
se, lit = q_(sum(v.values())) / 3, q_(sum(v.values()))
num(s, "m(G)", f"{g:.4f}, {w_:.4f}, {g - w_:+.4f} ({se:.4f}), " + ("G KEEPS MORE" if g - w_ > 2 * se else "?"))
print(f"   SE read literally (six SEs in quadrature): {lit * 1e3:.1f}e-3; D over it {(g - w_) / lit:.1f}")
num(s, "AV-1", "HOLDS" if g - w_ > 2 * se else "DOES NOT HOLD")
num(s, "beside (declared): the model's D", f"{np.mean([mod['G' + str(i)] for i in range(3)]) - np.mean([mod['W' + str(i)] for i in range(3)]):+.3f}")
print(f"   the model's D with 16 CZ on each bond instead of 8: {np.mean([lit16['G' + str(i)] for i in range(3)]) - np.mean([lit16['W' + str(i)] for i in range(3)]):+.3f}")
print(f"   the same without the upper limit <Z> <= 1 (the declaration names only the floor -1): {np.mean([nocap['G' + str(i)] for i in range(3)]) - np.mean([nocap['W' + str(i)] for i in range(3)]):+.3f}")
num(s, "charged seconds, main job", f"{ap.sec} s")
num(s, "charged seconds, small readout job", f"{pr.sec} s")
print("   interior readout of |0...0>: G", f"{np.mean([ro['G' + str(i)] for i in range(3)]):.3f}", "W", f"{np.mean([ro['W' + str(i)] for i in range(3)]):.3f}")
lost = 0
for c, q in (("W1", 149), ("W1", 150), ("W0", 49)):
    a, b = ap.p0(f"pays_{c}_mirror", q), ap.p0(f"pays_{c}_ro0", q)
    lost += (b - a) / 30
    print(f"   {q} in {c}: mirror {a:.3f}, readout0 in the main job {b:.3f}, readout0 in the small job {pr.p0(n0, q):.3f}; "
          f"P(1 | |1>) main {1 - ap.p0(f'pays_{c}_ro1', q):.3f}, small {1 - pr.p0(n1, q):.3f}")
dl = {c: sum(ap.p0(f"pays_{c}_ro0", q) - ap.p0(f"pays_{c}_mirror", q) for q in ch[c][1:-1]) / 30 for c in ("W0", "W1", "W2")}
for c in ("W0", "W1", "W2", "G0", "G1", "G2"):
    x = sorted(((ap.p0(f"pays_{c}_ro0", q) - ap.p0(f"pays_{c}_mirror", q)) / 10, q) for q in ch[c][1:-1])[::-1]
    print(f"   {c}: drop {sum(i for i, _ in x):.3f}, largest parts " + ", ".join(f"{q} {i:.3f}" for i, q in x[:3]))
gq = np.mean([ro["G" + str(i)] - m["G" + str(i)] for i in range(3)])
print(f"   the same three qubits' drop beyond a G qubit's mean drop: {lost - 3 * gq / 30:.3f} of D {g - w_:.3f}")
print(f"   their drop on W's mean {lost:.3f}; the whole drop of W {sum(dl.values()):.3f} (share {lost / sum(dl.values()):.2f}); of D {lost / (g - w_):.2f}")

print()
pool = set()
for rs in SEC.values():
    for r in rs:
        if r[3] and (r[0], r[1]) not in [(d[1], d[3]) for d in DIFF]:
            pool |= set(re.findall(r"\d+\.\d+", r[0] + " " + r[1]))
txt = open(P("notes/paper13/draft.md"), encoding="utf-8").read().split("## References")[0]
miss = {}
for sect in txt.split("\n## ")[1:]:
    for x in re.findall(r"(?<![\w.])\d+\.\d+(?![\w.]*\d)", sect):
        if x not in pool:
            miss.setdefault(x, sect.split("\n")[0][:22])
print("decimals of draft.md not among the rows computed above (looked at one by one, see the report):")
print("  ", "; ".join(f"{show(k)} [{v}]" for k, v in miss.items()))
print()
for t, j in (("dd", dd), ("split", sp), ("scan", e1[0]), ("kingston", k1[0]), ("repeat", e2[0]), ("arrow", ar), ("phase", ph), ("return", rt), ("size", sz), ("pre", pr), ("pays", ap)):
    opt = json.loads(j.sub)["sampler_options"]
    print(f"options {t}: {len(j.m['pubs'])} circuits x {sorted(set(sum(c.values()) for c in j.c.values()))} shots; {opt}; created {j.raw['metrics']['timestamps']['created'][:19]}Z")
print()
print("rows of numbers.md this code did not compute:")
for k, rs in SEC.items():
    for r in rs:
        if not r[3]:
            print(f"  [{k}] {show(r[0][:110])} | from {show(r[2][:90])}")
n_ = [sum(r[3] for r in rs) for rs in SEC.values()]
print(f"\nrows of numbers.md computed here: {sum(n_)} of {sum(len(x) for x in SEC.values())}")
print(f"same {OK}, different {BAD}")
