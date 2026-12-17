"""Wall night 2026-12-17 (form B), second hand: exact answers, device numbers and the small readout job.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-17)

Written from the declaration (prereg/wall_night_2026-12-17b.md) and the instruction only; it does not import
gpu/wall_night.py, gpu/readout_pre.py, gpu/hyp_common.py, psf-os or psf-verify. qiskit is used only to read the
QPY files (to check the bit order and to simulate the compiled circuits as an extra check).
It does not read answers.json, score.json, score_exact.json, score.txt, readout.json or beside_readout.txt.

Usage: python wall_second_hand.py <night folder> <out folder>
"""
import json
import math
import os
import sys

import numpy as np

NIGHT, OUT = sys.argv[1], sys.argv[2]
N = 12
LEFT = range(6)
JDT = math.pi / 4
DELTA = 1.0
STEPS = (1, 2, 3)
KINDS = ("xx", "xxz")


# ---------- 1. exact answers (own state vector on the 12-site chain) ----------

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
    """Compare bond_gate with a dense matrix exponential (eigendecomposition)."""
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


# ---------- extra: simulate the compiled circuits on their 12 active qubits ----------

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
    meas = {qc.find_bit(i.clbits[0]).index: qc.find_bit(i.qubits[0]).index
            for i in qc.data if i.operation.name == "measure"}
    p = np.abs(psi) ** 2
    z = []
    for c in sorted(meas):
        pq = np.moveaxis(p, pos[meas[c]], 0).reshape(2, -1).sum(axis=1)
        z.append(float(pq[0] - pq[1]))
    return z


# ---------- 2. device numbers from raw_counts ----------

def load(path):
    with open(path) as f:
        return json.load(f)


def device_numbers(counts, measured, chain, shots):
    """counts: bitstring (rightmost = clbit 0 = measured[0]) -> n. Positions follow `chain`."""
    col = [measured.index(q) for q in chain]           # clbit of each chain position
    tot = sum(counts.values())
    ones = np.zeros(N)
    m_vals, m_w = [], []
    for bits, n in counts.items():
        b = [int(bits[-1 - c]) for c in col]
        ones += n * np.array(b)
        m_vals.append(sum(b[q] for q in LEFT))
        m_w.append(n)
    m_vals, m_w = np.array(m_vals, float), np.array(m_w, float)
    mean = float((m_vals * m_w).sum() / tot)
    var0 = float(((m_vals - mean) ** 2 * m_w).sum() / tot)
    z = [float(1 - 2 * ones[q] / tot) for q in range(N)]
    return dict(shots=int(tot), M=mean, SE=math.sqrt(var0) / math.sqrt(tot),
                SE_ddof1=math.sqrt(var0 * tot / (tot - 1)) / math.sqrt(tot), Z=z)


def main():
    os.makedirs(OUT, exist_ok=True)
    from qiskit import qpy
    out = dict(bond_gate_max_abs_diff_vs_expm=check_bond_gate(), exact={}, device={}, wq1={}, reads={},
               compiled_vs_exact={})

    man = load(os.path.join(NIGHT, "wall/job/manifest.json"))
    raw = load(os.path.join(NIGHT, "wall/job/raw_counts.json"))
    cells = {c["cell"]: c["name"] for c in man["cells"]}
    rows = {r["pub"]: r["counts"] for r in raw["rows"]}
    with open(os.path.join(NIGHT, "wall/job/circuits.qpy"), "rb") as f:
        job_circs = qpy.load(f)
    for pub, pc in enumerate(man["pubs"]):
        name = cells[pc["cell"]]
        run = load(os.path.join(NIGHT, "wall/runs", f"{name}.json"))
        kind, t = run["chain_kind"], run["steps"]
        assert run["chain"] == list(range(84, 96)), run["chain"]
        assert abs(run["jdt"] - JDT) < 1e-12 and run["delta"] == (DELTA if kind == "xxz" else 0.0)
        qc = job_circs[pub]
        meas = {qc.find_bit(i.clbits[0]).index: qc.find_bit(i.qubits[0]).index
                for i in qc.data if i.operation.name == "measure"}
        assert [meas[c] for c in sorted(meas)] == run["measured"], "bit order differs from runs' measured"
        ez, em = exact(kind, t)
        out["exact"][name] = dict(kind=kind, t=t, M=em, Z=ez)
        d = device_numbers(rows[pub], run["measured"], run["chain"], man["shots"])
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

    # ---------- 3. the small readout job (beside only) ----------
    pman = load(os.path.join(NIGHT, "pre/job/manifest.json"))
    praw = load(os.path.join(NIGHT, "pre/job/raw_counts.json"))
    pcells = {c["cell"]: c["name"] for c in pman["cells"]}
    prow = {r["pub"]: r["counts"] for r in praw["rows"]}
    share = {}
    for pub, pc in enumerate(pman["pubs"]):
        name = pcells[pc["cell"]]
        run = load(os.path.join(NIGHT, "pre/runs", f"{name}.json"))
        want = 0 if run["role"] == "readout0" else 1
        meas = run["measured"]
        tot = sum(prow[pub].values())
        hit = np.zeros(len(meas))
        for bits, n in prow[pub].items():
            L = len(bits)
            hit += n * np.array([int(bits[L - 1 - j]) == want for j in range(len(meas))])
        for j, q in enumerate(meas):
            share.setdefault(str(q), {})[f"p{want}_given_{want}"] = float(hit[j] / tot)
    out["readout"] = dict(
        chain={q: share[str(q)] for q in range(84, 96)},
        below_0_9=sorted((int(q), v) for q, v in share.items() if min(v.values()) < 0.9),
        qubits=len(share))
    out["readout_all"] = share

    # ---------- 4. the fetch (look only) ----------
    out["queues"] = {f: load(os.path.join(NIGHT, f, "queue.json")) for f in ("fetch_in", "fetch_in_main")}

    with open(os.path.join(OUT, "wall_second_hand.json"), "w") as f:
        json.dump(out, f, indent=1)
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
    txt = "\n".join(lines)
    with open(os.path.join(OUT, "wall_second_hand_out.txt"), "w") as f:
        f.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
