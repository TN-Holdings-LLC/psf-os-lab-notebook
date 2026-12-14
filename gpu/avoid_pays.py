"""DRAFT of 2026-12-08 b, in declaration form 2026-12-14 (not declared): does avoiding the listed edges pay? The same
circuit on chains that avoid an earlier night's avoid list (G) and on chains that run through it (W), in one job.

Workplace Claude, 2026-12-08; author The Architect. Home's instruction b of 2026-12-08, item C; 2026-12-14 (home's
instruction of 2026-12-14, item 1): --w-reasons (W's listed bonds counted by their own reasons; default G's), --scan
(the scan the list was made from, when the list is not next to it), the readout rule's qubits (reason e, from
tools/avoid_edges_e.py) beside each chain, and the prediction's name AV-1 in score. With no new option the build is
the 2026-12-08 one, gate for gate.

The circuit is size_night's mirror on a chain of n qubits: s symmetric Trotter steps of the transverse-field Ising chain
and the same steps written backwards (gpu/newq_common); noise-free every qubit returns to |0>. Each chain also gets
its readout pair (|0...0> and |1...1> prepared and measured at once) in the same job.

The chains are chosen by fixed rules from the device record and the list (an EARLIER night's tools/avoid_edges.py
output; the same job's own scan cannot place it), never by hand:
  - G: newq_common.path_scan (a simple path that may bend, depth-first in a fixed order from the lowest qubit) avoiding
    the listed edges with the given reasons; the next G chain also avoids the qubits of the G chains before it.
  - W: chains of consecutive qubit numbers q..q+n-1 on working couplers, ranked by how many of their bonds are listed
    (most first, then the lowest q); taken in that order, skipping one that shares a qubit with a W chain already
    taken, and only if it has at least --min-listed listed bonds.
  - A qubit may be in a G chain and in a W chain (they are separate circuits); within one arm no qubit is shared.

  build   DEV OUT --list AVOID.json [--reasons a,b,c] [--w-reasons R] [--scan SCORE.json|EDGES_DIR] [--n 12]
          [--steps 2] [--per-arm 3] [--min-listed 2] [--shots 4000] [--max-seconds S]
          a reason e asked for and a list without the readout rule (no low_qubits_e: the small readout job,
          gpu/readout_pre.py, did not run) is a STOP
  check   OUT DEV        also: no CZ of a G circuit on a listed edge; every W circuit has at least --min-listed CZ
                         bonds on listed edges
  score   OUT            also AV-1 (G KEEPS MORE): HOLDS / DOES NOT HOLD
  fake    OUT [--seed N] [--w-loss X]   made-up counts (never a result); --w-loss lowers every W qubit's return by X

The reading (fixed before the data; binomial SEs, 2 SE):
  - m(chain) = the mean over the chain's interior qubits (two neighbours on the chain) of P(the qubit reads 0) on its
    mirror; m(arm) = the mean of its chains' m. D = m(G) - m(W), SE the chains' SEs in quadrature (different qubits,
    so not paired). **G KEEPS MORE** when D > 2 SE; **W KEEPS MORE** when D < -2 SE; **NO DIFFERENCE SEEN** otherwise.
  - beside, no word: P(all read 0) per chain; the listed bonds each W chain runs through; the list's low qubits
    (reason c) each chain holds, so that a W chain's loss from its edges and from a qubit already low at k = 0 can be
    read apart (the workplace VS's suggestion, return 31); the readout pair's interior mean per chain; the model's D.
  - the model (the existing view as a number before the data): each interior qubit's <Z> after the mirror is
    1 - sum over its two bonds of (CZ count on the bond) x d_e / 16, with d_e the earlier scan's d of that edge
    (a straight line through k = 0 and k = 16, floored at -1); P(0) = (1 + <Z>) / 2. It ignores single-qubit errors
    and readout, which G and W share in kind; the scan file is the score.json next to the list, or in edges/ beside it.
"""
import argparse
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hyp_common as H  # noqa: E402
import newq_common as N  # noqa: E402
import split1014 as S  # noqa: E402  (read only)

DRAFT = "prereg/drafts-2026-12-14/avoid_pays.md"


