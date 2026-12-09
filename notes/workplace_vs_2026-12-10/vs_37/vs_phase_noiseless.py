"""VS その37 item 1: noise-free return of the phase mirror on a 12-qubit line, numpy only (no gpu/arrow_phase.py).
  python vs_phase_noiseless.py
Gates (qiskit's conventions): rx(t) = exp(-i t X / 2), rzz(t) = exp(-i t ZZ / 2), rz(p) = exp(-i p Z / 2).
Step S(p): rx(0.25) on all, rzz(0.5) on each neighbour pair (0-1, 1-2, ...), rx(0.25) on all, rz(p) on all.
Inverse-type step S'(p): rx(-0.25) on all, rzz(-0.5) on the pairs in reverse order, rx(-0.25) on all, rz(p) on all
(rz keeps its sign). F = S S S' S' (applied left to right), B = S' S' S S. P = |<0...0|psi>|^2."""
import numpy as np
n = 12; N = 2 ** n
idx = np.arange(N); z = 1 - 2 * ((idx[:, None] >> np.arange(n)) & 1)    # z[:, q] = +-1 of qubit q

def rx_all(psi, t):
    c, s = np.cos(t / 2), -1j * np.sin(t / 2)
    psi = psi.reshape([2] * n)
    for q in range(n):
        ax = n - 1 - q
        a = np.take(psi, 0, axis=ax); b = np.take(psi, 1, axis=ax)
        psi = np.stack([c * a + s * b, s * a + c * b], axis=ax)
    return psi.reshape(N)

def rzz_pair(psi, t, q):
    return psi * np.exp(-1j * t / 2 * z[:, q] * z[:, q + 1])

def rz_all(psi, p):
    return psi * np.exp(-1j * p / 2 * z.sum(1))

def step(psi, p, inverse):
    t = -0.25 if inverse else 0.25; tz = -0.5 if inverse else 0.5
    psi = rx_all(psi, t)
    pairs = list(range(n - 1))
    for q in (pairs[::-1] if inverse else pairs):
        psi = rzz_pair(psi, tz, q)
    psi = rx_all(psi, t)
    return rz_all(psi, p)

def mirror(order, p):
    psi = np.zeros(N, complex); psi[0] = 1
    for inv in order:
        psi = step(psi, p, inv)
    return abs(psi[0]) ** 2

worst = 0
for p in (0, 0.05, -0.05, 0.1, -0.1, 0.2, -0.2):
    pf = mirror((False, False, True, True), p); pb = mirror((True, True, False, False), p)
    worst = max(worst, abs(pf - pb))
    print(f"phi {p:+.2f}: P_F {pf:.6f}  P_B {pb:.6f}  |P_F - P_B| {abs(pf - pb):.1e}  (3 places {pf:.3f})")
print(f"largest |P_F - P_B| {worst:.1e}")
