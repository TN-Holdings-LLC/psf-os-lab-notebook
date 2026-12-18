"""Draft (not declared): twirl 2, the twirl night of 2026-12-17 with a third arm, "identity".

Workplace Claude, 2026-12-18; author The Architect. Home's instruction of 2026-12-18, item 2 (d). Draft:
prereg/drafts-2026-12-18/twirl_arrow2.md. gpu/twirl_arrow.py (declared on 2026-12-17) is imported and not changed.

The identity copy of a circuit is twirl_arrow.twirled with every Pauli pair (I, I): the same insertion points and the
same merging of one-qubit gates (Optimize1qGatesDecomposition to rz, sx, x), but no Pauli. So plain -> identity
changes only how the one-qubit gates are merged (and with it the length), and identity -> twirled changes only the
Paulis. The twirled pairs are drawn exactly as twirl_arrow draws them (the same generator, seed and order), so with the
same seed and K the twirled circuits are twirl_arrow's.

Per place and per k = 1..K, six circuits in this order: F plain, B plain, F identity, B identity, F twirled k,
B twirled k.

  build  DEV OUT --chains-from MANIFEST.json [--beside-list LIST.json ...] [--steps 2] [--k 16] [--shots 500]
         [--seed 20261217]
  check  OUT DEV
  score  OUT [--readout PRE/readout.json]
  fake   OUT [--seed N] [--tilt T] [--tilt-identity T1] [--tilt-twirled T2]

The reading (in the draft): TW-1 and TW-2 as on 2026-12-17 (plain against twirled); beside, declared before the data:
the changes plain -> twirled and identity -> twirled of P_F and P_B; the third arm's word is a candidate for the owner
(printed as "candidate", not a word of a declaration). With K >= 32 a beside line: the blocks' D against the number of
CZ in the block whose Pauli pair holds an X or Y (a letter that turns a Z error's sign).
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
import twirl_arrow as TA  # noqa: E402  (declared 2026-12-17; imported, not changed)

DRAFT = "prereg/drafts-2026-12-18/twirl_arrow2.md"
ARMS = ("plain", "identity", "twirled")


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    rec_chains = None
    for v in json.load(open(a.chains_from)).values():
        if isinstance(v, dict) and isinstance(v.get("chains"), dict):
            rec_chains = v["chains"]
    if not rec_chains or set(rec_chains) != {"A", "B"}:
        raise SystemExit(f"STOP: no chains A and B in {a.chains_from}")
    fail = set(dev.failed_qubits)
    work = {tuple(sorted(e)) for e in dev.working_couplers()}
    for pl, ch in rec_chains.items():
        off = [q for q in ch if q in fail] + [b for b in zip(ch, ch[1:]) if tuple(sorted(b)) not in work]
        if off:
            raise SystemExit(f"STOP: place {pl} from {a.chains_from} is not usable on this record: {off}")
    src = dict(source=None, chains_from=os.path.relpath(os.path.abspath(a.chains_from), os.path.dirname(HERE)))
    steps = [int(x) for x in a.steps.split(",")]
    rng = np.random.default_rng(a.seed)
    items, chains, i = [], {}, 0
    for place in ("A", "B"):
        ch = list(rec_chains[place])
        chains[place] = ch
        for s in steps:
            plain = {f: H.to_device(AN.pair(dev, ch, s, f)) for f in ("F", "B")}
            ncz = 2 * 2 * s * (a.n - 1)
            for k in range(1, a.k + 1):
                pairs = [(TA.PAULIS[u], TA.PAULIS[v]) for u, v in rng.integers(0, 4, size=(ncz, 2))]
                ident = [("I", "I")] * ncz
                for arm in ARMS:
                    for f in ("F", "B"):
                        qc = plain[f] if arm == "plain" else TA.twirled(plain[f], ident if arm == "identity" else pairs)
                        items.append((f"tw2_{i:03d}_{place}_s{s}_k{k}_{arm}_{f}", qc,
                                      dict(place=place, steps=s, k=k, arm=arm, first=f, chain=ch, measured=ch,
                                           avoided_edges=[], cz_planned=ncz,
                                           paulis="".join(p + q for p, q in pairs) if arm == "twirled" else None)))
                        i += 1
    H.write_records(dev, a.out, items, "twirl_arrow2", DRAFT, a.shots)
    est = H.assemble(dev, a.out, a.shots, len(items),
                     dict(twirl_arrow2=dict(steps=steps, k=a.k, seed=a.seed, chains=chains, edges=src)), a.max_seconds)
    for lp in a.beside_list or []:
        lst = json.load(open(lp))
        for pl, ch in chains.items():
            bonds = {tuple(sorted(b)) for b in zip(ch, ch[1:])}
            hit = [(e["edge"], e["reasons"]) for e in lst.get("edges", []) if tuple(sorted(e["qubits"])) in bonds]
            lows = {k: sorted(set(ch) & set(lst.get(k, []))) for k in ("low_qubits", "low_qubits_e") if k in lst}
            print(f"beside (place not changed): {os.path.basename(os.path.dirname(os.path.abspath(lp)))}/"
                  f"{os.path.basename(lp)} on place {pl}: listed bonds {hit or 'none'}; "
                  + "; ".join(f"{k} on the chain {v or 'none'}" for k, v in lows.items()))
    print(f"twirl_arrow2 build: places A {chains['A']} and B {chains['B']} ({a.n} qubits), steps {steps}, K {a.k}, "
          f"seed {a.seed}; arms {', '.join(ARMS)}; {len(items)} circuits x {a.shots} shots; formula "
          f"{est['seconds_formula']} s, with the delays' term {est['seconds_formula_plus_delays']} s; psf-os model "
          f"{est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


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
    seen_plain = set()
    for (pl, s, k, arm, f), nm in by.items():
        if f != "F":
            continue
        other = by[(pl, s, k, arm, "B")]
        if arm == "plain":
            same_ops = info[nm]["ops"] == info[other]["ops"]
            same_len = info[nm]["length_dt"] is not None and info[nm]["length_dt"] == info[other]["length_dt"]
            for x in (nm, other):
                res[x]["pair_gates"] = "PASS" if same_ops else "FAIL"
                res[x]["pair_length"] = "PASS" if same_len else "FAIL"
            seen_plain.add((pl, s, k))
        else:
            for x, ff in ((nm, "F"), (other, "B")):
                pn = by[(pl, s, k, "plain", ff)]
                if x in small and pn in small:
                    res[x]["same_operation_as_plain"] = "PASS" if TA.same_action(small[x], small[pn]) else "FAIL"
    for k, c in res.items():
        c["ok"] = all(v == "PASS" for v in c.values())
    beside, len_diff = {}, []
    for (pl, s, k, arm, f), nm in by.items():
        if arm == "identity":
            tn, pn = by[(pl, s, k, "twirled", f)], by[(pl, s, k, "plain", f)]
            beside[nm] = dict(length_dt=info[nm]["length_dt"], twirled_length_dt=info[tn]["length_dt"],
                              plain_length_dt=info[pn]["length_dt"])
            if info[nm]["length_dt"] != info[tn]["length_dt"]:
                len_diff.append((nm, info[nm]["length_dt"], tn, info[tn]["length_dt"]))
    json.dump(dict(results=res, gates_and_lengths=info, identity_beside=beside,
                   identity_length_not_twirled=len_diff),
              open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    li = [b["length_dt"] for b in beside.values()]
    lt = [b["twirled_length_dt"] for b in beside.values()]
    lp = [b["plain_length_dt"] for b in beside.values()]
    if beside:
        print(f"lengths (dt): plain {min(lp)} .. {max(lp)}, identity {min(li)} .. {max(li)}, twirled {min(lt)} .. "
              f"{max(lt)}; identity = twirled in length on {len(beside) - len(len_diff)} of {len(beside)} circuits")
    for d in len_diff[:10]:
        print(f"  identity length {d[1]} dt ({d[0]}) differs from twirled {d[3]} dt ({d[2]})")
    print(f"twirl_arrow2 check {len(res) - len(fails)} of {len(res)} PASS")
    print("twirl_arrow2 check ALL PASS" if not fails else "twirl_arrow2 check FAILED")
    return 0 if not fails else 1


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    by = {(r["place"], r["steps"], r["k"], r["arm"], r["first"]): nm for nm, r in recs.items()}
    out = {}
    lines = ["twirl_arrow2 score: D = P_F(all 0) - P_B(all 0), mean over the K blocks, SE = spread / sqrt(K)"]
    for pl, s in sorted({(k[0], k[1]) for k in by}):
        ks = sorted({k[2] for k in by if k[0] == pl and k[1] == s})
        row = {}
        for arm in ARMS:
            v = [TA.block_d(cnt, recs, by, pl, s, k, arm) for k in ks]
            d = np.array([f - b for f, b in v])
            pf, pb = np.array([f for f, _ in v]), np.array([b for _, b in v])
            row[arm] = dict(p_F=float(pf.mean()), p_B=float(pb.mean()), D=float(d.mean()),
                            se=float(d.std(ddof=1) / math.sqrt(len(d))),
                            se_F=float(pf.std(ddof=1) / math.sqrt(len(pf))), se_B=float(pb.std(ddof=1) / math.sqrt(len(pb))),
                            blocks=[float(x) for x in d])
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
        di, si = row["identity"]["D"], row["identity"]["se"]
        # candidate words for the third arm ([OWNER]; not declared)
        c_len = "MERGING MOVES D" if abs(di - dp) > 2 * math.hypot(si, sp) else "MERGING DOES NOT MOVE D"
        c_tw = "PAULIS MOVE D" if abs(dt_ - di) > 2 * math.hypot(st_, si) else "PAULIS DO NOT MOVE D"
        ch = {}
        for frm in ("plain", "identity"):
            ch[f"{frm}_to_twirled"] = {x: dict(change=row["twirled"][f"p_{x}"] - row[frm][f"p_{x}"],
                                               se=math.hypot(row["twirled"][f"se_{x}"], row[frm][f"se_{x}"]))
                                       for x in ("F", "B")}
        out[f"{pl}_s{s}"] = dict(place=pl, steps=s, **{arm: row[arm] for arm in ARMS}, diff=dt_ - dp, se_diff=sdiff,
                                 word_TW1=w1, word_TW2=w2, beside_changes=ch,
                                 candidate_TW3=dict(plain_vs_identity=c_len, identity_vs_twirled=c_tw))
        lines.append(f"  {pl} s{s}: plain D {dp:+.4f} ({sp:.4f}): {w1}; twirled D {dt_:+.4f} ({st_:.4f}); "
                     f"twirled - plain {dt_ - dp:+.4f} ({sdiff:.4f}): {w2}")
        lines.append(f"    beside (declared, no word): identity D {di:+.4f} ({si:.4f}); P_F plain {row['plain']['p_F']:.4f}, "
                     f"identity {row['identity']['p_F']:.4f}, twirled {row['twirled']['p_F']:.4f}; P_B plain "
                     f"{row['plain']['p_B']:.4f}, identity {row['identity']['p_B']:.4f}, twirled {row['twirled']['p_B']:.4f}")
        for frm in ("plain", "identity"):
            c = ch[f"{frm}_to_twirled"]
            lines.append(f"    beside (declared, no word): {frm} -> twirled: P_F {c['F']['change']:+.4f} ({c['F']['se']:.4f}), "
                         f"P_B {c['B']['change']:+.4f} ({c['B']['se']:.4f})")
        lines.append(f"    candidate ([OWNER], not a word): plain vs identity: {c_len}; identity vs twirled: {c_tw}")
        if len(ks) >= 32:
            nxy = []
            for k in ks:
                pz = recs[by[(pl, s, k, "twirled", "F")]]["paulis"]
                nxy.append(sum(1 for j in range(0, len(pz), 2) if set(pz[j:j + 2]) & {"X", "Y"}))
            dblk = np.array(row["twirled"]["blocks"])
            r = float(np.corrcoef(nxy, dblk)[0, 1]) if np.std(nxy) > 0 and np.std(dblk) > 0 else float("nan")
            out[f"{pl}_s{s}"]["beside_paulis"] = dict(n_cz_with_x_or_y=nxy, r=r)
            lines.append(f"    beside, no word (K = {len(ks)}): the twirled blocks' D against the number of CZ with an X "
                         f"or Y in its pair ({min(nxy)} .. {max(nxy)}): r = {r:+.3f}")
    if a.readout:
        q = json.load(open(a.readout))["qubits"]
        for pl in sorted({k[0] for k in by}):
            chn = next(recs[nm]["chain"] for k, nm in by.items() if k[0] == pl)
            low = [i for i in chn if q.get(str(i)) and min(q[str(i)]["p0_given_0"], q[str(i)]["p1_given_1"]) < 0.90]
            lines.append(f"  beside, no word: {pl}: chain qubits below 0.90 in the small readout job: {low or 'none'}")
    json.dump(out, open(os.path.join(a.out, "score.json"), "w"), indent=1)
    json.dump(dict(rules=TA.EXACT_RULES, places=out), open(os.path.join(a.out, "score_exact.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    """Made-up counts (never a result), as twirl_arrow fake, with a tilt per arm on the F mirrors."""
    _, rhi = N.retention_from_split_night()
    tilt = dict(plain=a.tilt, identity=a.tilt_identity, twirled=a.tilt_twirled)

    def z(r, q):
        i, n = r["chain"].index(q), len(r["chain"])
        ncz = 2 * 2 * r["steps"] * (1 if i in (0, n - 1) else 2)
        p0 = (1 + rhi ** ncz) / 2 - (tilt[r["arm"]] / n if r["first"] == "F" else 0.0)
        return 2 * p0 - 1
    H.fake_counts(a.out, z, a.seed)
    print(f"twirl_arrow2 fake: made-up counts written (tilt plain {a.tilt}, identity {a.tilt_identity}, "
          f"twirled {a.tilt_twirled})")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--n", type=int, default=12)
    b.add_argument("--steps", default="2")
    b.add_argument("--k", type=int, default=16)
    b.add_argument("--seed", type=int, default=20261217)
    b.add_argument("--chains-from", required=True)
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
    k.add_argument("--tilt-identity", type=float, default=0.0)
    k.add_argument("--tilt-twirled", type=float, default=0.0)
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