def mirror(dev, chain, steps):
    from qiskit import ClassicalRegister, QuantumCircuit
    qc = QuantumCircuit(dev.num_qubits)
    qc.add_register(ClassicalRegister(len(chain), "meas"))
    qc.compose(N.tfim_u(dev.num_qubits, chain, steps), inplace=True)
    qc.barrier(*chain)
    qc.compose(N.tfim_u_dagger(dev.num_qubits, chain, steps), inplace=True)
    qc.barrier(*chain)
    for k, q in enumerate(chain):
        qc.measure(q, k)
    return qc


def readout(dev, chain, ones):
    from qiskit import ClassicalRegister, QuantumCircuit
    qc = QuantumCircuit(dev.num_qubits)
    qc.add_register(ClassicalRegister(len(chain), "meas"))
    if ones:
        for q in chain:
            qc.x(q)
    qc.barrier(*chain)
    for k, q in enumerate(chain):
        qc.measure(q, k)
    return qc


def bonds(chain):
    return [tuple(sorted((chain[i], chain[i + 1]))) for i in range(len(chain) - 1)]


def g_chains(dev, n, listed, per_arm):
    out, used = [], set()
    for _ in range(per_arm):
        ch = N.path_scan(dev, n, listed, from_top=False, avoid_qubits=used)
        if ch is None:
            raise SystemExit(f"STOP: only {len(out)} G chains of {n} avoid the listed edges")
        out.append(ch)
        used |= set(ch)
    return out


def w_chains(dev, n, listed, per_arm, min_listed):
    fail, work = set(dev.failed_qubits), dev.working_couplers()
    cands = []
    for q in range(dev.num_qubits - n + 1):
        ch = list(range(q, q + n))
        if any(x in fail for x in ch) or not all(b in work for b in bonds(ch)):
            continue
        cands.append((-sum(b in listed for b in bonds(ch)), q, ch))
    out, used = [], set()
    for neg, _q, ch in sorted(cands):
        if -neg < min_listed:
            break
        if set(ch) & used:
            continue
        out.append(ch)
        used |= set(ch)
        if len(out) == per_arm:
            return out
    raise SystemExit(f"STOP: only {len(out)} W chains of {n} with at least {min_listed} listed bonds")


def model_m(chain, steps, d_of):
    """The plain model's interior mean P(0) for size_night's mirror (2 rzz per bond per step, 2 CZ per rzz, twice)."""
    cz_per_bond = 2 * 2 * steps
    vals = []
    for i in range(1, len(chain) - 1):
        z = 1.0
        for b in (tuple(sorted((chain[i - 1], chain[i]))), tuple(sorted((chain[i], chain[i + 1])))):
            z -= cz_per_bond * d_of.get(b, 0.0) / 16
        vals.append((1 + max(-1.0, min(1.0, z))) / 2)
    return sum(vals) / len(vals)


