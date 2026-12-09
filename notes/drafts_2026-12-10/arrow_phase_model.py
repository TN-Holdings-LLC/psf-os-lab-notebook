"""Before the draft's numbers: how D = P_F(all 0) - P_B(all 0) of question 3's mirrors moves when an error-free
rz(phi) is added to every Trotter step (both halves, the same sign), in home's density-matrix model (no device).

Workplace Claude, 2026-12-10; author The Architect. Home's instruction of 2026-12-10, item 3. The model is home's
notes/arrow_night_2026-12-09/model_check_density.py (6-qubit chain, the declared symmetric TFIM step J = h = 0.25,
amplitude damping g per step on every qubit, a device Z turn eps per step on every qubit), with one change: the added
turn phi, applied after every step like eps. With phi = 0 it gives home's printed lines again (checked below). The
model's sizes (g, eps) are not fitted to the night; they show only how D can move with phi.

  python notes/drafts_2026-12-10/arrow_phase_model.py
"""
import numpy as np

n = 6
N = 2 ** n
idx = np.arange(N)
bits = ((idx[:, None] >> np.arange(n)) & 1)
z = 1 - 2 * bits
zz = sum(z[:, q] * z[:, q + 1] for q in range(n - 1))
X = np.array([[0, 1], [1, 0]], complex)
Y = np.array([[0, -1j], [1j, 0]])
I2 = np.eye(2)


def kron_on(op, q):
    m = np.array([[1]], complex)
    for k in reversed(range(n)):
        m = np.kron(m, op if k == q else I2)
    return m


def rot(axis, t):
    return np.cos(t / 2) * I2 - 1j * np.sin(t / 2) * axis


def step_u(sg, ax_phi=0.0):
    ax = np.cos(ax_phi) * X + np.sin(ax_phi) * Y
    R = np.eye(N, dtype=complex)
    for q in range(n):
        R = kron_on(rot(ax, sg * 0.25), q) @ R
    Z = np.diag(np.exp(-1j * sg * 0.5 / 2 * zz))
    return R @ Z @ R


def amp_damp(rho, g):
    if g == 0:
        return rho
    K0 = np.array([[1, 0], [0, np.sqrt(1 - g)]], complex)
    K1 = np.array([[0, np.sqrt(g)], [0, 0]], complex)
    for q in range(n):
        A = kron_on(K0, q)
        B = kron_on(K1, q)
        rho = A @ rho @ A.conj().T + B @ rho @ B.conj().T
    return rho


def run(first, s, g, eps, phi=0.0, ax_phi=0.0):
    rho = np.zeros((N, N), complex)
    rho[0, 0] = 1
    E = np.diag(np.exp(-1j * (eps + phi) / 2 * z.sum(1)))   # rz(eps + phi) on every qubit (global phase aside)
    for sg in (first, -first):
        U = E @ step_u(sg, ax_phi)
        for _ in range(s):
            rho = amp_damp(U @ rho @ U.conj().T, g)
    return rho[0, 0].real


def D(s, g, eps, phi):
    return run(1, s, g, eps, phi) - run(-1, s, g, eps, phi)


def main():
    print("# the home model again (phi = 0): the same lines as notes/arrow_night_2026-12-09/model_check_out.txt")
    for name, g, eps in (("relaxation only", 0.02, 0), ("Z turn only", 0, 0.1), ("relaxation + Z turn", 0.02, 0.1),
                         ("relaxation + Z turn, other sign", 0.02, -0.1)):
        print(f"{name:32s}", " ".join(f"s{s} D={D(s, g, eps, 0.0):+.4f}" for s in (1, 2, 4)))
    phis = [-0.3, -0.2, -0.1, -0.05, 0.0, 0.05, 0.1, 0.2, 0.3]
    print("\n# D against the added phi (relaxation g = 0.02 per step; the device's own turn eps per step)")
    for eps in (0.0, 0.1, -0.1, 0.3):
        for s in (2, 4):
            print(f"eps {eps:+.2f} s{s}: " + "  ".join(f"phi {p:+.2f} D {D(s, 0.02, eps, p):+.4f}" for p in phis))
    print("\n# noise-free (g = 0): D stays 0 for every phi (the circuits' readings agree without relaxation)")
    print("  " + "  ".join(f"phi {p:+.2f} D {D(2, 0.0, 0.0, p):+.1e}" for p in phis))
    print("\n# the return itself, P_F and P_B (g = 0.02, eps = 0, s = 2): the added phi also lowers both returns")
    print("  " + "  ".join(f"phi {p:+.2f} P_F {run(1, 2, 0.02, 0, p):.3f} P_B {run(-1, 2, 0.02, 0, p):.3f}" for p in phis))


if __name__ == "__main__":
    main()
