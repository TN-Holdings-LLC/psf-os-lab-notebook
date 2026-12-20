"""Wall night 2026-12-17 (form B), second hand, on second_hand_common: the exact answers and the word rules.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-17)

Usage:
  python night_wall.py compute <night folder> <out folder>     # does not read the record's answers or scores
  python night_wall.py compare <night folder> <out folder>     # the last step: reads them and compares
"""
import hashlib
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402

N = 12
LEFT = range(6)
JDT = math.pi / 4
DELTA = 1.0
STEPS = (1, 2, 3)


# ---------- exact answers (own state vector on the 12-site chain) ----------

def bond_gate(theta, zz):
    """exp(-i theta (XX+YY)/2) times exp(-i zz ZZ/2) on two qubits, basis |ab> with a the first site."""
    u = np.zeros((4, 4), complex)
    u[0, 0] = u[3, 3] = np.exp(-1j * zz / 2)
    c, s = math.cos(theta), math.sin(theta)
    ph = np.exp(1j * zz / 2)
    u[1, 1] = u[2, 2] = c * ph
    u[1, 2] = u[2, 1] = -1j * s * ph
    return u


def check_bond_gate():
    X = np.array([[0, 1], [1, 0]], complex)
    Y = np.array([[0, -1j], [1j, 0]])
    Z = np.diag([1.0, -1.0]).astype(complex)
    worst = 0.0
    for zz in (0.0, DELTA * JDT):
        H = JDT * (np.kron(X, X) + np.kron(Y, Y)) / 2 + zz * np.kron(Z, Z) / 2
        w, v = np.linalg.eigh(H)
        ref = v @ np.diag(np.exp(-1j * w)) @ v.conj().T
        worst = max(worst, float(np.abs(ref - bond_gate(JDT, zz)).max()))
    return worst


def apply2(psi, u, a, b):
    psi = np.moveaxis(psi, (a, b), (0, 1))
    shp = psi.shape
    psi = (u @ psi.reshape(4, -1)).reshape(shp)
    return np.moveaxis(psi, (0, 1), (a, b))


def exact(kind, t):
    psi = np.zeros([2] * N, complex)
    psi[tuple([0] * 6 + [1] * 6)] = 1.0
    u = bond_gate(JDT, DELTA * JDT if kind == "xxz" else 0.0)
    for _ in range(t):
        for a in list(range(0, N - 1, 2)) + list(range(1, N - 1, 2)):
            psi = apply2(psi, u, a, a + 1)
    p = np.abs(psi) ** 2
    z = []
    for q in range(N):
        pq = np.moveaxis(p, q, 0).reshape(2, -1).sum(axis=1)
        z.append(float(pq[0] - pq[1]))
    m = float(sum((1 - z[q]) / 2 for q in LEFT))
    return z, m


def simulate_compiled(qc):
    """Own state vector of a compiled circuit (rz, sx, x, cz, measure, barrier, delay) on its active qubits."""
    act = sorted({qc.find_bit(q).index for ins in qc.data for q in ins.qubits
                  if ins.operation.name not in ("barrier",)})
    pos = {q: i for i, q in enumerate(act)}
    n = len(act)
    psi = np.zeros([2] * n, complex)
    psi[(0,) * n] = 1.0
    SX = np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]]) / 2
    XG = np.array([[0, 1], [1, 0]], complex)
    CZ = np.diag([1, 1, 1, -1]).astype(complex)
    for ins in qc.data:
        name = ins.operation.name
        qs = [pos[qc.find_bit(q).index] for q in ins.qubits] if name != "barrier" else []
        if name in ("measure", "barrier", "delay"):
            continue
        if name == "cz":
            psi = apply2(psi, CZ, qs[0], qs[1])
            continue
        if name == "rz":
            th = float(ins.operation.params[0])
            g = np.diag([np.exp(-1j * th / 2), np.exp(1j * th / 2)])
        elif name == "sx":
            g = SX
        elif name == "x":
            g = XG
        else:
            raise ValueError(f"gate {name} not handled")
        psi = np.moveaxis(np.tensordot(g, np.moveaxis(psi, qs[0], 0), axes=1), 0, qs[0])
    p = np.abs(psi) ** 2
    z = []
    for q in C.measure_order(qc):
        pq = np.moveaxis(p, pos[q], 0).reshape(2, -1).sum(axis=1)
        z.append(float(pq[0] - pq[1]))
    return z


