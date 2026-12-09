"""VS その37 item 3: home's model shape (6 qubits, density matrix) written again, with an added rz(phi) after every
step on top of the device turn eps.  python vs_phase_model.py
Step: rx(sg 0.25) on all, ZZ phase exp(-i sg 0.5 / 2 sum z_q z_q+1), rx(sg 0.25) on all; then the Z turn
exp(-i (eps + phi) / 2 sum z) (same sign in both halves); then amplitude damping g on every qubit. F: s steps with
sg = +1 then s with sg = -1; B: the other order. D = P_F(all 0) - P_B(all 0). Kraus maps applied per qubit on the
density matrix reshaped to 2n axes (not the full 2^n x 2^n Kraus matrices)."""
import numpy as np
n = 6; N = 2 ** n
idx = np.arange(N); z = 1 - 2 * ((idx[:, None] >> np.arange(n)) & 1)
zz = sum(z[:, q] * z[:, q + 1] for q in range(n - 1))

def one_q(rho, ops, q):
    """sum_k K rho K^dagger with K acting on qubit q"""
    r = rho.reshape([2] * (2 * n)); ax_r = n - 1 - q; ax_c = 2 * n - 1 - q; out = 0
    for K in ops:
        t = np.moveaxis(np.tensordot(K, r, axes=([1], [ax_r])), 0, ax_r)
        t = np.moveaxis(np.tensordot(K.conj(), t, axes=([1], [ax_c])), 0, ax_c)
        out = out + t
    return out.reshape(N, N)

def rx(t):
    return np.array([[np.cos(t / 2), -1j * np.sin(t / 2)], [-1j * np.sin(t / 2), np.cos(t / 2)]])

def diag(rho, v):
    return v[:, None] * rho * v.conj()[None, :]

def run(first, s, g, eps, phi):
    rho = np.zeros((N, N), complex); rho[0, 0] = 1
    turn = np.exp(-1j * (eps + phi) / 2 * z.sum(1))
    K = [np.array([[1, 0], [0, np.sqrt(1 - g)]], complex), np.array([[0, np.sqrt(g)], [0, 0]], complex)]
    for sg in (first, -first):
        for _ in range(s):
            for q in range(n): rho = one_q(rho, [rx(sg * 0.25)], q)
            rho = diag(rho, np.exp(-1j * sg * 0.5 / 2 * zz))
            for q in range(n): rho = one_q(rho, [rx(sg * 0.25)], q)
            rho = diag(rho, turn)
            if g:
                for q in range(n): rho = one_q(rho, K, q)
    return rho[0, 0].real

D = lambda s, g, eps, phi: run(1, s, g, eps, phi) - run(-1, s, g, eps, phi)
print("home's lines again (phi = 0), s 1 / 2 / 4:")
for name, g, eps in (("relaxation only", 0.02, 0), ("Z turn only", 0, 0.1), ("relaxation + Z turn", 0.02, 0.1),
                     ("relaxation + Z turn, other sign", 0.02, -0.1)):
    print(f"  {name:32s} " + " ".join(f"s{s} D={D(s, g, eps, 0):+.3f}" for s in (1, 2, 4)))
print("g 0.02, eps +0.1, s 2:")
for phi in (-0.2, -0.1, 0.0):
    print(f"  phi {phi:+.1f}: D {D(2, 0.02, 0.1, phi):+.3f}  (x1000: {1000 * D(2, 0.02, 0.1, phi):+.2f})")
print("odd about phi = -eps? D(-eps + x) + D(-eps - x), g 0.02, eps +0.1, s 2:")
for x in (0.05, 0.1, 0.2, 0.3):
    a, b = D(2, 0.02, 0.1, -0.1 + x), D(2, 0.02, 0.1, -0.1 - x)
    print(f"  x {x:.2f}: D(-eps+x) {1000*a:+.3f}e-3, D(-eps-x) {1000*b:+.3f}e-3, sum {a + b:.1e}")
print("noise-free (g 0), eps +0.1, s 2: " + ", ".join(f"phi {p:+.1f} D {D(2, 0, 0.1, p):.1e}" for p in (-0.2, -0.1, 0.0)))
