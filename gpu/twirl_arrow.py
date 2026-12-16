"""Draft (not declared): question 3's mirrors with and without twirling, side by side in one job.

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d, item 4-2, after the reference
computation was reproduced in notes/coherent_cz_2026-12-17/ (a fixed Z turn on both qubits of every CZ gives question
3's negative D; twirling takes most of it away). Draft: prereg/drafts-2026-12-17/twirl_arrow.md.

The circuits are gpu/arrow_night.pair (unchanged): F = U then U-dagger, B = U-dagger then U, U = s symmetric Trotter
steps of the transverse-field Ising chain (J = h = 0.25) on a 12-qubit chain, compiled by hyp_common.to_device. The
twirled copy of a circuit puts a random Pauli pair (p, q) before every CZ and its image after (CZ (p x q) CZ, with
X -> X Z on the other qubit), the same pairs by CZ index in F and B; one-qubit gates are then merged
(Optimize1qGatesDecomposition to rz, sx, x). Noise free, a twirled circuit is the same operation as the plain one.

Per place (A from the bottom of the qubit numbers, B from the top, as the arrow night) and per k = 1..K, four circuits
in this order: F plain, B plain, F twirled k, B twirled k. The plain circuits repeat K times (the same circuit), so
plain and twirled alternate through the job.

  build  DEV OUT [--edges SCORE.json --drop-top 0.25 | --chains-from MANIFEST.json] [--beside-list LIST.json ...]
         [--steps 2] [--k 16] [--shots 500] [--seed 20261217]
         --chains-from (2026-12-17, the owner's decision 4 of 2026-12-16): places A and B are the chains recorded in
         that manifest (the arrow night of 2026-12-09: results/arrow-night-2026-12-09/arrow/job/manifest.json), not
         chosen again; --beside-list prints, beside only, which bonds and qubits of the chains a list names (the
         place is not changed by it)
  check  OUT DEV
  score  OUT [--readout PRE/readout.json]   (form B, 2026-12-17 b: each chain's qubits' shares from the small readout
         job printed beside; no word, no chain)
  fake   OUT [--seed N] [--tilt T] [--tilt-twirled T2]

The reading (in the draft): per place, D_plain and D_twirled = P_F(all 0) - P_B(all 0), each the mean over the K
blocks with SE = the spread of the K block values / sqrt(K).
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arrow_night as AN  # noqa: E402  (pair, unchanged)
import hyp_common as H  # noqa: E402
import newq_common as N  # noqa: E402
import split1014 as S  # noqa: E402  (read only)

DRAFT = "prereg/drafts-2026-12-17/twirl_arrow.md"
EXACT_RULES = dict(  # score_exact.json (the owner's decision 3 of 2026-12-16): the words from these unrounded numbers
    TW1="PLAIN D NEGATIVE when plain.D < -2 x plain.se, else PLAIN D NOT NEGATIVE",
    TW2=("read only when TW1 is PLAIN D NEGATIVE: TWIRL SHRINKS D TO NEAR 0 when diff > 2 x se_diff and "
         "|twirled.D| <= 2 x twirled.se; TWIRL SHRINKS D, NOT TO 0 when diff > 2 x se_diff otherwise; "
         "TWIRL DOES NOT SHRINK D when diff <= 2 x se_diff"),
    se="the spread of the K block values (ddof 1) / sqrt(K); se_diff = the two SEs in quadrature")
PAULIS = "IXYZ"


def after_pauli(p, q):
    """CZ (p x q) CZ = p' x q' up to a sign: X_a -> X_a Z_b, Z_a -> Z_a."""
    xa, za, xb, zb = p in "XY", p in "ZY", q in "XY", q in "ZY"
    nm = {(0, 0): "I", (1, 0): "X", (0, 1): "Z", (1, 1): "Y"}
    return nm[(int(xa), int(za ^ xb))], nm[(int(xb), int(zb ^ xa))]


def _pauli(qc, p, q):
    if p == "X":
        qc.x(q)
    elif p == "Z":
        qc.rz(math.pi, q)
    elif p == "Y":
        qc.x(q)
        qc.rz(math.pi, q)


def twirled(qc, pairs):
    """qc with pairs[i] before its i-th CZ and the image after; one-qubit gates merged to rz, sx, x."""
    from qiskit.transpiler import PassManager
    from qiskit.transpiler.passes import Optimize1qGatesDecomposition
    out = qc.copy_empty_like()
    i = 0
    for x in qc.data:
        if x.operation.name == "cz":
            a, b = x.qubits
            p, q = pairs[i]
            _pauli(out, p, a)
            _pauli(out, q, b)
            out.append(x.operation, x.qubits, x.clbits)
            p2, q2 = after_pauli(p, q)
            _pauli(out, p2, a)
            _pauli(out, q2, b)
            i += 1
        else:
            out.append(x.operation, x.qubits, x.clbits)
    if i != len(pairs):
        raise ValueError(f"{i} CZ, {len(pairs)} Pauli pairs")
    return PassManager([Optimize1qGatesDecomposition(basis=["rz", "sx", "x"])]).run(out)


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    if a.chains_from:
        rec_chains = None
        for v in json.load(open(a.chains_from)).values():
            if isinstance(v, dict) and isinstance(v.get("chains"), dict):
                rec_chains = v["chains"]
        if not rec_chains or set(rec_chains) != {"A", "B"}:
            raise SystemExit(f"STOP: no chains A and B in {a.chains_from}")
        bad, src = set(), dict(source=None, chains_from=os.path.relpath(os.path.abspath(a.chains_from), os.path.dirname(HERE)))
        fail = set(dev.failed_qubits)
        work = {tuple(sorted(e)) for e in dev.working_couplers()}
        for pl, ch in rec_chains.items():
            off = [q for q in ch if q in fail] + [b for b in zip(ch, ch[1:]) if tuple(sorted(b)) not in work]
            if off:
                raise SystemExit(f"STOP: place {pl} from {a.chains_from} is not usable on this record: {off}")
    else:
        bad, src = N.bad_edges_from(a.edges, a.drop_top)
    steps = [int(x) for x in a.steps.split(",")]
    rng = np.random.default_rng(a.seed)
    items, chains, i = [], {}, 0
    for place, top in (("A", False), ("B", True)):
        if a.chains_from:
            ch = list(rec_chains[place])
        else:
            ch = N.path_scan(dev, a.n, bad, from_top=top, avoid_qubits=set(chains.get("A", [])) if top else ())
        if ch is None:
            raise SystemExit(f"STOP: no chain of {a.n} for place {place} (B shares no qubit with A)")
        chains[place] = ch
        for s in steps:
            plain = {f: H.to_device(AN.pair(dev, ch, s, f)) for f in ("F", "B")}
            ncz = 2 * 2 * s * (a.n - 1)
            for k in range(1, a.k + 1):
                pairs = [(PAULIS[u], PAULIS[v]) for u, v in rng.integers(0, 4, size=(ncz, 2))]
                for arm in ("plain", "twirled"):
                    for f in ("F", "B"):
                        qc = plain[f] if arm == "plain" else twirled(plain[f], pairs)
                        items.append((f"tw_{i:03d}_{place}_s{s}_k{k}_{arm}_{f}", qc,
                                      dict(place=place, steps=s, k=k, arm=arm, first=f, chain=ch, measured=ch,
                                           avoided_edges=src.get("edges", []), cz_planned=ncz,
                                           paulis="".join(p + q for p, q in pairs) if arm == "twirled" else None)))
                        i += 1
    H.write_records(dev, a.out, items, "twirl_arrow", DRAFT, a.shots)
    est = H.assemble(dev, a.out, a.shots, len(items),
                     dict(twirl_arrow=dict(steps=steps, k=a.k, seed=a.seed, chains=chains, edges=src)), a.max_seconds)
    for lp in a.beside_list or []:
        lst = json.load(open(lp))
        for pl, ch in chains.items():
            bonds = {tuple(sorted(b)) for b in zip(ch, ch[1:])}
            hit = [(e["edge"], e["reasons"]) for e in lst.get("edges", []) if tuple(sorted(e["qubits"])) in bonds]
            lows = {k: sorted(set(ch) & set(lst.get(k, []))) for k in ("low_qubits", "low_qubits_e") if k in lst}
            print(f"beside (place not changed): {os.path.basename(os.path.dirname(os.path.abspath(lp)))}/"
                  f"{os.path.basename(lp)} on place {pl}: listed bonds {hit or 'none'}; "
                  + "; ".join(f"{k} on the chain {v or 'none'}" for k, v in lows.items()))
    print(f"twirl_arrow build: places A {chains['A']} and B {chains['B']} ({a.n} qubits), steps {steps}, K {a.k}, "
          f"seed {a.seed}; {len(items)} circuits x {a.shots} shots; formula {est['seconds_formula']} s, with the "
          f"delays' term {est['seconds_formula_plus_delays']} s; psf-os model {est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


def same_action(c1, c2, tries=3, seed=1217):
    """True when c1 and c2 give the same state (up to a phase, overlap within 1e-9 of 1) from |0...0> and from
    `tries` random product states (a full 12-qubit operator is too large to compare here)."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    rng = np.random.default_rng(seed)
    n = c1.num_qubits
    for t in range(tries + 1):
        prep = QuantumCircuit(n)
        if t:
            for q in range(n):
                prep.u(*rng.uniform(0, 2 * math.pi, 3), q)
        s1, s2 = Statevector(prep.compose(c1)), Statevector(prep.compose(c2))
        if abs(abs(np.vdot(s1.data, s2.data)) - 1) > 1e-9:
            return False
    return True