def device_numbers(counts, measured, chain, shots):
    col = [measured.index(q) for q in chain]
    tot = sum(counts.values())
    ones = np.zeros(N)
    m_vals, m_w = [], []
    for bits, n in counts.items():
        b = [C.bit(bits, c) for c in col]
        ones += n * np.array(b)
        m_vals.append(sum(b[q] for q in LEFT))
        m_w.append(n)
    m_vals, m_w = np.array(m_vals, float), np.array(m_w, float)
    mean = float((m_vals * m_w).sum() / tot)
    var0 = float(((m_vals - mean) ** 2 * m_w).sum() / tot)
    z = [float(1 - 2 * ones[q] / tot) for q in range(N)]
    return dict(shots=int(tot), M=mean, SE=math.sqrt(var0) / math.sqrt(tot),
                SE_ddof1=math.sqrt(var0 * tot / (tot - 1)) / math.sqrt(tot), Z=z)


def compute(night, out_dir):
    out = dict(bond_gate_max_abs_diff_vs_expm=check_bond_gate(), exact={}, device={}, wq1={}, reads={},
               compiled_vs_exact={})
    man, items = C.read_job(night, "wall")
    for it in items:
        name, run, qc = it["name"], it["run"], it["qc"]
        kind, t = run["chain_kind"], run["steps"]
        assert run["chain"] == list(range(84, 96)), run["chain"]
        assert abs(run["jdt"] - JDT) < 1e-12 and run["delta"] == (DELTA if kind == "xxz" else 0.0)
        assert it["bit_order_ok"], "bit order differs from runs' measured"
        ez, em = exact(kind, t)
        out["exact"][name] = dict(kind=kind, t=t, M=em, Z=ez)
        d = device_numbers(it["counts"], run["measured"], run["chain"], man["shots"])
        out["device"][name] = d
        cz = simulate_compiled(qc)
        out["compiled_vs_exact"][name] = max(abs(a - b) for a, b in zip(cz, ez))
        ex2 = float(np.mean(np.square(ez)))
        mse = float(np.mean(np.square(np.array(d["Z"]) - np.array(ez))))
        out["reads"][name] = dict(mse=mse, half_exact_mean_square=ex2 / 2, word="READS" if mse <= ex2 / 2 else "DOES NOT READ")
    for t in STEPS:
        a, b = out["device"][f"wall_xx_t{t}"], out["device"][f"wall_xxz_t{t}"]
        d = a["M"] - b["M"]
        se = math.sqrt(a["SE"] ** 2 + b["SE"] ** 2)
        word = (f"CHAINS DIFFER ({'+' if d > 0 else '-'})" if abs(d) > 2 * se else "NO DIFFERENCE SEEN")
        out["wq1"][f"t{t}"] = dict(d=d, SE=se, d_over_SE=d / se, word=word,
                                   exact_d=out["exact"][f"wall_xx_t{t}"]["M"] - out["exact"][f"wall_xxz_t{t}"]["M"])
    share = C.readout_shares(night)
    out["readout"] = dict(
        chain={q: share[str(q)] for q in range(84, 96)},
        below_0_9=sorted((int(q), v) for q, v in share.items() if min(v.values()) < 0.9),
        qubits=len(share))
    out["readout_all"] = share
    out["queues"] = {f: C.load(os.path.join(night, f, "queue.json")) for f in ("fetch_in", "fetch_in_main")}

    lines = [f"bond gate vs dense expm: max |diff| {out['bond_gate_max_abs_diff_vs_expm']:.1e}",
             "circuit        exact M   device M   SE       READS (mse / half exact)   compiled vs exact max|dZ|"]
    for name in out["exact"]:
        e, d, r = out["exact"][name], out["device"][name], out["reads"][name]
        lines.append(f"{name:14s} {e['M']:.4f}    {d['M']:.4f}     {d['SE']:.4f}   {r['word']} ({r['mse']:.4f} / {r['half_exact_mean_square']:.4f})"
                     f"   {out['compiled_vs_exact'][name]:.1e}")
    lines.append("WQ-1")
    for t, w in out["wq1"].items():
        lines.append(f"  {t}: d {w['d']:+.4f}  SE {w['SE']:.4f}  d/SE {w['d_over_SE']:+.2f}  {w['word']}   exact d {w['exact_d']:+.4f}")
    lines.append(f"readout (beside): {out['readout']['qubits']} qubits; chain 84..95:")
    for q, v in out["readout"]["chain"].items():
        lines.append(f"  {q}: P(0|0) {v['p0_given_0']:.4f}  P(1|1) {v['p1_given_1']:.4f}")
    lines.append("below 0.9: " + ", ".join(f"{q} ({min(v.values()):.3f})" for q, v in out["readout"]["below_0_9"]))
    for f, qv in out["queues"].items():
        lines.append(f"{f}: pending {qv['pending']} not_visible {qv.get('not_visible')}")
    print(C.write_out(out_dir, ("wall_second_hand.json", "wall_second_hand_out.txt"), out, lines))


