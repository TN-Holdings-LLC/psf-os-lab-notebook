"""Echo night 2026-12-21 (prereg/echo_night_2026-12-21.md), second hand, on second_hand_common.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-21)

Own code only (none of gpu/, tools/, psf-os, psf-verify); qiskit only reads the QPY file, the exact values are own
state vectors.
Usage:
  python night_echo.py compute <night folder with circuits.qpy opened> <notebook> <out folder>  # no answers, no scores
  python night_echo.py compare <night folder> <notebook> <out folder>                           # the last step
"""
import hashlib
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402
from night_wall import apply2  # noqa: E402

CHAIN = list(range(84, 96))
N = 12
DEPTHS = (1, 3)
EPS = (1 / 32, 1 / 16, 1 / 8, 1 / 4, 1 / 2, 1.0)   # in units of pi
PLACES = {"end": 84, "middle": 90}
LINE = 0.90
CZM = np.diag([1, 1, 1, -1]).astype(complex)
SX = np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]]) / 2


def rz(t):
    return np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])


def rx(t):
    return np.array([[math.cos(t / 2), -1j * math.sin(t / 2)], [-1j * math.sin(t / 2), math.cos(t / 2)]])


def apply1(psi, g, q):
    return np.moveaxis(np.tensordot(g, np.moveaxis(psi, q, 0), axes=1), 0, q)


def zero():
    psi = np.zeros([2] * N, complex)
    psi[(0,) * N] = 1
    return psi


def read_out(psi):
    p = np.abs(psi) ** 2
    z = [float(np.moveaxis(p, q, 0)[0].sum() - np.moveaxis(p, q, 0)[1].sum()) for q in range(N)]
    return float(p[(0,) * N]), z


# ---------- the declared circuit, rebuilt from angles with textbook gates ----------

def layer(psi, a, b):
    for q in range(N):
        psi = apply1(psi, rz(b[q]) @ rx(a[q]), q)
    for s in list(range(0, N - 1, 2)) + list(range(1, N - 1, 2)):
        psi = apply2(psi, CZM, s, s + 1)
    return psi


def layer_inv(psi, a, b):
    for s in list(range(1, N - 1, 2)) + list(range(0, N - 1, 2)):
        psi = apply2(psi, CZM, s, s + 1)
    for q in range(N):
        psi = apply1(psi, rx(-a[q]) @ rz(-b[q]), q)
    return psi


def declared(angles, t, axis, j, eps):
    psi = zero()
    for k in range(t):
        psi = layer(psi, *angles[k])
    if eps:
        psi = apply1(psi, (rz if axis == "rz" else rx)(eps * math.pi), j)
    for k in reversed(range(t)):
        psi = layer_inv(psi, *angles[k])
    return read_out(psi)


# ---------- the sent circuit ----------

def ops(qc):
    """(name, param, chain positions); barriers as ('barrier',). Raises when a gate leaves the chain or the gate set."""
    out = []
    for ins in qc.data:
        nm = ins.operation.name
        if nm == "barrier":
            out.append(("barrier",))
            continue
        qs = [qc.find_bit(q).index for q in ins.qubits]
        if nm not in ("rz", "sx", "x", "cz", "measure") or any(q not in CHAIN for q in qs):
            raise ValueError(f"{nm} on {qs}")
        out.append((nm, float(ins.operation.params[0]) if nm == "rz" else None, [q - 84 for q in qs]))
    return out


def split(op):
    """The parts between barriers: U, R, U-dagger, measurements."""
    parts = [[]]
    for o in op:
        if o[0] == "barrier":
            parts.append([])
        else:
            parts[-1].append(o)
    return parts


def layers_of(part):
    """Per qubit, the one-qubit matrices between CZs; per qubit, the ordered CZ partners."""
    mats = {q: [np.eye(2, dtype=complex)] for q in range(N)}
    partners = {q: [] for q in range(N)}
    for nm, th, qs in part:
        if nm == "cz":
            a, b = qs
            partners[a].append(b)
            partners[b].append(a)
            mats[a].append(np.eye(2, dtype=complex))
            mats[b].append(np.eye(2, dtype=complex))
        else:
            mats[qs[0]][-1] = (rz(th) if nm == "rz" else SX if nm == "sx" else np.array([[0, 1], [1, 0]])) @ mats[qs[0]][-1]
    return mats, partners