def cmd_check(a):
    from qiskit import qpy
    dev = S.load_dev(a.dev)
    runs = os.path.join(a.out, "runs")
    res, info, small = {}, {}, {}
    for f in sorted(os.listdir(runs)):
        if not f.endswith(".json"):
            continue
        r = json.load(open(os.path.join(runs, f)))
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        c = H.common_checks(qc, dev, r["chain"], r["cz_planned"])
        c["avoided"] = N.avoided_check(qc, r.get("avoided_edges", []))
        sm = N.on_chain(qc, r["chain"])
        if sm is None:
            c["ideal"] = "FAIL an operation off the chain"
        else:
            p0 = float(N.probs(sm)[0])
            c["ideal"] = "PASS" if abs(p0 - 1) < 1e-9 else f"FAIL P(all 0) {p0:.6f}"
            small[f[:-5]] = sm
        info[f[:-5]] = dict(ops={k: v for k, v in H.count_ops_deep(qc).items() if k not in ("barrier", "measure")},
                            length_dt=N.length_dt(qc, dev), place=r["place"], steps=r["steps"], k=r["k"],
                            arm=r["arm"], first=r["first"])
        res[f[:-5]] = c
    by = {(i["place"], i["steps"], i["k"], i["arm"], i["first"]): nm for nm, i in info.items()}
    for (pl, s, k, arm, f), nm in by.items():
        if f != "F":
            continue
        other = by[(pl, s, k, arm, "B")]
        if arm == "plain":                       # the arrow night's own pair checks
            same_ops = info[nm]["ops"] == info[other]["ops"]
            same_len = info[nm]["length_dt"] is not None and info[nm]["length_dt"] == info[other]["length_dt"]
            for x in (nm, other):
                res[x]["pair_gates"] = "PASS" if same_ops else "FAIL"
                res[x]["pair_length"] = "PASS" if same_len else "FAIL"
        else:                                    # the twirled copy acts as the plain one (up to a phase)
            for x, ff in ((nm, "F"), (other, "B")):
                pn = by[(pl, s, k, "plain", ff)]
                if x in small and pn in small:
                    same = same_action(small[x], small[pn])
                    res[x]["same_operation_as_plain"] = "PASS" if same else "FAIL"
    for k, c in res.items():
        c["ok"] = all(v == "PASS" for v in c.values())
    beside = {}
    for (pl, s, k, arm, f), nm in by.items():
        if arm == "twirled":
            pn = by[(pl, s, k, "plain", f)]
            beside[nm] = dict(length_dt=info[nm]["length_dt"], plain_length_dt=info[pn]["length_dt"],
                              one_qubit=sum(v for g, v in info[nm]["ops"].items() if g != "cz"),
                              plain_one_qubit=sum(v for g, v in info[pn]["ops"].items() if g != "cz"))
    json.dump(dict(results=res, gates_and_lengths=info, twirled_beside=beside),
              open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    dl = [b["length_dt"] - b["plain_length_dt"] for b in beside.values() if b["length_dt"] is not None]
    if dl:
        print(f"beside: twirled length minus plain length {min(dl)} .. {max(dl)} dt over {len(dl)} circuits")
    print(f"twirl_arrow check {len(res) - len(fails)} of {len(res)} PASS")
    print("twirl_arrow check ALL PASS" if not fails else "twirl_arrow check FAILED")
    return 0 if not fails else 1


def block_d(cnt, recs, by, pl, s, k, arm):
    nf, nb = by[(pl, s, k, arm, "F")], by[(pl, s, k, arm, "B")]
    pf, _ = H.p_all_zero(cnt[nf], recs[nf]["measured"], recs[nf]["chain"])
    pb, _ = H.p_all_zero(cnt[nb], recs[nb]["measured"], recs[nb]["chain"])
    return pf, pb


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    by = {(r["place"], r["steps"], r["k"], r["arm"], r["first"]): nm for nm, r in recs.items()}
    out, lines = {}, ["twirl_arrow score: D = P_F(all 0) - P_B(all 0), mean over the K blocks, SE = spread / sqrt(K)"]
    for pl, s in sorted({(k[0], k[1]) for k in by}):
        ks = sorted({k[2] for k in by if k[0] == pl and k[1] == s})
        row = {}
        for arm in ("plain", "twirled"):
            v = [block_d(cnt, recs, by, pl, s, k, arm) for k in ks]
            d = np.array([f - b for f, b in v])
            row[arm] = dict(p_F=float(np.mean([f for f, _ in v])), p_B=float(np.mean([b for _, b in v])),
                            D=float(d.mean()), se=float(d.std(ddof=1) / math.sqrt(len(d))), blocks=[float(x) for x in d])
        dp, sp = row["plain"]["D"], row["plain"]["se"]
        dt_, st_ = row["twirled"]["D"], row["twirled"]["se"]
        sdiff = math.hypot(sp, st_)
        w1 = "PLAIN D NEGATIVE" if dp < -2 * sp else "PLAIN D NOT NEGATIVE"
        if w1 != "PLAIN D NEGATIVE":
            w2 = "NOT READ (plain D not negative)"
        elif dt_ - dp > 2 * sdiff:
            w2 = "TWIRL SHRINKS D TO NEAR 0" if abs(dt_) <= 2 * st_ else "TWIRL SHRINKS D, NOT TO 0"
        else:
            w2 = "TWIRL DOES NOT SHRINK D"
        out[f"{pl}_s{s}"] = dict(place=pl, steps=s, plain=row["plain"], twirled=row["twirled"],
                                 diff=dt_ - dp, se_diff=sdiff, word_TW1=w1, word_TW2=w2)
        lines.append(f"  {pl} s{s}: plain D {dp:+.4f} ({sp:.4f}): {w1}; twirled D {dt_:+.4f} ({st_:.4f}); "
                     f"twirled - plain {dt_ - dp:+.4f} ({sdiff:.4f}): {w2}")
        lines.append(f"    beside: plain P_F {row['plain']['p_F']:.4f}, P_B {row['plain']['p_B']:.4f}; twirled P_F "
                     f"{row['twirled']['p_F']:.4f}, P_B {row['twirled']['p_B']:.4f}")
    if a.readout:
        q = json.load(open(a.readout))["qubits"]
        lines.append("  beside, no word: each place's readout shares from the small readout job (P(0 | |0>), P(1 | |1>))")
        for pl in sorted({k[0] for k in by}):
            ch = next(recs[nm]["chain"] for k, nm in by.items() if k[0] == pl)
            low = [i for i in ch if q.get(str(i)) and min(q[str(i)]["p0_given_0"], q[str(i)]["p1_given_1"]) < 0.90]
            lines.append(f"    {pl}: " + ", ".join(f"{i} {q[str(i)]['p0_given_0']:.3f}/{q[str(i)]['p1_given_1']:.3f}"
                                             if q.get(str(i)) else f"{i} not measured" for i in ch))
            lines.append(f"    {pl}: below 0.90 on the chain: {low or 'none'}")
            out.setdefault("beside_readout", {})[pl] = {str(i): q.get(str(i)) for i in ch}
    json.dump(out, open(os.path.join(a.out, "score.json"), "w"), indent=1)
    json.dump(dict(rules=EXACT_RULES, places={k: v for k, v in out.items() if k != "beside_readout"}),
              open(os.path.join(a.out, "score_exact.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    """Made-up counts (never a result): each qubit returns with probability (1 + r^(its CZ count)) / 2 at the high
    retention; --tilt lowers every plain F mirror's qubits by tilt / n each (D below 0, the device's direction on
    question 3), --tilt-twirled the twirled F mirrors'."""
    _, rhi = N.retention_from_split_night()

    def z(r, q):
        i, n = r["chain"].index(q), len(r["chain"])
        ncz = 2 * 2 * r["steps"] * (1 if i in (0, n - 1) else 2)
        t = a.tilt if r["arm"] == "plain" else a.tilt_twirled
        p0 = (1 + rhi ** ncz) / 2 - (t / n if r["first"] == "F" else 0.0)
        return 2 * p0 - 1
    H.fake_counts(a.out, z, a.seed)
    print(f"twirl_arrow fake: made-up counts written (tilt {a.tilt}, twirled {a.tilt_twirled})")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--n", type=int, default=12)
    b.add_argument("--steps", default="2")
    b.add_argument("--k", type=int, default=16)   # 2026-12-17 d (the owner): K = 16 x 500 shots
    b.add_argument("--seed", type=int, default=20261217)
    b.add_argument("--edges", default=None)
    b.add_argument("--drop-top", type=float, default=0.25)
    b.add_argument("--chains-from", default=None)
    b.add_argument("--beside-list", action="append")
    b.add_argument("--shots", type=int, default=500)
    b.add_argument("--max-seconds", type=float, default=120)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    s = sub.add_parser("score")
    s.add_argument("out")
    s.add_argument("--readout", default=None)
    k = sub.add_parser("fake")
    k.add_argument("out")
    k.add_argument("--seed", type=int, default=20261217)
    k.add_argument("--tilt", type=float, default=0.0)
    k.add_argument("--tilt-twirled", type=float, default=0.0)
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
