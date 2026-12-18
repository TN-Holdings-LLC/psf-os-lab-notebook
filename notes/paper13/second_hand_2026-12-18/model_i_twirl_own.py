# Second hand (home VS), paper 13, item 10: explanation (i) put through the twirl, own code.
# Author: The Architect <love.os.architect@proton.me>
#
# Model (i) as the paper states it: 6-qubit chain, density matrix, the declared symmetric TFIM step
# (rx(0.25) on every qubit, exp(-i 0.25 sum ZZ), rx(0.25) again; the backward step has the opposite sign),
# after every step a fixed Z turn exp(-i eps/2 sum Z) and amplitude damping g on every qubit.
# F = s forward steps then s backward steps, B = the opposite order; P = probability of all 0; D = P_F - P_B.
#
# The ZZ part is written here with explicit CZ: exp(-i a Z_q Z_r) = CX(q,r) RZ_r(2a) CX(q,r), CX = H_r CZ H_r.
# Twirl: before every CZ a random Pauli pair (P_q, P_r), after it the image CZ (P_q P_r) CZ (Pauli conjugation
# through CZ, computed here from matrices, not from a table). Errors stay after the step, as in (i).
# A check that the Paulis act: the same draw with the image left out.
import json, sys
import numpy as np

N_Q = 6
DIM = 2 ** N_Q
I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1.0, -1.0]).astype(complex)
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
PAULI = [I2, X, Y, Z]


def on(ops):
    """Kron of single-qubit ops given as {qubit: op}; qubit 0 is the least significant bit."""
    m = np.array([[1]], dtype=complex)
    for q in range(N_Q - 1, -1, -1):
        m = np.kron(m, ops.get(q, I2))
    return m


def cz(q, r):
    d = np.ones(DIM, dtype=complex)
    for i in range(DIM):
        if (i >> q) & 1 and (i >> r) & 1:
            d[i] = -1
    return np.diag(d)


def rx(t):
    return np.cos(t / 2) * I2 - 1j * np.sin(t / 2) * X


def rz(t):
    return np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])


BONDS = [(q, q + 1) for q in range(N_Q - 1)]
CZ = {b: cz(*b) for b in BONDS}


def zz_direct(a):
    """exp(-i a sum_bonds Z Z), diagonal, for the check that the CZ form is right."""
    d = np.zeros(DIM)
    for i in range(DIM):
        z = [1 - 2 * ((i >> q) & 1) for q in range(N_Q)]
        d[i] = sum(z[q] * z[r] for q, r in BONDS)
    return np.diag(np.exp(-1j * a * d))


def cz_twirled(b, pair, keep_image=True):
    """CZ on bond b with Pauli pair before and its image after (or no image)."""
    q, r = b
    p = on({q: PAULI[pair[0]], r: PAULI[pair[1]]})
    img = CZ[b] @ p @ CZ[b].conj().T
    return (img if keep_image else np.eye(DIM)) @ CZ[b] @ p


def zz_via_cz(a, pairs=None, keep_image=True):
    """exp(-i a sum ZZ) built from 2 CZ per bond; pairs: list of 2*len(BONDS) Pauli pairs or None."""
    u = np.eye(DIM, dtype=complex)
    k = 0
    for b in BONDS:
        q, r = b
        hr = on({r: H})
        for half in range(2):
            c = CZ[b] if pairs is None else cz_twirled(b, pairs[k], keep_image)
            k += 1
            u = hr @ c @ hr @ u          # CX(q, r)
            if half == 0:
                u = on({r: rz(2 * a)}) @ u
    return u


def step(sign, pairs=None, keep_image=True):
    rxa = on({q: rx(sign * 0.25) for q in range(N_Q)})
    return rxa @ zz_via_cz(sign * 0.25, pairs, keep_image) @ rxa


def damp(rho, g):
    if g == 0:
        return rho
    k0 = np.array([[1, 0], [0, np.sqrt(1 - g)]], dtype=complex)
    k1 = np.array([[0, np.sqrt(g)], [0, 0]], dtype=complex)
    for q in range(N_Q):
        a, b = on({q: k0}), on({q: k1})
        rho = a @ rho @ a.conj().T + b @ rho @ b.conj().T
    return rho