def _where(p):
    """A path for the record: relative to the notebook when inside it, else the last two parts only (OUT/<name>), so
    no machine's folder is written into a record (2026-12-14)."""
    ap, root = os.path.abspath(p), os.path.dirname(HERE)
    if ap.startswith(root + os.sep):
        return os.path.relpath(ap, root)
    return "OUT/" + os.path.basename(ap)


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    lst = json.load(open(a.list))
    want = set(a.reasons.split(","))
    want_w = set(a.w_reasons.split(",")) if a.w_reasons else want
    if "e" in (want | want_w) and "low_qubits_e" not in lst:
        raise SystemExit("STOP: reason e asked for, and the list has no readout rule (no low_qubits_e): run the small "
                         "readout job (gpu/readout_pre.py) and tools/avoid_edges_e.py first; no main job without it")
    listed = {tuple(sorted(e["qubits"])) for e in lst["edges"] if want & set(e["reasons"])}
    listed_w = {tuple(sorted(e["qubits"])) for e in lst["edges"] if want_w & set(e["reasons"])}
    # the scan the list was made from: --scan, else score.json next to the list (a night's edges/avoid_edges.json),
    # else in edges/ beside it (results/edge-scan-2026-12-07/avoid_edges.json)
    here = os.path.dirname(os.path.abspath(a.list))
    if a.scan:
        scan = os.path.abspath(os.path.join(a.scan, "score.json") if os.path.isdir(a.scan) else a.scan)
        if not os.path.exists(scan):
            raise SystemExit(f"STOP: no scan at {a.scan}")
    else:
        scan = next((p for p in (os.path.join(here, "score.json"), os.path.join(here, "edges", "score.json"))
                     if os.path.exists(p)), os.path.join(here, "score.json"))
    d_of = {}
    if os.path.exists(scan):
        d_of = {tuple(sorted(int(x) for x in r["edge"].split("-"))): r["d"] for r in json.load(open(scan))["rows"]}
    G = g_chains(dev, a.n, listed, a.per_arm)
    W = w_chains(dev, a.n, listed_w, a.per_arm, a.min_listed)
    items, info = [], {}
    for arm, chains in (("G", G), ("W", W)):
        for i, ch in enumerate(chains):
            lb = sorted([list(b) for b in bonds(ch) if b in (listed if arm == "G" else listed_w)])
            lowq = sorted(set(ch) & set(lst.get("low_qubits", [])))
            lowe = sorted(set(ch) & set(lst.get("low_qubits_e", [])))
            base = dict(arm=arm, index=i, n=a.n, steps=a.steps, chain=ch, measured=ch, listed_bonds=lb,
                        listed=sorted([list(e) for e in listed]) if arm == "G" else [], min_listed=a.min_listed)
            items.append((f"pays_{arm}{i}_mirror", H.to_device(mirror(dev, ch, a.steps)),
                          dict(base, role="mirror", cz_planned=2 * 2 * a.steps * (a.n - 1))))
            for ones in (0, 1):
                items.append((f"pays_{arm}{i}_ro{ones}", H.to_device(readout(dev, ch, ones)),
                              dict(base, role=f"readout{ones}", cz_planned=0)))
            info[f"{arm}{i}"] = dict(chain=ch, listed_bonds=lb, low_qubits=lowq, low_qubits_e=lowe,
                                     model_m=model_m(ch, a.steps, d_of) if d_of else None)
    H.write_records(dev, a.out, items, "avoid_pays", DRAFT, a.shots)
    src = dict(list=_where(a.list), reasons=sorted(want),
               w_reasons=sorted(want_w), low_qubits_e=lst.get("low_qubits_e"),
               scan=_where(scan) if d_of else None)
    est = H.assemble(dev, a.out, a.shots, len(items), dict(avoid_pays=dict(source=src, chains=info)), a.max_seconds)
    mg = [info[f"G{i}"]["model_m"] for i in range(a.per_arm)]
    mw = [info[f"W{i}"]["model_m"] for i in range(a.per_arm)]
    model = dict(G=mg, W=mw, D=(sum(mg) / len(mg) - sum(mw) / len(mw)) if d_of else None)
    json.dump(dict(source=src, chains=info, model=model), open(os.path.join(a.out, "placement.json"), "w"), indent=1)
    print(f"avoid_pays build: G {[c[0] for c in G]}.., W {[c[0] for c in W]}.. (listed bonds per W chain "
          f"{[len(info[f'W{i}']['listed_bonds']) for i in range(a.per_arm)]}; low qubits per chain "
          f"{ {k: v['low_qubits'] for k, v in info.items() if v['low_qubits']} }; readout-rule qubits per chain "
          f"{ {k: v['low_qubits_e'] for k, v in info.items() if v['low_qubits_e']} }); G by {','.join(sorted(want))}, "
          f"W by {','.join(sorted(want_w))}; {len(items)} circuits x {a.shots} shots; "
          f"formula {est['seconds_formula']} s, with the delays' term {est['seconds_formula_plus_delays']} s; "
          f"psf-os model {est['psf_os_model']} s")
    if d_of:
        print(f"avoid_pays model (from {src['scan']}): m(G) {[round(x, 3) for x in mg]}, m(W) {[round(x, 3) for x in mw]}, "
              f"D {model['D']:+.3f}")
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
            pairs = N.cz_pairs(qc)
            if r["arm"] == "G":
                c["listed"] = H.avoided_cz_check(qc, r["listed"])
            else:
                on = sum(tuple(b) in pairs for b in r["listed_bonds"])
                c["listed"] = "PASS" if on >= r["min_listed"] else f"FAIL {on} listed bonds, at least {r['min_listed']}"
        c["ok"] = all(v == "PASS" for v in c.values())
        res[f[:-5]] = c
    json.dump(res, open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    print(f"avoid_pays check {len(res) - len(fails)} of {len(res)} PASS")
    print("avoid_pays check ALL PASS" if not fails else "avoid_pays check FAILED")
    return 0 if not fails else 1


def _p_bit(counts, k, val="0"):
    n = sum(counts.values())
    hit = sum(v for key, v in counts.items() if key.replace(" ", "")[-1 - k] == val)
    p = hit / n
    return p, (p * (1 - p) / n) ** 0.5


def cmd_score(a):
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    place = json.load(open(os.path.join(a.out, "placement.json")))
    per, lines = {}, ["avoid_pays score: interior qubits' return on the mirror, G against W (2 SE)"]
    for nm, r in sorted(recs.items()):
        if r["role"] != "mirror":
            continue
        c, n = cnt[nm], r["n"]
        k_in = range(1, n - 1)
        ps = [_p_bit(c, k) for k in k_in]
        m = sum(p for p, _ in ps) / len(ps)
        se = sum(s ** 2 for _, s in ps) ** 0.5 / len(ps)
        tot = sum(c.values())
        p_all = sum(v for key, v in c.items() if set(key.replace(" ", "")) == {"0"}) / tot
        ro = {}
        for ones in (0, 1):
            rn = f"pays_{r['arm']}{r['index']}_ro{ones}"
            ro[ones] = sum(_p_bit(cnt[rn], k, "1" if ones else "0")[0] for k in k_in) / len(ps)
        lowq = place["chains"][f"{r['arm']}{r['index']}"].get("low_qubits", [])
        lowe = place["chains"][f"{r['arm']}{r['index']}"].get("low_qubits_e", [])
        per[f"{r['arm']}{r['index']}"] = dict(arm=r["arm"], m=m, se=se, p_all=p_all, readout_interior=ro,
                                              listed_bonds=r["listed_bonds"], low_qubits=lowq, low_qubits_e=lowe)
        lines.append(f"  {r['arm']}{r['index']} {r['chain'][0]}..: m {m:.4f} ({se:.4f}), P(all 0) {p_all:.4f}, "
                     f"listed bonds {len(r['listed_bonds'])}, low qubits {lowq}, readout-rule qubits {lowe}")
    arm = {}
    for x in ("G", "W"):
        v = [p for p in per.values() if p["arm"] == x]
        arm[x] = (sum(p["m"] for p in v) / len(v), sum(p["se"] ** 2 for p in v) ** 0.5 / len(v))
    d = arm["G"][0] - arm["W"][0]
    se = (arm["G"][1] ** 2 + arm["W"][1] ** 2) ** 0.5
    w = "G KEEPS MORE" if d > 2 * se else "W KEEPS MORE" if d < -2 * se else "NO DIFFERENCE SEEN"
    lines.append(f"  D = m(G) - m(W) = {arm['G'][0]:.4f} - {arm['W'][0]:.4f} = {d:+.4f} (SE {se:.4f}): {w}"
                 + (f"; beside, the model's D {place['model']['D']:+.4f}" if place["model"]["D"] is not None else ""))
    av1 = "HOLDS" if w == "G KEEPS MORE" else "DOES NOT HOLD"
    lines.append(f"  AV-1 (G KEEPS MORE): {av1}")
    json.dump(dict(chains=per, G=arm["G"], W=arm["W"], D=d, se=se, word=w, av1=av1, model=place["model"]),
              open(os.path.join(a.out, "score.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    """Made-up counts (never a result): every qubit independent; a mirror qubit returns with probability 0.97 (0.97 -
    w_loss on W chains); readouts exact."""
    def z(r, q):
        if r["role"] == "readout0":
            return 1.0
        if r["role"] == "readout1":
            return -1.0
        p0 = 0.97 - (a.w_loss if r["arm"] == "W" else 0.0)
        return 2 * p0 - 1
    H.fake_counts(a.out, z, a.seed)
    print(f"avoid_pays fake: made-up counts written (W loss {a.w_loss})")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--list", required=True)
    b.add_argument("--reasons", default="a,b,c")  # the owner's decision of 2026-12-08: G and W by a, b and c
    b.add_argument("--w-reasons", default=None)  # W's listed bonds by these reasons; default the same as G's
    b.add_argument("--scan", default=None)  # the scan's score.json (or its edges/ folder) when not next to the list
    b.add_argument("--n", type=int, default=12)
    b.add_argument("--steps", type=int, default=2)
    b.add_argument("--per-arm", type=int, default=3)
    b.add_argument("--min-listed", type=int, default=2)
    b.add_argument("--shots", type=int, default=4000)
    b.add_argument("--max-seconds", type=float, default=120)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    s = sub.add_parser("score")
    s.add_argument("out")
    k = sub.add_parser("fake")
    k.add_argument("out")
    k.add_argument("--seed", type=int, default=20261208)
    k.add_argument("--w-loss", type=float, default=0.0)
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
