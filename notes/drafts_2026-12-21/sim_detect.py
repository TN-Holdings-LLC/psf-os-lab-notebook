"""Pre-check of the detection-night draft with made-up counts (never a result). usage:
    sim_detect.py OUT DEV --scenario default|zero|drift --noise-seed N

Workplace Claude, 2026-12-21; author The Architect. Pass conditions: notes/drafts_2026-12-21/README.md.

This desk's own simple noise model; every number below is invented here, written here, and is not a device number
(no calibration record, no fake backend is read). Each circuit of the job is split into its independent parts (one
edge, or one qubit: no gate joins two parts) and each part is run as a 2- or 1-qubit density matrix:
  - per qubit: T1 drawn from U(60, 250) us, T2 = min(2 T1, U(40, 200) us); amplitude damping and pure dephasing over
    every gate's and delay's length (lengths from the device record's instruction lengths, dt = 4 ns), and over the
    idle time a barrier makes;
  - sx and x: depolarising 3e-4; rz: no time, no error;
  - cz: two-qubit depolarising p_e per edge, log-normal with median 3e-3 and sigma 0.6; 4 % of edges drawn from
    U(0.02, 0.05) instead;
  - readout: P(1 | 0) from U(0.003, 0.03), P(0 | 1) from U(0.01, 0.05); 4 % of qubits with P(0 | 1) from U(0.10, 0.25)
    (so that the clean arm has flags of its own);
  - scenario drift: a random fifth of the qubits get P(1 | 0) and P(0 | 1) raised by U(0.03, 0.12) in the planted
    arm only (the device changing between the arms).
Writes OUT/job/raw_counts.json with FAKE in every header field.
"""
import argparse
import json
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "gpu"))
import split1014 as S  # noqa: E402  (read only)

DT = 4e-9
I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
SX = 0.5 * np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]])
CZ = np.diag([1, 1, 1, -1]).astype(complex)
PAULI = [I2, X, Y, Z]


def rz(phi):
    return np.diag([np.exp(-0.5j * phi), np.exp(0.5j * phi)])


