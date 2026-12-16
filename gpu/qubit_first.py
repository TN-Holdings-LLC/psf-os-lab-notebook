"""DRAFT (not declared), 2026-12-16: does avoiding only the qubits low over several nights (Q) keep as much as avoiding
the listed edges (G)? The same circuit on G chains and on Q chains, in one job.

Workplace Claude, 2026-12-16; author The Architect. Home's instruction of 2026-12-16d, item 7. Draft:
prereg/drafts-2026-12-17/qubit_first.md. The circuits, readout pairs and m(chain) are gpu/avoid_pays.py's (imported,
not changed): size_night's mirror (s symmetric Trotter steps of the transverse-field Ising chain and the same steps
backwards) on a chain of n qubits, and its readout pair.

  - G: avoid_pays.g_chains avoiding the edges of --list with --reasons (default a, b, c, e: the avoid-pays G arm);
  - Q: the same rule avoiding only the edges of --q-list (proto/avoid-qubit-first/qubit_first.py: every working edge
    touching a qubit low in at least 2 nightly sets).
  Both lists were made after data were seen: for placing circuits only, never a word.

  build  DEV OUT --list AVOID_E.json --q-list Q.json [--reasons a,b,c,e] [--n 12] [--steps 2] [--per-arm 3] [--shots 4000]
  check  OUT DEV     the avoid-pays checks; no G CZ on a G-listed edge; no Q chain holds a Q-low qubit
  score  OUT [--readout PRE/readout.json]   D = m(Q) - m(G): Q KEEPS MORE / G KEEPS MORE / NO DIFFERENCE SEEN (2 SE);
         with --readout (form B, 2026-12-17), each chain's qubits' shares from the small readout job are printed beside
         (no word, no chain); score_exact.json is written beside score.json (the owner's decision 3 of 2026-12-16)
  fake   OUT [--seed N] [--q-loss X]   made-up counts (never a result)
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import avoid_pays as AP  # noqa: E402  (read only)
import hyp_common as H  # noqa: E402
import newq_common as N  # noqa: E402
import split1014 as S  # noqa: E402  (read only)

DRAFT = "prereg/drafts-2026-12-17/qubit_first.md"


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    lst, ql = json.load(open(a.list)), json.load(open(a.q_list))
    want = set(a.reasons.split(","))
    if "e" in want and "low_qubits_e" not in lst:
        raise SystemExit("STOP: reason e asked for and the list has no readout rule (no low_qubits_e)")
    listed_g = {tuple(sorted(e["qubits"])) for e in lst["edges"] if want & set(e["reasons"])}
    listed_q = {tuple(sorted(e["qubits"])) for e in ql["edges"]}
    low_q = sorted(int(q) for q in ql["low_qubits_q"])
    arms = dict(G=AP.g_chains(dev, a.n, listed_g, a.per_arm), Q=AP.g_chains(dev, a.n, listed_q, a.per_arm))
    items, info = [], {}
    for arm, chains in arms.items():
        listed = listed_g if arm == "G" else listed_q
        for i, ch in enumerate(chains):
            base = dict(arm=arm, index=i, n=a.n, steps=a.steps, chain=ch, measured=ch,
                        listed=sorted([list(e) for e in listed]), low_q=low_q)
            items.append((f"qf_{arm}{i}_mirror", H.to_device(AP.mirror(dev, ch, a.steps)),
                          dict(base, role="mirror", cz_planned=2 * 2 * a.steps * (a.n - 1))))
            for ones in (0, 1):
                items.append((f"qf_{arm}{i}_ro{ones}", H.to_device(AP.readout(dev, ch, ones)),
                              dict(base, role=f"readout{ones}", cz_planned=0)))
            info[f"{arm}{i}"] = dict(chain=ch, low_q_held=sorted(set(ch) & set(low_q)),
                                     g_listed_bonds=sorted([list(b) for b in AP.bonds(ch) if b in listed_g]))
    same = arms["G"] == arms["Q"]
    H.write_records(dev, a.out, items, "qubit_first", DRAFT, a.shots)
    src = dict(list=AP._where(a.list), reasons=sorted(want), q_list=AP._where(a.q_list), low_q=low_q)
    est = H.assemble(dev, a.out, a.shots, len(items), dict(qubit_first=dict(source=src, chains=info)), a.max_seconds)
    json.dump(dict(source=src, chains=info, same_chains=same), open(os.path.join(a.out, "placement.json"), "w"), indent=1)
    print(f"qubit_first build: G {[c[0] for c in arms['G']]}.., Q {[c[0] for c in arms['Q']]}.. (G-listed bonds per Q "
          f"chain {[len(info[f'Q{i}']['g_listed_bonds']) for i in range(a.per_arm)]}; Q-low qubits {low_q}); "
          f"G and Q the same chains: {same}; {len(items)} circuits x {a.shots} shots; formula {est['seconds_formula']} s, "
          f"with the delays' term {est['seconds_formula_plus_delays']} s; psf-os model {est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


def cmd_check(a):
    from qiskit import qpy
    dev = S.load_dev(a.dev)
    runs = os.path.join(a.out, "runs")
    res = {}
    for f in sorted(os.listdir(runs)):
        if not f.endswith(".json"):
            continue
        r = json.load(open(os.path.join(runs, f)))
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        c = H.common_checks(qc, dev, r["chain"], r["cz_planned"])
        small = N.on_chain(qc, r["chain"])
        want = (2 ** len(r["chain"]) - 1) if r["role"] == "readout1" else 0
        if small is None:
            c["ideal"] = "FAIL an operation off the chain"
        else:
            p = float(N.probs(small)[want])
            c["ideal"] = "PASS" if abs(p - 1) < 1e-9 else f"FAIL P(ideal) {p:.6f}"
        if r["role"] == "mirror":
            c["listed"] = H.avoided_cz_check(qc, r["listed"])
        if r["arm"] == "Q":
            held = sorted(set(r["chain"]) & set(r["low_q"]))
            c["low_q"] = "PASS" if not held else f"FAIL holds {held}"
        c["ok"] = all(v == "PASS" for v in c.values())
        res[f[:-5]] = c
    json.dump(res, open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    print(f"qubit_first check {len(res) - len(fails)} of {len(res)} PASS")
    print("qubit_first check ALL PASS" if not fails else "qubit_first check FAILED")
    return 0 if not fails else 1


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    per, lines = {}, ["qubit_first score: interior qubits' return on the mirror, Q against G (2 SE)"]
    for nm, r in sorted(recs.items()):
        if r["role"] != "mirror":
            continue
        c, n = cnt[nm], r["n"]
        ps = [AP._p_bit(c, k) for k in range(1, n - 1)]
        m = sum(p for p, _ in ps) / len(ps)
        se = sum(s ** 2 for _, s in ps) ** 0.5 / len(ps)
        tot = sum(c.values())
        p_all = sum(v for key, v in c.items() if set(key.replace(" ", "")) == {"0"}) / tot
        ro = {ones: sum(AP._p_bit(cnt[f"qf_{r['arm']}{r['index']}_ro{ones}"], k, "1" if ones else "0")[0]
                        for k in range(1, n - 1)) / len(ps) for ones in (0, 1)}
        per[f"{r['arm']}{r['index']}"] = dict(arm=r["arm"], m=m, se=se, p_all=p_all, readout_interior=ro)
        lines.append(f"  {r['arm']}{r['index']} {r['chain'][0]}..: m {m:.4f} ({se:.4f}), P(all 0) {p_all:.4f}")
    arm = {}
    for x in ("G", "Q"):
        v = [p for p in per.values() if p["arm"] == x]
        arm[x] = (sum(p["m"] for p in v) / len(v), sum(p["se"] ** 2 for p in v) ** 0.5 / len(v))
    d = arm["Q"][0] - arm["G"][0]
    se = (arm["G"][1] ** 2 + arm["Q"][1] ** 2) ** 0.5
    w = "Q KEEPS MORE" if d > 2 * se else "G KEEPS MORE" if d < -2 * se else "NO DIFFERENCE SEEN"
    lines.append(f"  D = m(Q) - m(G) = {arm['Q'][0]:.4f} - {arm['G'][0]:.4f} = {d:+.4f} (SE {se:.4f}): {w}")
    beside = {}
    if a.readout:
        q = json.load(open(a.readout))["qubits"]
        lines.append("  beside, no word: each chain's readout shares from the small readout job (P(0 | |0>), P(1 | |1>))")
        for nm, r in sorted(recs.items()):
            if r["role"] != "mirror":
                continue
            key = f"{r['arm']}{r['index']}"
            beside[key] = {str(i): q.get(str(i)) for i in r["chain"]}
            low = [i for i in r["chain"] if q.get(str(i)) and min(q[str(i)]["p0_given_0"], q[str(i)]["p1_given_1"]) < 0.90]
            lines.append(f"    {key}: below 0.90 on the chain: {low or 'none'}")
    json.dump(dict(chains=per, G=arm["G"], Q=arm["Q"], D=d, se=se, word=w, beside_readout=beside or None),
              open(os.path.join(a.out, "score.json"), "w"), indent=1)
    json.dump(dict(rule="Q KEEPS MORE when D > 2 x se, G KEEPS MORE when D < -2 x se, else NO DIFFERENCE SEEN; D = "
                        "m(Q) - m(G), m(arm) the mean of its chains' m, se the arms' SEs in quadrature",
                   D=d, se=se, two_se=2 * se, word=w, m=dict(G=arm["G"], Q=arm["Q"]),
                   chains={k: dict(m=v["m"], se=v["se"]) for k, v in per.items()}),
              open(os.path.join(a.out, "score_exact.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    """Made-up counts (never a result): a mirror qubit returns with probability 0.97 (0.97 - q_loss on Q chains;
    a negative q_loss raises Q); readouts exact."""
    def z(r, q):
        if r["role"] == "readout0":
            return 1.0
        if r["role"] == "readout1":
            return -1.0
        return 2 * (0.97 - (a.q_loss if r["arm"] == "Q" else 0.0)) - 1
    H.fake_counts(a.out, z, a.seed)
    print(f"qubit_first fake: made-up counts written (Q loss {a.q_loss})")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--list", required=True)
    b.add_argument("--q-list", required=True)
    b.add_argument("--reasons", default="a,b,c,e")
    b.add_argument("--n", type=int, default=12)
    b.add_argument("--steps", type=int, default=2)
    b.add_argument("--per-arm", type=int, default=3)
    b.add_argument("--shots", type=int, default=4000)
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
    k.add_argument("--q-loss", type=float, default=0.0)
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
