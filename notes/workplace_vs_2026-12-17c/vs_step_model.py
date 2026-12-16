"""Second hand: explanation (i) of the draft, 6 qubits, density matrix as a 2^12 array, own code. Per Trotter step: the
step, then the same Z turn eps on every qubit, then amplitude damping g on every qubit (g 0.02, eps 0.1)."""
import numpy as np
n = 6


def act(t, m, q):
    return np.moveaxis(np.tensordot(m, t, axes=(1, q)), 0, q)


def both(r, m, q):
    return act(act(r, m, q), m.conj(), n + q)


def p0(sign, s, g, eps):
    r = np.zeros((2,) * (2 * n), complex)
    r[(0,) * (2 * n)] = 1
    z = np.array([1, -1])
    sh = lambda k: z.reshape([2 if i == k else 1 for i in range(2 * n)])
    zz = sum(sh(k) * sh(k + 1) - sh(n + k) * sh(n + k + 1) for k in range(n - 1))
    z1 = sum(sh(k) - sh(n + k) for k in range(n))
    K = [np.diag([1, np.sqrt(1 - g)]), np.array([[0, np.sqrt(g)], [0, 0]])]
    for sg in (sign, -sign):
        a = sg * .125
        rx = np.array([[np.cos(a), -1j * np.sin(a)], [-1j * np.sin(a), np.cos(a)]])
        for _ in range(s):
            for q in range(n):
                r = both(r, rx, q)
            r = r * np.exp(-1j * sg * .25 * zz)
            for q in range(n):
                r = both(r, rx, q)
            r = r * np.exp(-.5j * eps * z1)
            for q in range(n):
                r = sum(both(r, k, q) for k in K)
    return r[(0,) * (2 * n)].real


for name, g, e in (("relaxation only", .02, 0), ("Z turn only", 0, .1), ("both", .02, .1), ("both, the turn reversed", .02, -.1)):
    print(f"{name:26s}" + "  ".join(f"s{s} D {(p0(1, s, g, e) - p0(-1, s, g, e)) * 1e3:+.1f}e-3" for s in (1, 2, 4)))