class Model:
    def __init__(self, dev, seed, scenario):
        rng = random.Random(seed)
        self.T1, self.T2, self.e0, self.e1 = {}, {}, {}, {}
        for q in range(dev.num_qubits):
            t1 = rng.uniform(60e-6, 250e-6)
            self.T1[q] = t1
            self.T2[q] = min(2 * t1, rng.uniform(40e-6, 200e-6))
            self.e0[q] = rng.uniform(0.003, 0.03)
            self.e1[q] = rng.uniform(0.10, 0.25) if rng.random() < 0.04 else rng.uniform(0.01, 0.05)
        self.pcz = {}
        for a, b in sorted(tuple(sorted(c)) for c in dev.couplers):
            self.pcz[(a, b)] = rng.uniform(0.02, 0.05) if rng.random() < 0.04 else \
                min(0.2, 3e-3 * math.exp(rng.gauss(0, 0.6)))
        self.drift = {}
        if scenario == "drift":
            for q in rng.sample(range(dev.num_qubits), dev.num_qubits // 5):
                self.drift[q] = (rng.uniform(0.03, 0.12), rng.uniform(0.03, 0.12))

    def readout(self, q, arm):
        d0, d1 = self.drift.get(q, (0.0, 0.0)) if arm == "P" else (0.0, 0.0)
        return min(0.5, self.e0[q] + d0), min(0.5, self.e1[q] + d1)


def apply1(rho, U, k, n):
    full = U if n == 1 else (np.kron(U, I2) if k == 1 else np.kron(I2, U))   # qubit 0 = right factor
    return full @ rho @ full.conj().T


def kraus1(rho, ks, k, n):
    out = np.zeros_like(rho)
    for K in ks:
        out += apply1(rho, K, k, n)
    return out


def relax(rho, k, n, t, T1, T2):
    if t <= 0:
        return rho
    g = 1 - math.exp(-t / T1)
    rho = kraus1(rho, [np.array([[1, 0], [0, math.sqrt(1 - g)]]), np.array([[0, math.sqrt(g)], [0, 0]])], k, n)
    inv_tphi = max(0.0, 1 / T2 - 1 / (2 * T1))
    p = (1 - math.exp(-t * inv_tphi)) / 2      # phase flip with p: off-diagonals times 1 - 2p = exp(-t / Tphi)
    return kraus1(rho, [math.sqrt(1 - p) * I2, math.sqrt(p) * Z], k, n)


def depol1(rho, k, n, p):
    ks = [math.sqrt(1 - 3 * p / 4) * I2] + [math.sqrt(p / 4) * P for P in PAULI[1:]]
    return kraus1(rho, ks, k, n)


def depol2(rho, p):
    out = (1 - p) * rho
    for A in PAULI:
        for B in PAULI:
            M = np.kron(A, B)
            out += (p / 16) * (M @ rho @ M.conj().T)
    return out


def run_part(ops, part, model, dev, arm):
    """Probabilities of the part's measured bits (qubit order = part order), readout flips applied."""
    n = len(part)
    rho = np.zeros((2 ** n, 2 ** n), dtype=complex)
    rho[0, 0] = 1
    du = dev.timing["durations"]
    clock = {q: 0.0 for q in part}
    idx = {q: i for i, q in enumerate(part)}

    def idle_to(qs, t):
        nonlocal rho
        for q in qs:
            if clock[q] < t:
                rho = relax(rho, idx[q], n, t - clock[q], model.T1[q], model.T2[q])
                clock[q] = t

    for nm, qs, op in ops:
        if nm == "barrier":
            mine = [q for q in qs if q in idx]
            idle_to(mine, max(clock[q] for q in mine))
        elif nm == "rz":
            rho = apply1(rho, rz(float(op.params[0])), idx[qs[0]], n)
        elif nm in ("sx", "x"):
            q = qs[0]
            rho = apply1(rho, SX if nm == "sx" else X, idx[q], n)
            rho = depol1(rho, idx[q], n, 3e-4)
            t = int(du[nm][str(q)]) * DT
            rho = relax(rho, idx[q], n, t, model.T1[q], model.T2[q])
            clock[q] += t
        elif nm == "delay":
            q = qs[0]
            t = int(op.duration) * DT
            rho = relax(rho, idx[q], n, t, model.T1[q], model.T2[q])
            clock[q] += t
        elif nm == "cz":
            a, b = qs
            idle_to([a, b], max(clock[a], clock[b]))
            rho = CZ @ rho @ CZ.conj().T
            rho = depol2(rho, model.pcz[tuple(sorted((a, b)))])
            t = S.cz_len(dev, a, b) * DT
            for q in (a, b):
                rho = relax(rho, idx[q], n, t, model.T1[q], model.T2[q])
                clock[q] += t
        elif nm == "measure":
            pass
        else:
            raise SystemExit(f"STOP: gate {nm} not in the model")
    p = np.clip(np.real(np.diag(rho)), 0, None)
    p = p / p.sum()
    # readout flips, qubit by qubit (index bit i = qubit part[i])
    for i, q in enumerate(part):
        e0, e1 = model.readout(q, arm)
        p = p.reshape([2] * n)   # axis 0 = the most significant bit (the part's last qubit)
        ax = n - 1 - i
        p0 = np.take(p, 0, axis=ax)
        p1 = np.take(p, 1, axis=ax)
        p = np.stack([p0 * (1 - e0) + p1 * e1, p0 * e0 + p1 * (1 - e1)], axis=ax).reshape(-1)
    return p


def parts_of(rec):
    if rec["part"] == "scan":
        return [list(e) for e in rec["edges"]]
    return [[q] for q in rec["measured"]]


def main():
    from qiskit import qpy
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("dev")
    ap.add_argument("--scenario", choices=("default", "zero", "drift"), required=True)
    ap.add_argument("--noise-seed", type=int, required=True)
    a = ap.parse_args()
    dev = S.load_dev(a.dev)
    model = Model(dev, a.noise_seed, a.scenario)
    nrng = np.random.default_rng(a.noise_seed + 7)
    man = json.load(open(os.path.join(a.out, "job", "manifest.json")))
    runs = os.path.join(a.out, "runs")
    rows = []
    for i, p in enumerate(man["pubs"]):
        nm = man["cells"][p["cell"]]["name"]
        r = json.load(open(os.path.join(runs, nm + ".json")))
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        meas = r["measured"]
        shots = r["shots"]
        bits = np.zeros((shots, len(meas)), dtype=np.uint8)
        col = {q: j for j, q in enumerate(meas)}
        parts = parts_of(r)
        owner = {q: k for k, pt in enumerate(parts) for q in pt}
        bucket = [[] for _ in parts]
        for x in qc.data:
            qs = [qc.find_bit(b).index for b in x.qubits]
            touched = {}
            for q in qs:
                if q in owner:
                    touched.setdefault(owner[q], []).append(q)
            if len(touched) > 1 and x.operation.name != "barrier":
                raise SystemExit(f"STOP: {x.operation.name} joins two parts in {nm}")
            for k, mine in touched.items():
                bucket[k].append((x.operation.name, mine, x.operation))
        for part, ops in zip(parts, bucket):
            pr = run_part(ops, part, model, dev, r["arm"])
            out = nrng.choice(len(pr), size=shots, p=pr)
            for j, q in enumerate(part):
                bits[:, col[q]] = (out >> j) & 1
        keys = ["".join("1" if b else "0" for b in row[::-1]) for row in bits]
        counts = {}
        for k in keys:
            counts[k] = counts.get(k, 0) + 1
        rows.append(dict(pub=i, counts=counts))
    json.dump(dict(fetched=f"FAKE (sim_detect.py, scenario {a.scenario}, noise seed {a.noise_seed}; made-up counts "
                           f"for a pre-check; never a result)", job_id="FAKE", status="FAKE", rows=rows),
              open(os.path.join(a.out, "job", "raw_counts.json"), "w"))
    print(f"sim_detect: {len(rows)} circuits, scenario {a.scenario}, noise seed {a.noise_seed}; made-up counts written")


if __name__ == "__main__":
    main()