def p_return(first, s, g, eps, draws=None, keep_image=True):
    """draws: list of 2*s pair-lists (one per step, in time order) or None for plain."""
    zsum = np.array([sum(1 - 2 * ((i >> q) & 1) for q in range(N_Q)) for i in range(DIM)])
    e = np.diag(np.exp(-1j * eps / 2 * zsum))
    rho = np.zeros((DIM, DIM), dtype=complex)
    rho[0, 0] = 1
    t = 0
    for sign in (first, -first):
        for _ in range(s):
            u = e @ step(sign, None if draws is None else draws[t], keep_image)
            t += 1
            rho = damp(u @ rho @ u.conj().T, g)
    return rho[0, 0].real


def main(out_json, out_txt):
    lines = []
    # Check 1: the CZ form equals the direct ZZ phase (up to a global phase).
    for a in (0.25, -0.25):
        m = zz_via_cz(a).conj().T @ zz_direct(a)
        ph = m[0, 0]
        lines.append(f"CZ form of exp(-i {a:+.2f} sum ZZ) equals the direct one up to a phase: "
                     f"{np.allclose(m, ph * np.eye(DIM), atol=1e-12)}")
    # Check 2: every twirled CZ equals +-CZ (16 pairs).
    ok = all(np.allclose(cz_twirled(BONDS[0], (i, j)), CZ[BONDS[0]]) or
             np.allclose(cz_twirled(BONDS[0], (i, j)), -CZ[BONDS[0]]) for i in range(4) for j in range(4))
    lines.append(f"each of the 16 Pauli pairs with its image gives +-CZ: {ok}")

    cases = [("relaxation only", 0.02, 0.0), ("Z turn only", 0.0, 0.1),
             ("relaxation + Z turn", 0.02, 0.1), ("relaxation + Z turn, other sign", 0.02, -0.1)]
    rng = np.random.default_rng(20261219)   # own seed, not the workplace's
    n_tw = 200
    res = {"plain": {}, "twirled": {}, "no_image_one_draw": {}}
    lines.append("")
    lines.append("plain D (explicit CZ), s = 1, 2, 4:")
    for name, g, eps in cases:
        res["plain"][name] = {s: p_return(1, s, g, eps) - p_return(-1, s, g, eps) for s in (1, 2, 4)}
        lines.append(f"  {name:32s} " + " ".join(f"s{s} D={v:+.4f}" for s, v in res["plain"][name].items()))
    lines.append("")
    lines.append(f"twirled D over {n_tw} random twirls (the same pairs in F and B, as the night did):")
    for name, g, eps in cases[2:]:
        res["twirled"][name] = {}
        for s in (1, 2, 4):
            ds = []
            for _ in range(n_tw):
                draws = [[tuple(rng.integers(0, 4, 2)) for _ in range(2 * len(BONDS))] for _ in range(2 * s)]
                ds.append(p_return(1, s, g, eps, draws) - p_return(-1, s, g, eps, draws))
            ds = np.array(ds)
            plain = res["plain"][name][s]
            res["twirled"][name][s] = {"mean": float(ds.mean()), "se": float(ds.std(ddof=1) / np.sqrt(n_tw)),
                                       "max_abs_from_plain": float(np.abs(ds - plain).max())}
            r = res["twirled"][name][s]
            lines.append(f"  {name:32s} s{s}: mean {r['mean']:+.4f} (SE {r['se']:.1e}), plain {plain:+.4f}, "
                         f"largest |twirl - plain| {r['max_abs_from_plain']:.1e}")
    # Paulis act: leave the image out for one draw at s = 2.
    for name, g, eps in cases[2:]:
        draws = [[tuple(rng.integers(0, 4, 2)) for _ in range(2 * len(BONDS))] for _ in range(4)]
        d = p_return(1, 2, g, eps, draws, False) - p_return(-1, 2, g, eps, draws, False)
        res["no_image_one_draw"][name] = d
        lines.append(f"  check, image left out, one draw, {name}, s2: D={d:+.5f}")
    with open(out_json, "w") as f:
        json.dump(res, f, indent=1)
    with open(out_txt, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
