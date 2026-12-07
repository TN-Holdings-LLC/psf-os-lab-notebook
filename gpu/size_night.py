"""Question 2 of 2026-12-07 g (DRAFT, not declared): does a qubit lose more in a larger register, at the same depth?

Workplace Claude, 2026-12-07; author The Architect. Home's instruction g of 2026-12-07 (the owner's decision at 14:53).

A mirror on a chain of n qubits: s symmetric Trotter steps of the transverse-field Ising chain (newq_common), then the
same steps written backwards with negated angles (newq_common.tfim_u_dagger); noise-free every qubit returns to |0>.
An interior qubit (two neighbours on the chain) takes the same gates at every n, so its own return can be compared
across n; the chain's two end qubits are left out of the word. The largest chain is also run cut into blocks of the
smallest size (the bonds between blocks left out): as many qubits driven at once as the largest n, but each connected
system only as large as the smallest n, so that a loss that comes with the register's size (more qubits driven at
once) can be told from one that comes with the size of one connected system. Each size on two arrangements (the chain scanned from
the bottom of the qubit numbers, A, and from the top, B, sharing no qubit with A), with the readout pair (|0...0> and |1...1> prepared and
measured at once) of each chain in the same job. Edges an edge-scan score marks are avoided (--edges).

  build   DEV OUT [--sizes 4,8,12,16] [--steps 2] [--edges SCORE.json | AVOID_EDGES.json] [--drop-top 0.25]
          [--reasons a,b] [--shots 4000]
          [--max-seconds S]
  check   OUT DEV
  score   OUT
  fake    OUT [--seed N] [--extra-loss X]   made-up counts (never a result): each qubit's return falls with its CZ
                                            count; --extra-loss X takes X x (n - smallest n) more from every qubit

The reading (fixed before the data; binomial SEs, 2 SE):
  - per arrangement and n > the smallest: m(n) = the mean over the interior qubits of P(the qubit reads 0);
    Delta = m(n) - m(smallest n); SAME PER QUBIT when |Delta| <= 2 SE; MORE LOSS AT LARGER n when Delta < -2 SE;
    LESS LOSS AT LARGER n when Delta > 2 SE. The interior qubits' shots are counted per qubit (their SEs added in
    quadrature over the qubits, a bound that ignores their correlation).
  - the same word for the blocks circuit, its interior qubits (two neighbours inside their block) against the
    smallest n.
  - beside, no word: the correlated part C = P(all n read 0) - the product of the n qubits' own P; the readout pair's
    mean P(read as prepared) of the interior qubits; the end qubits' returns.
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

DRAFT = "prereg/drafts-2026-12-07g/size_night.md"


def mirror(dev, chain, steps, block=None):
    from qiskit import ClassicalRegister, QuantumCircuit
    qc = QuantumCircuit(dev.num_qubits)
    qc.add_register(ClassicalRegister(len(chain), "meas"))
    qc.compose(N.tfim_u(dev.num_qubits, chain, steps, block=block), inplace=True)
    qc.barrier(*chain)
    qc.compose(N.tfim_u_dagger(dev.num_qubits, chain, steps, block=block), inplace=True)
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


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    bad, src = N.bad_edges_from(a.edges, a.drop_top, a.reasons)
    sizes = [int(x) for x in a.sizes.split(",")]
    items, chains = [], {}
    avoided = src.get("edges", [])
    for arr, top in (("A", False), ("B", True)):
        # one path of the largest n per arrangement; the smaller n are its first n qubits (the same place)
        full = N.path_scan(dev, sizes[-1], bad, from_top=top, avoid_qubits=set(chains.get(f"A{sizes[-1]}", []))
                           if top else ())
        if full is None:
            raise SystemExit(f"STOP: no chain of {sizes[-1]} for arrangement {arr} (B shares no qubit with A) after "
                             f"the dropped edges")
        for n in sizes:
            ch = full[:n]
            chains[f"{arr}{n}"] = ch
            cz = 2 * 2 * a.steps * (n - 1)
            base = dict(arrangement=arr, n=n, chain=ch, measured=ch, steps=a.steps, avoided_edges=avoided)
            items.append((f"size_{arr}_n{n}_mirror", H.to_device(mirror(dev, ch, a.steps)),
                          dict(base, role="mirror", cz_planned=cz)))
            for ones in (0, 1):
                items.append((f"size_{arr}_n{n}_ro{ones}", H.to_device(readout(dev, ch, ones)),
                              dict(base, role=f"readout{ones}", cz_planned=0)))
        n, b = sizes[-1], sizes[0]
        ch = chains[f"{arr}{n}"]
        items.append((f"size_{arr}_n{n}_blocks{b}", H.to_device(mirror(dev, ch, a.steps, block=b)),
                      dict(arrangement=arr, n=n, block=b, chain=ch, measured=ch, steps=a.steps, role="mirror_blocks",
                           avoided_edges=avoided,
                           cz_planned=2 * 2 * a.steps * len(N.bonds_of(ch, b)))))
    H.write_records(dev, a.out, items, "size_night", DRAFT, a.shots)
    est = H.assemble(dev, a.out, a.shots, len(items),
                     dict(size_night=dict(sizes=sizes, steps=a.steps, chains=chains, edges=src)), a.max_seconds)
    print(f"size_night build: sizes {sizes}, arrangement A {chains[f'A{sizes[-1]}']}, B {chains[f'B{sizes[-1]}']}; "
          f"edges {src['source']} drop_top {src.get('drop_top')} dropped {src.get('dropped')}; {len(items)} circuits x {a.shots} shots; formula "
          f"{est['seconds_formula']} s, with the delays' term {est['seconds_formula_plus_delays']} s; psf-os model "
          f"{est['psf_os_model']} s")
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
        c["avoided"] = N.avoided_check(qc, r.get("avoided_edges", []))
        small = N.on_chain(qc, r["chain"])
        want = (2 ** len(r["chain"]) - 1) if r["role"] == "readout1" else 0
        if small is None:
            c["ideal"] = "FAIL an operation off the chain"
        else:
            p = N.probs(small)
            c["ideal"] = "PASS" if abs(float(p[want]) - 1) < 1e-9 else f"FAIL P(ideal) {float(p[want]):.6f}"
        c["ok"] = all(v == "PASS" for v in c.values())
        res[f[:-5]] = c
    json.dump(res, open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    print(f"size_night check {len(res) - len(fails)} of {len(res)} PASS")
    print("size_night check ALL PASS" if not fails else "size_night check FAILED")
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
    mir = {(r["arrangement"], r["n"]): nm for nm, r in recs.items() if r["role"] == "mirror"}
    blk = {(r["arrangement"], r["n"]): nm for nm, r in recs.items() if r["role"] == "mirror_blocks"}
    sizes = sorted({n for _, n in mir})
    out, lines = {}, ["size_night score: interior qubits' own return, against the smallest n (2 SE)"]
    for (arr, n), nm in sorted(mir.items()) + [((a_, n_), v) for (a_, n_), v in sorted(blk.items())]:
        r, c = recs[nm], cnt[nm]
        b = r.get("block") or n
        k_in = [k for k in range(n) if k % b not in (0, b - 1)]
        ps = [_p_bit(c, k) for k in range(n)]
        m = sum(ps[k][0] for k in k_in) / len(k_in)
        se = sum(ps[k][1] ** 2 for k in k_in) ** 0.5 / len(k_in)
        tot = sum(c.values())
        p_all = sum(v for key, v in c.items() if set(key.replace(" ", "")) == {"0"}) / tot
        prod = 1.0
        for p, _ in ps:
            prod *= p
        ro = {}
        for ones in (0, 1):
            rn = f"size_{arr}_n{n}_ro{ones}"
            ro[ones] = sum(_p_bit(cnt[rn], k, "1" if ones else "0")[0] for k in k_in) / len(k_in)
        out[nm] = dict(arrangement=arr, n=n, interior_mean=m, se=se, ends=[ps[0][0], ps[-1][0]],
                       correlated_part=p_all - prod, p_all=p_all, readout_interior=ro)
    for (arr, n), nm in sorted(mir.items()) + [((a_, n_), v) for (a_, n_), v in sorted(blk.items())]:
        o = out[nm]
        if n == sizes[0] and nm in mir.values():
            lines.append(f"  {arr} n{n}: interior mean {o['interior_mean']:.4f} ({o['se']:.4f}), reference")
            continue
        ref = out[mir[(arr, sizes[0])]]
        d = o["interior_mean"] - ref["interior_mean"]
        se = (o["se"] ** 2 + ref["se"] ** 2) ** 0.5
        o.update(delta=d, delta_se=se, word="SAME PER QUBIT" if abs(d) <= 2 * se else
                 "MORE LOSS AT LARGER n" if d < 0 else "LESS LOSS AT LARGER n")
        lab = f"n{n} in blocks of {recs[nm]['block']}" if nm in blk.values() else f"n{n}"
        lines.append(f"  {arr} {lab}: interior mean {o['interior_mean']:.4f} ({o['se']:.4f}), Delta {d:+.4f} "
                     f"({se:.4f}): {o['word']}; beside C {o['correlated_part']:+.4f}")
    json.dump(out, open(os.path.join(a.out, "score.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def cmd_fake(a):
    """Made-up counts (never a result): every qubit independent; a mirror qubit returns with probability
    (1 + r^(its CZ count)) / 2 at the high retention, minus extra_loss x (n - smallest n); readouts exact."""
    _, rhi = N.retention_from_split_night()
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in os.listdir(runs) if f.endswith(".json")}
    nmin = min(r["n"] for r in recs.values())

    def z(r, q):
        if r["role"] == "readout0":
            return 1.0
        if r["role"] == "readout1":
            return -1.0
        i = r["chain"].index(q)
        b = r.get("block") or r["n"]
        ncz = 2 * 2 * r["steps"] * (1 if i % b in (0, b - 1) else 2)
        p0 = (1 + rhi ** ncz) / 2 - a.extra_loss * (r["n"] - nmin)
        return 2 * p0 - 1
    H.fake_counts(a.out, z, a.seed)
    print(f"size_night fake: made-up counts written (extra loss {a.extra_loss} per added qubit)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--sizes", default="4,8,12,16")
    b.add_argument("--steps", type=int, default=2)
    b.add_argument("--edges", default=None)
    b.add_argument("--drop-top", type=float, default=0.25)
    b.add_argument("--reasons", default="a,b",
                   help="with tools/avoid_edges.py's list: the reasons whose edges are avoided (a, b, c)")
    b.add_argument("--shots", type=int, default=4000)
    b.add_argument("--max-seconds", type=float, default=120)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    s = sub.add_parser("score")
    s.add_argument("out")
    k = sub.add_parser("fake")
    k.add_argument("out")
    k.add_argument("--seed", type=int, default=20261207)
    k.add_argument("--extra-loss", type=float, default=0.0)
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