def compare(night, out_dir):
    mine = C.load(os.path.join(out_dir, "wall_second_hand.json"))
    ans = C.load(os.path.join(night, "wall/answers.json"))
    score = C.load(os.path.join(night, "wall/score.json"))
    sx = C.load(os.path.join(night, "wall/score_exact.json"))
    ro = C.load(os.path.join(night, "pre/readout.json"))
    beside = open(os.path.join(night, "beside_readout.txt")).read().splitlines()
    cmp = C.Compare()
    for name, e in mine["exact"].items():
        cmp.note("exact Z vs answers.json", 0, max(abs(a - b) for a, b in zip(e["Z"], ans[name]["z"])))
        cmp.note("exact M vs answers.json", e["M"], ans[name]["M"])
    for row in score:
        t = row["steps"]
        w = mine["wq1"][f"t{t}"]
        cmp.note("WQ-1 d", w["d"], row["d"])
        cmp.note("WQ-1 SE", w["SE"], row["se"])
        cmp.note("WQ-1 exact d", w["exact_d"], row["d_exact"])
        cmp.word(f"t{t}", w["word"], row["word"] + (f" ({row['sign']})" if row["word"] == "CHAINS DIFFER" else ""))
        for kind in ("xx", "xxz"):
            name = f"wall_{kind}_t{t}"
            c, d, r = row["chains"][kind], mine["device"][name], mine["reads"][name]
            cmp.note("device M", d["M"], c["M"])
            cmp.note("device SE", d["SE"], c["se"])
            cmp.note("exact M vs score.json", mine["exact"][name]["M"], c["M_exact"])
            cmp.note("READS mse", r["mse"], c["mse"])
            cmp.note("READS exact mean square", 2 * r["half_exact_mean_square"], c["mean_square"])
            cmp.word(f"{name} READS", r["word"], "READS" if c["reads"] else "DOES NOT READ")
    for row in sx["rows"]:
        w = mine["wq1"][f"t{row['steps']}"]
        cmp.note("score_exact d", w["d"], row["d"])
        cmp.note("score_exact SE", w["SE"], row["se"])
        cmp.word(f"score_exact t{row['steps']}", w["word"].split(" (")[0], row["word"])
    rq = ro["qubits"]
    assert set(rq) == set(mine["readout_all"]), "readout qubit sets differ"
    for q, v in mine["readout_all"].items():
        cmp.note("readout P(0|0)", v["p0_given_0"], rq[q]["p0_given_0"])
        cmp.note("readout P(1|1)", v["p1_given_1"], rq[q]["p1_given_1"])
    rec_below = C.below(rq, ro.get("below", 0.9))
    my_below = [q for q, _ in mine["readout"]["below_0_9"]]
    for line in beside[1:]:
        q, a, b = line.replace(":", "").split()
        v = mine["readout"]["chain"][q]
        cmp.note("beside_readout.txt (3 decimals)", round(v["p0_given_0"], 3), float(a))
        cmp.note("beside_readout.txt (3 decimals)", round(v["p1_given_1"], 3), float(b))
    sha = hashlib.sha256(open(os.path.join(night, "wall/answers.json"), "rb").read()).hexdigest()
    res = dict(max_abs_diff=cmp.diff, words=cmp.words,
               below_0_9=dict(mine=my_below, record=rec_below, same=my_below == rec_below),
               answers_sha256=sha, answers_sha256_expected_prefix="4b3bdf1d", sha_ok=sha.startswith("4b3bdf1d"))
    lines = cmp.lines(22, 22)
    lines += [f"below 0.9: mine {my_below} record {rec_below} {'same' if res['below_0_9']['same'] else 'DIFFERENT'}",
              f"answers.json sha256 {sha} ({'starts 4b3bdf1d' if res['sha_ok'] else 'NOT 4b3bdf1d'})"]
    print(C.write_out(out_dir, ("compare_with_record.json", "compare_with_record.txt"), res, lines))


if __name__ == "__main__":
    {"compute": compute, "compare": compare}[sys.argv[1]](sys.argv[2], sys.argv[3])