def zx_angles(m):
    """a in [0, pi], b with m = phase x rz(b) rx(a); returns (a, b, residual)."""
    a = 2 * math.atan2(abs(m[1, 0]), abs(m[0, 0]))
    # rz(b) rx(a) = [[c e^{-ib/2}, -i s e^{-ib/2}], [-i s e^{ib/2}, c e^{ib/2}]]
    b = float(np.angle(m[1, 0] * 1j / m[0, 0])) if min(abs(m[1, 0]), abs(m[0, 0])) > 1e-9 else 0.0
    r = rz(b) @ rx(a)
    ph = np.vdot(r.ravel(), m.ravel())
    return a, b, float(np.abs(m - r * ph / abs(ph)).max())


def expected_partners(t):
    """Brickwork: even bonds then odd bonds per layer; per qubit the ordered partners."""
    out = {q: [] for q in range(N)}
    for _ in range(t):
        for s in list(range(0, N - 1, 2)) + list(range(1, N - 1, 2)):
            out[s].append(s + 1)
            out[s + 1].append(s)
    return out


def extract(part, t):
    """The layer angles (a, b) of the U part, and the largest residual to the form rz(b) rx(a), CZ even, CZ odd."""
    mats, partners = layers_of(part)
    order_ok = partners == expected_partners(t)
    ang = [([0.0] * N, [0.0] * N) for _ in range(t)]
    worst = 0.0
    for q in range(N):
        per = 1 if q in (0, N - 1) else 2     # CZs per layer on this qubit
        for i, m in enumerate(mats[q]):
            if i % per == 0 and i // per < t:
                a, b, r = zx_angles(m)
                ang[i // per][0][q], ang[i // per][1][q] = a, b
                worst = max(worst, r)
            else:                              # between the even and odd CZ, and after the last: identity
                worst = max(worst, float(np.abs(m / m[0, 0] - np.eye(2)).max()))
    return ang, worst, order_ok


def sim_ops(op):
    psi = zero()
    for o in op:
        if o[0] in ("barrier", "measure"):
            continue
        if o[0] == "cz":
            psi = apply2(psi, CZM, *o[2])
        else:
            psi = apply1(psi, rz(o[1]) if o[0] == "rz" else SX if o[0] == "sx" else np.array([[0, 1], [1, 0]]), o[2][0])
    return read_out(psi)


def compute(night, nb, out_dir):
    out, L = {}, []
    # chain: working couplers, no bond on the 2026-12-07 list
    dev = C.load(os.path.join(night, "fetch_in/ibm_fez/dev/device.json"))
    coup = {tuple(sorted(c)) for c in dev["couplers"]} - {tuple(sorted(c)) for c in dev["failed_couplers"]}
    lst = {tuple(sorted(map(int, e["edge"].split("-")))) for e in
           C.load(os.path.join(nb, "results/edge-scan-2026-12-07/avoid_edges.json"))["edges"]}
    bonds = [(q, q + 1) for q in CHAIN[:-1]]
    out["chain_ok"] = dict(working=all(b in coup for b in bonds) and not set(CHAIN) & set(dev["failed_qubits"]),
                           not_listed=not any(b in lst for b in bonds))
    L.append(f"chain 84..95: working couplers {out['chain_ok']['working']}, no bond on the 2026-12-07 list {out['chain_ok']['not_listed']}")

    man, items = C.read_job(night, "echo")
    want = {(t, "none", "none", 0.0) for t in DEPTHS} | {(t, ax, pl, e) for t in DEPTHS for ax in ("rz", "rx")
                                                         for pl in PLACES for e in EPS}
    got = [(it["run"]["depth"], it["run"]["axis"], it["run"]["place"], it["run"]["eps_over_pi"]) for it in items]
    out["set_ok"] = len(got) == 50 and set(got) == want and man["shots"] == 2000
    L.append(f"circuits {len(items)} x {man['shots']} shots; the declared set (2 depths, 7 eps, 2 axes, 2 places): {out['set_ok']}")

    angles, checks, exact, dev_n = {}, {}, {}, {}
    for it in sorted(items, key=lambda i: i["run"]["depth"]):
        r, name = it["run"], it["name"]
        t, ax, pl, e = r["depth"], r["axis"], r["place"], r["eps_over_pi"]
        op = ops(it["qc"])
        parts = split(op)
        U, R, V, M = parts
        ang, form, order_ok = extract(U, t)
        angles.setdefault(t, ang)
        same_u = max(float(np.abs(np.exp(1j * np.array(x)) - np.exp(1j * np.array(y))).max())
                     for la, lb in zip(ang, angles[t]) for x, y in zip(la, lb))
        # R: one-qubit gates on the declared qubit only, equal to rz/rx(eps pi) up to a phase
        j = None if ax == "none" else PLACES[pl] - 84
        mR, pR = layers_of(R)
        g = np.eye(2) if ax == "none" else (rz if ax == "rz" else rx)(e * math.pi)
        r_res = 0.0
        for q in range(N):
            tgt = g if q == j else np.eye(2)
            r_res = max(r_res, 1 - abs(np.trace(tgt.conj().T @ mR[q][0])) / 2)
        r_ok = r_res < 1e-9 and not any(pR.values()) and r["inserted_on"] == (None if j is None else j + 84)
        # exact values: the declared circuit from the angles, and the sent circuit gate by gate
        p, z = declared(angles[t], t, ax, j, e)
        p2, z2 = sim_ops(op)
        # the last part is U-dagger: U then the last part alone returns |0...0>, for this U and with R left out
        back = sim_ops(U + V)[0]
        cz = sum(o[0] == "cz" for o in op)
        used = {(min(o[2]), max(o[2])) for o in op if o[0] == "cz"}
        checks[name] = dict(form_residual=form, cz_order=order_ok, same_U_as_depth=same_u, R_residual=r_res, R_ok=bool(r_ok),
                            U_then_last_part_return=back, cz=cz, cz_ok=cz == 2 * t * (N - 1),
                            neighbours_only=all(b - a == 1 for a, b in used), measure_only=all(o[0] == "measure" for o in M),
                            bit_order=it["bit_order_ok"] and r["measured"] == CHAIN and r["chain"] == CHAIN,
                            sent_vs_declared=max([abs(p - p2)] + [abs(x - y) for x, y in zip(z, z2)]))
        exact[name] = dict(P=p, Z=z)
        cnt, n = it["counts"], sum(it["counts"].values())
        p0 = [sum(c for b, c in cnt.items() if C.bit(b, k) == 0) / n for k in range(N)]
        dev_n[name] = dict(shots=n, P=cnt.get("0" * N, 0) / n, Z=[2 * x - 1 for x in p0])
    ok = all(c["form_residual"] < 1e-9 and c["cz_order"] and c["same_U_as_depth"] < 1e-9 and c["R_ok"] and c["cz_ok"]
             and c["neighbours_only"] and c["measure_only"] and c["bit_order"] and abs(c["U_then_last_part_return"] - 1) < 1e-9
             and c["sent_vs_declared"] < 1e-9 for c in checks.values())
    same_first = max(abs(np.exp(1j * x) - np.exp(1j * y)) for u, v in zip(angles[1][0], angles[3][0]) for x, y in zip(u, v))
    out.update(checks=checks, all_circuits_ok=ok, angles={str(t): a for t, a in angles.items()}, exact=exact, device=dev_n,
               first_layer_same_in_both_depths=bool(same_first < 1e-9))
    w = lambda k: max(c[k] for c in checks.values())
    L.append(f"every circuit has the declared form: {ok}")
    L.append(f"  layer form residual max {w('form_residual'):.1e}; U the same within a depth, max {w('same_U_as_depth'):.1e}; "
             f"R residual max {w('R_residual'):.1e}")
    L.append(f"  U then the last part returns |0..0>: min {min(c['U_then_last_part_return'] for c in checks.values()):.12f}; "
             f"CZ counts {sorted({(int(n[6]), c['cz']) for n, c in checks.items()})}; sent vs declared, max {w('sent_vs_declared'):.1e}")
    L.append(f"  the first layer's angles are the same at t = 1 and t = 3: {out['first_layer_same_in_both_depths']}")

    # readings
    L.append("")
    rd = {}
    for t in DEPTHS:
        b = dev_n[f"echo_t{t}_none_none_e0"]
        n0, p0 = b["shots"], b["P"]
        L.append(f"t = {t}: device P(all 0) at eps = 0: {p0:.4f} (SE {math.sqrt(p0 * (1 - p0) / n0):.4f})")
    L.append("depth axis place  eps/pi   P device  R device (SE)      R exact   (R-Rex)/SE  word")
    for t in DEPTHS:
        for ax in ("rz", "rx"):
            for pl in PLACES:
                for e in EPS:
                    name = f"echo_t{t}_{ax}_{pl}_e1o{round(1 / e)}"
                    d, b = dev_n[name], dev_n[f"echo_t{t}_none_none_e0"]
                    p, p0, n, n0 = d["P"], b["P"], d["shots"], b["shots"]
                    R = p / p0
                    se = math.sqrt(p * (1 - p) / n / p0 ** 2 + p ** 2 * p0 * (1 - p0) / n0 / p0 ** 4)
                    rex = exact[name]["P"] / exact[f"echo_t{t}_none_none_e0"]["P"]
                    df = R - rex
                    word = "FOLLOWS THE EXACT" if abs(df) <= 2 * se else "BELOW THE EXACT" if df < 0 else "ABOVE THE EXACT"
                    j = PLACES[pl] - 84
                    dz = [x - y for x, y in zip(d["Z"], b["Z"])]
                    ez = [x - y for x, y in zip(exact[name]["Z"], exact[f"echo_t{t}_none_none_e0"]["Z"])]
                    sez = [math.sqrt((1 - x * x) / n + (1 - y * y) / n0) for x, y in zip(d["Z"], b["Z"])]
                    ins = [q for q in range(N) if abs(q - j) <= 2 * t]
                    outs = [q for q in range(N) if abs(q - j) > 2 * t]
                    rd[name] = dict(depth=t, axis=ax, place=pl, eps_over_pi=e, P=p, R=R, SE=se, R_exact=rex, word=word,
                                    dZ=dz, dZ_exact=ez, dZ_se=sez, inside=ins, outside=outs)
                    L.append(f"{t}     {ax}   {pl:6s} 1/{round(1 / e):<4d}  {p:.4f}    {R:.4f} ({se:.4f})   {rex:.4f}    "
                             f"{df / se if se else float('nan'):+7.2f}    {word}")
    out["readings"] = rd
    cnt = {}
    for v in rd.values():
        cnt[(v["depth"], v["word"])] = cnt.get((v["depth"], v["word"]), 0) + 1
    tot = {w_: sum(k for (t, x), k in cnt.items() if x == w_) for w_ in ("FOLLOWS THE EXACT", "BELOW THE EXACT", "ABOVE THE EXACT")}
    out["word_counts"] = dict(total=tot, by_depth={str(t): {x: k for (tt, x), k in sorted(cnt.items()) if tt == t} for t in DEPTHS})
    L.append(f"words: {tot}; by depth {out['word_counts']['by_depth']}")

    # light cone, beside
    L.append("")
    L.append("light cone, beside (mean |<Z>(eps) - <Z>(0)|; outside: exact change, device, count beyond 2 SE)")
    cone = {}
    for t in DEPTHS:
        for pl in PLACES:
            v = [x for x in rd.values() if x["depth"] == t and x["place"] == pl]
            i_d = [abs(x["dZ"][q]) for x in v for q in x["inside"]]
            i_e = [abs(x["dZ_exact"][q]) for x in v for q in x["inside"]]
            o_d = [abs(x["dZ"][q]) for x in v for q in x["outside"]]
            o_e = [abs(x["dZ_exact"][q]) for x in v for q in x["outside"]]
            o_b = sum(abs(x["dZ"][q]) > 2 * x["dZ_se"][q] for x in v for q in x["outside"])
            c = dict(inside_n=len(i_d), inside_device=float(np.mean(i_d)), inside_exact=float(np.mean(i_e)),
                     outside_n=len(o_d), outside_device=float(np.mean(o_d)) if o_d else None,
                     outside_device_max=max(o_d) if o_d else None, outside_exact_max=max(o_e) if o_e else None, outside_beyond_2se=o_b)
            cone[f"t{t}_{pl}"] = c
            L.append(f"  t {t} {pl:6s}: inside {c['inside_n']} device {c['inside_device']:.4f} exact {c['inside_exact']:.4f}; outside "
                     + (f"{c['outside_n']} exact max {c['outside_exact_max']:.1e} device mean {c['outside_device']:.4f} max "
                        f"{c['outside_device_max']:.4f}, beyond 2 SE {o_b}" if o_d else "none (the cone covers the chain)"))
    out["cone"] = cone

    # readout, beside
    sh = C.readout_shares(night)
    bl = C.below(sh, LINE)
    out["readout"] = dict(all=sh, below=bl, chain_below=[q for q in bl if q in CHAIN])
    L.append("")
    L.append(f"readout job: {len(sh)} qubits; below 0.9: " + ", ".join(f"{q} ({min(sh[str(q)].values()):.4f})" for q in bl))
    for q in CHAIN:
        v = sh[str(q)]
        L.append(f"  {q}: P(0|0) {v['p0_given_0']:.4f}  P(1|1) {v['p1_given_1']:.4f}{'  below 0.9' if q in bl else ''}")
    print(C.write_out(out_dir, ("echo_second_hand.json", "echo_second_hand_out.txt"), out, L))


def compare(night, nb, out_dir):
    m = C.load(os.path.join(out_dir, "echo_second_hand.json"))
    diffs, words, L = {}, [], []

    def note(key, a, b):
        d = diffs.setdefault(key, [0, 0.0])
        d[0] += 1
        if (a is None) != (b is None):
            d[1] = float("inf")
        elif a is not None:
            d[1] = max(d[1], abs(a - b))

    ap = os.path.join(night, "echo/answers.json")
    ans = C.load(ap)
    same_names = set(ans) == set(m["exact"])
    for n, a in ans.items():
        note("exact P(all 0)", m["exact"][n]["P"], a["p_all_zero"])
        for x, y in zip(m["exact"][n]["Z"], a["z"], strict=True):
            note("exact <Z>", x, y)
    sc = C.load(os.path.join(night, "echo/score.json"))
    same_reads = sorted(r["name"] for r in sc) == sorted(m["readings"])
    mean = lambda v, qs: sum(v[q] for q in qs) / len(qs) if qs else None
    for r in sc:
        v = m["readings"][r["name"]]
        note("R", v["R"], r["R"])
        note("SE of R", v["SE"], r["se"])
        note("R exact", v["R_exact"], r["R_exact"])
        if v["word"] != r["word"]:
            words.append([r["name"], v["word"], r["word"]])
        for key, qs in (("dz_inside", v["inside"]), ("dz_outside", v["outside"])):
            pair = r[key] or [None, None]
            note(key + " device", mean(v["dZ"], qs), pair[0])
            note(key + " exact", mean(v["dZ_exact"], qs), pair[1])
    ro = C.load(os.path.join(night, "pre/readout.json"))["qubits"]
    same_q = set(ro) == set(m["readout"]["all"])
    for q, r in ro.items():
        for k in ("p0_given_0", "p1_given_1"):
            note("readout shares", m["readout"]["all"][q][k], r[k])
    rec_below = sorted(int(q) for q, r in ro.items() if min(r["p0_given_0"], r["p1_given_1"]) < LINE)
    sha = hashlib.sha256(open(ap, "rb").read()).hexdigest()
    sha_ok = sha == open(os.path.join(night, "echo/answers.sha256")).read().split()[0]
    L.append(f"same circuit names {same_names}, same reading names {same_reads}, same readout qubits {same_q}")
    L.append(f"answers.json sha256 equals answers.sha256: {sha_ok} ({sha[:8]})")
    for k, (n, d) in diffs.items():
        L.append(f"{k}: {n} values, largest difference {d:.1e}")
    L.append(f"words: {len(sc) - len(words)} of {len(sc)} the same; different: {words or 'none'}")
    L.append(f"below 0.9, mine {m['readout']['below']}, from the record's shares {rec_below}")
    print(C.write_out(out_dir, ("compare.json", "compare_out.txt"),
                      dict(diffs=diffs, words_different=words, same_names=[same_names, same_reads, same_q], sha_ok=sha_ok), L))


if __name__ == "__main__":
    {"compute": compute, "compare": compare}[sys.argv[1]](*sys.argv[2:5])
