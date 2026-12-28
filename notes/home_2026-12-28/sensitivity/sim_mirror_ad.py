"""Why the mirror reads low: a noisy simulation of the batch pattern with the noise split by kind (exploratory, not declared).

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-28)
This copy (vs_sensitivity/sim_mirror_ad.py) of vs_sim_mirror/sim_mirror.py adds one noise kind, AD (amplitude damping
with probability gamma on each qubit of a CZ, after it), and --ps to choose p (or gamma); nothing else is changed.
Instruction: 00_今やること/home_1228/VSクロードへの指示_鏡が厳しく出る理由をシミュレーターで確かめる_2026-12-28.md.
Predictions fixed before running (not changed after): P1 phase errors only (Z): mirror q / A q < 0.98; P2 flip errors
only (X, Y): mirror q / A q >= 0.98; P3 under all three noises: twin q / A q in [0.98, 1.02].

Circuits (logical, no layout, N qubits in a line), built with the notebook's tools for building only:
  user   gpu/ff_xx.circuit(N, steps, theta): Neel start, brickwork of exp(-i theta (XX+YY)/2) as cz/rz/sx/x.
  floor  psf_verify.build.floor.floor_of(user): the record's floor (non-diagonal one-qubit gates removed; CZ and RZ kept;
         ideal <Z> = +1). The instruction's "theta = 0" would start and stay in the Neel state (ideal +-1), which the
         record's formula sqrt(max(0, floor) max(0, mirror)) cannot use, so the record's floor is used; said in the report.
  mirror the user circuit, a barrier, its inverse (as gpu/hub_build._mirror_from_compiled); ideal <Z> = +1.
  twin   psf_verify.build.twin.twin(user) (every RZ rounded to a multiple of pi/2); answer by its z_exact (stabilizer).
Noise (Aer NoiseModel, after every CZ, on both of its qubits; no readout error):
  Z   each qubit: Z with probability p;  XY  each qubit: X with p/2, Y with p/2;  dep  two-qubit depolarizing p.
Numbers, as in the records: A r = sum z e / sum e^2 (e = ff_xx.z_exact); twin r = the same with the twin's exact
answer; mirror s = mean over qubits of sqrt(max(0, floor) max(0, mirror)). Fit ln(value) = ln f + steps ln q over
steps 4, 8, 12 (least squares).
Usage: python sim_mirror.py <notebook clone> <out json> [--n 12,14] [--shots 20000] [--device GPU] [--noises Z,XY,dep] [--method statevector|density_matrix]
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

THETA = math.pi / 4
STEPS = (4, 8, 12)
PS = (0.005, 0.01, 0.02)
NOISES = ("Z", "XY", "dep")


def noise_model(kind, p):
    from qiskit_aer.noise import NoiseModel, pauli_error, depolarizing_error
    if kind == "Z":
        one = pauli_error([("Z", p), ("I", 1 - p)])
        err = one.tensor(one)
    elif kind == "XY":
        one = pauli_error([("X", p / 2), ("Y", p / 2), ("I", 1 - p)])
        err = one.tensor(one)
    elif kind == "AD":
        from qiskit_aer.noise import amplitude_damping_error
        one = amplitude_damping_error(p)
        err = one.tensor(one)
    else:
        err = depolarizing_error(p, 2)
    nm = NoiseModel(basis_gates=["cz", "rz", "sx", "sxdg", "x", "measure", "barrier"])
    nm.add_all_qubit_quantum_error(err, ["cz"])
    return nm


def circuits(F, N, steps):
    from qiskit import QuantumCircuit
    from psf_verify.build.floor import floor_of
    from psf_verify.build.twin import twin, z_exact, check_same_schedule
    u = F.circuit(N, steps, THETA, measure=False)
    tw = twin(u)
    assert check_same_schedule(u, tw)
    mir = QuantumCircuit(N)
    mir.compose(u, inplace=True)
    mir.barrier()
    mir.compose(u.inverse(), inplace=True)
    out = dict(user=u, floor=floor_of(u), mirror=mir, twin=tw)
    for c in out.values():
        c.measure_all()
    exact = dict(user=[float(x) for x in F.z_exact(N, steps, THETA)], twin=[float(x) for x in z_exact(tw, list(range(N)))])
    cz = {k: c.count_ops().get("cz", 0) for k, c in out.items()}
    return out, exact, cz


def zs(counts, N):
    n = sum(counts.values())
    z = np.zeros(N)
    for b, c in counts.items():
        b = b.replace(" ", "")
        for q in range(N):
            if b[-1 - q] == "1":
                z[q] += c
    return [float(1 - 2 * v / n) for v in z]


METHOD = "statevector"


def gpu_opts(device):
    """statevector on GPU: run the shots as a batch (one noisy trajectory per shot, many shots at once; 33x faster at
    N 12 on the home GPU). density_matrix: the noisy state is exact and the shots are drawn from its distribution, which
    is the same distribution of counts as the trajectories (used for N 14: the trajectories took about 2 h at home)."""
    if METHOD == "density_matrix":
        return {}
    return dict(batched_shots_gpu=True) if device == "GPU" else {}


def fit(vals):
    x = np.array(STEPS, float)
    y = np.log(np.array([vals[str(s)] for s in STEPS]))
    slope, icpt = np.polyfit(x, y, 1)
    return dict(f=float(math.exp(icpt)), q=float(math.exp(slope)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nb")
    ap.add_argument("out")
    ap.add_argument("--n", default="12,14")
    ap.add_argument("--shots", type=int, default=20000)
    ap.add_argument("--device", default="GPU")
    ap.add_argument("--ps", default=",".join(str(x) for x in PS), help="the error probabilities (gamma for AD)")
    ap.add_argument("--method", default="statevector", choices=["statevector", "density_matrix"])
    ap.add_argument("--noises", default=",".join(NOISES), help="a subset, to run the noises as parallel processes")
    ap.add_argument("--only", default=None, help="timing probe: N,steps,noise,p (one mirror run)")
    a = ap.parse_args()
    global METHOD
    METHOD = a.method
    sys.path.insert(0, os.path.join(a.nb, "gpu"))
    import ff_xx as F
    from qiskit_aer import AerSimulator
    if a.only:
        N, s, kind, p = a.only.split(",")
        cs, _, cz = circuits(F, int(N), int(s))
        sim = AerSimulator(method=METHOD, device=a.device, noise_model=noise_model(kind, float(p)), seed_simulator=1, **gpu_opts(a.device))
        t = time.time()
        sim.run(cs["mirror"], shots=a.shots).result().get_counts()
        print(f"probe N {N} steps {s} {kind} p {p}: mirror CZ {cz['mirror']}, {a.shots} shots, {time.time() - t:.1f} s")
        return
    res = dict(theta=THETA, steps=list(STEPS), ps=[float(x) for x in a.ps.split(",")], noises=a.noises.split(","), shots=a.shots, device=a.device, method=METHOD, runs={})
    t0 = time.time()
    seed = 20261228
    for N in map(int, a.n.split(",")):
        built = {s: circuits(F, N, s) for s in STEPS}
        for kind in a.noises.split(","):
            for p in map(float, a.ps.split(",")):
                sim = AerSimulator(method=METHOD, device=a.device, noise_model=noise_model(kind, p), **gpu_opts(a.device))
                key = f"N{N} {kind} p{p}"
                rec = dict(N=N, noise=kind, p=p, by_steps={})
                for s in STEPS:
                    cs, ex, cz = built[s]
                    z = {}
                    for role in ("user", "floor", "mirror", "twin"):
                        seed += 1
                        z[role] = zs(sim.run(cs[role], shots=a.shots, seed_simulator=seed).result().get_counts(), N)
                    e, et = ex["user"], ex["twin"]
                    rA = sum(x * y for x, y in zip(z["user"], e)) / sum(y * y for y in e)
                    rT = sum(x * y for x, y in zip(z["twin"], et)) / sum(y * y for y in et)
                    sM = float(np.mean([math.sqrt(max(0.0, f) * max(0.0, m)) for f, m in zip(z["floor"], z["mirror"])]))
                    rec["by_steps"][str(s)] = dict(z=z, exact_user=e, exact_twin=et, cz=cz, A_r=rA, twin_r=rT, mirror_s=sM,
                                                   floor_mean=float(np.mean(z["floor"])), mirror_mean=float(np.mean(z["mirror"])))
                fits = {}
                for name, k in (("A", "A_r"), ("twin", "twin_r"), ("mirror", "mirror_s")):
                    fits[name] = fit({s: v[k] for s, v in rec["by_steps"].items()})
                rec["fit"] = fits
                rec["mirror_q_over_A_q"] = fits["mirror"]["q"] / fits["A"]["q"]
                rec["twin_q_over_A_q"] = fits["twin"]["q"] / fits["A"]["q"]
                res["runs"][key] = rec
                print(f"{key}: A f {fits['A']['f']:.3f} q {fits['A']['q']:.4f} | twin f {fits['twin']['f']:.3f} q {fits['twin']['q']:.4f}"
                      f" | mirror f {fits['mirror']['f']:.3f} q {fits['mirror']['q']:.4f} | mirror/A {rec['mirror_q_over_A_q']:.4f}"
                      f" twin/A {rec['twin_q_over_A_q']:.4f}  ({time.time() - t0:.0f} s)", flush=True)
    res["seconds"] = time.time() - t0
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
