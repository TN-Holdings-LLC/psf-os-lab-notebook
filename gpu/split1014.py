"""Draft 1 of 2026-12-04 (not declared): where do physical 101 to 104 on ibm_fez lose their signal?

Workplace Claude, 2026-12-04; author The Architect. Home's instruction 2026-12-04b, draft 1, on the home VS's factor
plan with home Claude's DD control. A small job on four qubits of ibm_fez (physical 101, 102, 103, 104, the chain
100-101-102-103-104-105 with 101-116, 96-103 and 105-117 beside it); every circuit is written directly in the
device's gates (cz, rz, sx, x, delay, measure, barrier) on physical qubits and sent as written (psf-os sends without
transpiling; SamplerV2's DD and twirling stay off).

  facts   BASE                          the t = 4 |0> mirror of each arm in a build5 folder: per qubit 101-104 the CZ
                                        count, the busy and idle dt, and the span from its first operation to its
                                        measurement (the waiting length the draft's tau is taken from)
  build   DEV OUT --tau-ref DT [--k 0,2,4,8] [--shots 4000] [--base BASE]
          DEV is the device record (daily_fetch's OUT/fetch_in/<dev>/dev). Writes OUT/runs/<name>.json and .qpy (one
          circuit per record) and OUT/job by psf_os.job.assemble (names sorted). With --base, the t = 4 |0> mirrors of
          that build5 folder must hold 101 to 104 (copy drow 4) or the build stops.
  check   OUT DEV                       (also run at the end of build)

The circuits (tau_M = --tau-ref, the t = 4 |0> mirror's waiting length from `facts`; every delay in dt):
  A   waits alone: 101-104 prepared in |0> or |1> (x), a delay of tau, measured at once; tau = 0, tau_M / 2, tau_M,
      2 tau_M. 2 states x 4 tau = 8 circuits. Relaxation during the wait moves only |1> toward |0>.
  A'  a superposition waiting, without and with DD: sx, a wait of tau_M, then sx-dagger (written rz(pi) sx rz(pi))
      and measure; ideal |0>. Without DD the wait is one delay; with DD it is d X d' X d filling tau_M exactly
      (spacing 1/4, 1/2, 1/4 of the free time, as gpu/ohm_ruler_dd.py's block). 2 circuits.
  B   CZ alone, at a fixed length: on one edge (101-102, 102-103, 103-104), both ends in superposition (sx), k CZ
      (barriers between them), sx-dagger, measure; ideal |00> for every even k. A delay of (K_MAX - k) x the edge's CZ
      length on both ends before the CZ keeps every B circuit of an edge as long as its k = K_MAX one: the wait is the
      same, only the CZ count changes. 3 edges x 4 k = 12 circuits.
  B'  neighbours' state: B at k = 8 with every coupled neighbour of the edge's two ends (outside the edge) in |0> or
      |1> (x at the start; the neighbours are measured too). 3 edges x 2 = 6 circuits.
  C   readout: 101-104 prepared as 0000, 1111, 0101, 1010 (x) and measured at once. 4 circuits.

check, for every circuit: only cz, rz, sx, x, delay, measure, barrier; the CZ count is the planned one (k in B, 8 in
B', 0 elsewhere: nothing removed a pair); every B circuit of an edge is as long as its k = 8 one (as late as possible
with the record's instruction lengths); every delay on the device's time grid (psf_os.job.delay_grid_problems) and at
least min_length; the qubits are the planned ones, every edge used is a working coupler and no qubit used is failed;
without noise each circuit gives its ideal outcome with probability 1 (Clifford circuits, the active qubits only, a
state vector).

Reads only the device record's couplers, failed lists and instruction lengths (Device.timing, allowed since
2026-11-23); no error number. Uses gpu/ohm_ruler_dd.py's scheduling helpers read only.
"""
import argparse
import gzip
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ohm_ruler_dd as D  # noqa: E402  (read only: durations_of, alap_times, _dur, block)

QUBITS = [101, 102, 103, 104]
EDGES = [(101, 102), (102, 103), (103, 104)]
GATES = {"cz", "rz", "sx", "x", "delay", "measure", "barrier"}
K_MAX = 16  # the owner, 2026-12-04: k up to 16 (the mirrors hold 12 to 36 CZ per qubit)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_dev(path):
    from psf_os import device as Dv
    return Dv.Device.load(path)


def cz_len(dev, a, b):
    du = dev.timing["durations"]["cz"]
    return int(du.get(f"{a},{b}", du.get(f"{b},{a}")))


def neighbours(dev, edge):
    """Every qubit coupled to one of the edge's ends, outside the edge (sorted)."""
    a, b = edge
    out = set()
    for x, y in dev.couplers:
        for u, v in ((x, y), (y, x)):
            if u in (a, b) and v not in (a, b):
                out.add(v)
    return sorted(out)


def sxdg(qc, q):
    """sx-dagger in the device's gates, rz(pi) sx rz(pi) (equal up to a global phase)."""
    from math import pi
    qc.rz(pi, q)
    qc.sx(q)
    qc.rz(pi, q)


def plan(dev, tau_ref, ks):
    """[(name, kind, circuit, ideal {qubit: bit}, planned CZ count)]."""
    from qiskit import ClassicalRegister, QuantumCircuit
    from qiskit.circuit import Delay
    n = dev.num_qubits
    pulse = int(dev.timing["durations"]["x"][str(QUBITS[0])])
    min_len = int(dev.timing["constraints"].get("min_length") or 0)
    out = []

    def new(measured):
        qc = QuantumCircuit(n)
        qc.add_register(ClassicalRegister(len(measured), "meas"))
        return qc

    def measure(qc, measured):
        qc.barrier(*measured)
        for k, q in enumerate(measured):
            qc.measure(q, k)

    taus = [0, tau_ref // 2, tau_ref, 2 * tau_ref]
    for s in (0, 1):
        for i, tau in enumerate(taus):
            qc = new(QUBITS)
            if s:
                qc.x(QUBITS)
            qc.barrier(*QUBITS)
            if tau:
                for q in QUBITS:
                    qc.append(Delay(tau, "dt"), [q])
            measure(qc, QUBITS)
            out.append((f"a_wait_s{s}_tau{i}", "A", qc, {q: s for q in QUBITS}, 0))
    for dd in (0, 1):
        qc = new(QUBITS)
        qc.sx(QUBITS)
        qc.barrier(*QUBITS)
        for q in QUBITS:
            if not dd:
                qc.append(Delay(tau_ref, "dt"), [q])
            else:
                b = D.block("xx", tau_ref - 2 * pulse, min_len)
                if b is None:
                    raise SystemExit(f"STOP: tau_ref {tau_ref} dt is too short for X X with min_length {min_len}")
                for item in b:
                    if item[0] == "delay":
                        qc.append(Delay(item[1], "dt"), [q])
                    else:
                        qc.x(q)
        qc.barrier(*QUBITS)
        for q in QUBITS:
            sxdg(qc, q)
        measure(qc, QUBITS)
        out.append((f"a2_plus_{'dd' if dd else 'nodd'}", "A'", qc, {q: 0 for q in QUBITS}, 0))
    for a, b in EDGES:
        L = cz_len(dev, a, b)
        for k in ks:
            qc = new([a, b])
            qc.sx([a, b])
            pad = (K_MAX - k) * L
            if pad:
                qc.append(Delay(pad, "dt"), [a])
                qc.append(Delay(pad, "dt"), [b])
            for j in range(k):
                qc.barrier(a, b)
                qc.cz(a, b)
            qc.barrier(a, b)
            sxdg(qc, a)
            sxdg(qc, b)
            measure(qc, [a, b])
            out.append((f"b_cz_{a}_{b}_k{k}", "B", qc, {a: 0, b: 0}, k))
        nb = neighbours(dev, (a, b))
        for s in (0, 1):
            meas = [a, b] + nb
            qc = new(meas)
            if s:
                qc.x(nb)
            qc.sx([a, b])
            for j in range(K_MAX):
                qc.barrier(a, b)
                qc.cz(a, b)
            qc.barrier(a, b)
            sxdg(qc, a)
            sxdg(qc, b)
            measure(qc, meas)
            ideal = {a: 0, b: 0}
            ideal.update({q: s for q in nb})
            out.append((f"b2_nb_{a}_{b}_s{s}", "B'", qc, ideal, K_MAX))
    for pat in ("0000", "1111", "0101", "1010"):
        qc = new(QUBITS)
        ones = [q for q, c in zip(QUBITS, pat) if c == "1"]
        if ones:
            qc.x(ones)
        measure(qc, QUBITS)
        out.append((f"c_readout_{pat}", "C", qc, {q: int(c) for q, c in zip(QUBITS, pat)}, 0))
    return out


def measured_of(qc):
    m = {}
    for x in qc.data:
        if x.operation.name == "measure":
            m[qc.find_bit(x.clbits[0]).index] = qc.find_bit(x.qubits[0]).index
    return [m[k] for k in sorted(m)]


def ideal_prob(qc, ideal):
    """Probability, without noise, of the ideal outcome on the measured qubits (active qubits only, a state vector)."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    act = sorted({qc.find_bit(q).index for x in qc.data if x.operation.name not in ("barrier",) for q in x.qubits})
    pos = {q: i for i, q in enumerate(act)}
    small = QuantumCircuit(len(act))
    for x in qc.data:
        nm = x.operation.name
        if nm in ("barrier", "measure", "delay"):
            continue
        small.append(x.operation, [pos[qc.find_bit(q).index] for q in x.qubits])
    p = Statevector(small).probabilities_dict()
    meas = measured_of(qc)
    want = {pos[q]: ideal[q] for q in meas}
    return sum(v for key, v in p.items() if all(int(key[len(act) - 1 - i]) == b for i, b in want.items()))


def check_one(name, kind, qc, ideal, cz_planned, dev, du, lengths):
    from psf_os.job import delay_grid_problems
    r = {}
    bad = sorted({x.operation.name for x in qc.data} - GATES)
    r["gates"] = "PASS" if not bad else f"FAIL {bad}"
    cz = sum(1 for x in qc.data if x.operation.name == "cz")
    r["cz_count"] = "PASS" if cz == cz_planned else f"FAIL {cz} CZ, planned {cz_planned}"
    grid = delay_grid_problems([qc], dev.timing)
    r["grid"] = "PASS" if not grid else f"FAIL {grid[:2]}"
    used = sorted({qc.find_bit(q).index for x in qc.data if x.operation.name != "barrier" for q in x.qubits})
    pairs = {tuple(sorted(qc.find_bit(q).index for q in x.qubits)) for x in qc.data if x.operation.name == "cz"}
    working = dev.working_couplers()
    probs = [q for q in used if q in set(dev.failed_qubits)] + [p for p in pairs if p not in working]
    r["qubits"] = "PASS" if not probs and set(measured_of(qc)) == set(ideal) else f"FAIL {probs or used}"
    try:
        _, _, total = D.alap_times(qc, du)
    except Exception as e:  # a gate with no length in the record (the gates check fails too)
        r["schedule"] = f"FAIL {type(e).__name__}"
        total = -1
    lengths[name] = int(total)
    if kind == "B":
        ref = name.rsplit("_k", 1)[0] + f"_k{K_MAX}"
        r["same_length"] = "PASS" if ref not in lengths or lengths[ref] == total else \
            f"FAIL {total} dt, k = {K_MAX}: {lengths[ref]} dt"
    p = ideal_prob(qc, ideal)
    r["ideal"] = "PASS" if abs(p - 1) < 1e-9 else f"FAIL p = {p:.6f}"
    r["ok"] = all(v == "PASS" for v in r.values())
    return r



def _counts_by_name(out):
    """{name: {bitstring: count}} from OUT/job/raw_counts.json, through the manifest's pubs and cells."""
    import ast
    job = os.path.join(out, "job")
    man = json.load(open(os.path.join(job, "manifest.json")))
    raw = json.load(open(os.path.join(job, "raw_counts.json")))
    cell_name = {c["cell"]: c["name"] for c in man["cells"]}
    res = {}
    for row in raw["rows"]:
        i = int(row["pub"])
        c = row["counts"]
        c = ast.literal_eval(c) if isinstance(c, str) else c
        res[cell_name[man["pubs"][i]["cell"]]] = {k: int(v) for k, v in c.items()}
    return res


def _z(counts, measured, q):
    """<Z> of physical qubit q (P0 - P1) and its binomial SE; clbit k holds measured[k], rightmost character = clbit 0."""
    k = measured.index(q)
    n = sum(counts.values())
    n1 = sum(v for key, v in counts.items() if key[len(key) - 1 - k] == "1")
    z = (n - 2 * n1) / n
    return z, ((1 - z * z) / n) ** 0.5


def _word(d, se, pos, neg, none):
    if d > 2 * se:
        return pos
    if neg and d < -2 * se:
        return neg
    return none


def cmd_score(a):
    """The declaration's beside questions, read by its rules (2 SE, binomial SEs, written before the data)."""
    cnt = _counts_by_name(a.out)
    meas = {n: json.load(open(os.path.join(a.out, "runs", n + ".json")))["measured"] for n in cnt}
    Z = lambda n, q: _z(cnt[n], meas[n], q)  # noqa: E731
    ks = json.load(open(os.path.join(a.out, "job", "manifest.json")))["split1014"]["k"]
    kmax = max(ks)
    out, lines = {}, []
    # SQ-A, waits: |1> at 2 tau_M minus at tau = 0; |0> must stay within 2 SE
    lines.append("SQ-A, waits (|1>: <Z> at 2 tau_M minus at tau = 0; |0> the same, which must stay within 2 SE)")
    out["SQ_A"] = {}
    for q in QUBITS:
        z10, s10 = Z("a_wait_s1_tau0", q)
        z13, s13 = Z("a_wait_s1_tau3", q)
        z00, s00 = Z("a_wait_s0_tau0", q)
        z03, s03 = Z("a_wait_s0_tau3", q)
        d1, e1 = z13 - z10, (s10 ** 2 + s13 ** 2) ** 0.5
        d0, e0 = z03 - z00, (s00 ** 2 + s03 ** 2) ** 0.5
        w = "NOT READ" if abs(d0) > 2 * e0 else _word(d1, e1, "MOVES WITH THE WAIT", None, "NO MOVE SEEN")
        out["SQ_A"][str(q)] = dict(d1=d1, se1=e1, d0=d0, se0=e0, word=w,
                                   z1=[Z(f"a_wait_s1_tau{i}", q)[0] for i in range(4)],
                                   z0=[Z(f"a_wait_s0_tau{i}", q)[0] for i in range(4)])
        lines.append(f"  q{q}: |1> {d1:+.4f} (SE {e1:.4f}); |0> {d0:+.4f} (SE {e0:.4f}): {w}")
    # SQ-B, CZ at a fixed length: mean over the two ends of <Z> at k = 0 minus at k = kmax
    lines.append(f"SQ-B, CZ at a fixed length (mean over the edge's two ends of <Z> at k = 0 minus at k = {kmax})")
    out["SQ_B"] = {}
    for x, y in EDGES:
        ds, es = [], []
        for q in (x, y):
            za, sa = Z(f"b_cz_{x}_{y}_k0", q)
            zb, sb = Z(f"b_cz_{x}_{y}_k{kmax}", q)
            ds.append(za - zb)
            es.append((sa ** 2 + sb ** 2) ** 0.5)
        d, e = sum(ds) / 2, (es[0] ** 2 + es[1] ** 2) ** 0.5 / 2
        w = _word(d, e, "FALLS WITH CZ", None, "NO FALL SEEN")
        curve = {str(k): [Z(f"b_cz_{x}_{y}_k{k}", q)[0] for q in (x, y)] for k in ks}
        out["SQ_B"][f"{x}-{y}"] = dict(d=d, se=e, word=w, z_by_k=curve)
        lines.append(f"  {x}-{y}: {d:+.4f} (SE {e:.4f}): {w}")
    # SQ-A', DD acts: with DD minus without, per qubit and pooled over the four (pair by pair, the same qubit)
    lines.append("SQ-A', DD acts (<Z> with DD minus without; pooled SE = quadrature / 4)")
    ds, es, out["SQ_A2"] = [], [], {}
    for q in QUBITS:
        zd, sd = Z("a2_plus_dd", q)
        zn, sn = Z("a2_plus_nodd", q)
        d, e = zd - zn, (sd ** 2 + sn ** 2) ** 0.5
        ds.append(d)
        es.append(e)
        w = _word(d, e, "RAISED BY DD", "LOWERED BY DD", "NO CHANGE SEEN")
        out["SQ_A2"][str(q)] = dict(dd=zd, nodd=zn, d=d, se=e, word=w)
        lines.append(f"  q{q}: no DD {zn:+.4f}, DD {zd:+.4f}, difference {d:+.4f} (SE {e:.4f}): {w}")
    d, e = sum(ds) / 4, sum(x * x for x in es) ** 0.5 / 4
    w = _word(d, e, "RAISED BY DD", "LOWERED BY DD", "NO CHANGE SEEN")
    out["SQ_A2"]["pooled"] = dict(d=d, se=e, word=w)
    lines.append(f"  pooled: {d:+.4f} (SE {e:.4f}): {w}")
    # the reading table (written before the data): any qubit MOVES x any edge FALLS
    a_any = any(v["word"] == "MOVES WITH THE WAIT" for v in out["SQ_A"].values())
    a_nr = any(v["word"] == "NOT READ" for v in out["SQ_A"].values())
    b_any = any(v["word"] == "FALLS WITH CZ" for v in out["SQ_B"].values())
    row = {(True, False): "cause 2, relaxation in the waits", (False, True): "cause 1 on the edge(s) that fall",
           (True, True): "both; their shares from the slopes (beside)",
           (False, False): "neither: crosstalk or leakage (look at B')"}[(a_any, b_any)]
    out["table"] = dict(any_moves=a_any, any_not_read=a_nr, any_falls=b_any, points_to=row)
    lines.append(f"reading table: SQ-A any MOVES {a_any} (any NOT READ {a_nr}), SQ-B any FALLS {b_any} -> {row}")
    # beside, no word: B' (neighbours |1> minus |0>, mean over the edge's ends), C (readout)
    out["beside"] = {"B2": {}, "C": {}}
    lines.append("beside (no word): B' neighbours |1> minus |0> at k = K_MAX, mean over the edge's ends; C readout")
    for x, y in EDGES:
        d = sum(Z(f"b2_nb_{x}_{y}_s1", q)[0] - Z(f"b2_nb_{x}_{y}_s0", q)[0] for q in (x, y)) / 2
        out["beside"]["B2"][f"{x}-{y}"] = d
        lines.append(f"  B' {x}-{y}: {d:+.4f}")
    for q in QUBITS:
        p0 = (1 + Z("c_readout_0000", q)[0]) / 2
        p1 = (1 - Z("c_readout_1111", q)[0]) / 2
        out["beside"]["C"][str(q)] = dict(p0_given_0000=p0, p1_given_1111=p1)
        lines.append(f"  C q{q}: P(0 | 0000) {p0:.4f}, P(1 | 1111) {p1:.4f}")
    json.dump(out, open(os.path.join(a.out, "score.json"), "w"), indent=1)
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

def cmd_facts(a):
    from qiskit import qpy
    from psf_os import device as Dv
    base = a.base
    dev = Dv.Device.load(a.dev) if a.dev else None
    out = {}
    for arm in ("A0", "A1", "A2"):
        f = os.path.join(base, "runs", f"p2d_{arm}_t4_L_s00_mirror")
        r = json.load(open(f + ".json"))
        labels = r.get("labels", [])
        qf = f + ".qpy.gz" if os.path.exists(f + ".qpy.gz") else f + ".qpy"
        c = qpy.load(gzip.open(qf) if qf.endswith(".gz") else open(qf, "rb"))[0]
        du = D.durations_of(dev)
        dag, st, total = D.alap_times(c, du)
        per = {}
        for q in QUBITS:
            per[q] = dict(cz=0, busy=0, first=None, measure=None)
        for nd in dag.op_nodes():
            if nd.op.name == "barrier":
                continue
            d = D._dur(du, nd, dag)
            for x in nd.qargs:
                q = dag.find_bit(x).index
                if q not in per:
                    continue
                p = per[q]
                if nd.op.name == "measure":
                    p["measure"] = st[nd]
                    continue
                p["cz"] += nd.op.name == "cz"
                p["busy"] += d
                p["first"] = st[nd] if p["first"] is None else min(p["first"], st[nd])
        for q, p in per.items():
            p["span"] = p["measure"] - p["first"]
            p["idle"] = p["span"] - p["busy"]
        out[arm] = dict(in_labels=all(q in labels for q in QUBITS), total_dt=int(total), qubits=per)
    print(json.dumps(out, indent=1))


def cmd_build(a):
    from qiskit import qpy
    from psf_os import job as J
    dev = load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    bad = [q for q in QUBITS if q in set(dev.failed_qubits)]
    miss = [e for e in EDGES if tuple(sorted(e)) not in dev.working_couplers()]
    if bad or miss:
        raise SystemExit(f"STOP: failed qubits {bad} or couplers not working {miss}: not built")
    if a.base:
        for arm in ("A0", "A1", "A2"):
            r = json.load(open(os.path.join(a.base, "runs", f"p2d_{arm}_t4_L_s00_mirror.json")))
            if not all(q in r.get("labels", []) for q in QUBITS):
                raise SystemExit(f"STOP: the {arm} t = 4 |0> mirror of {a.base} does not hold 101-104 (not copy drow 4)")
    ks = [int(x) for x in a.k.split(",")]
    if max(ks) > K_MAX or any(k % 2 for k in ks):
        raise SystemExit(f"STOP: k must be even and at most {K_MAX}")
    runs = os.path.join(a.out, "runs")
    os.makedirs(runs)
    items = plan(dev, a.tau_ref, ks)
    for name, kind, qc, ideal, cz in items:
        qf = os.path.join(runs, name + ".qpy")
        with open(qf, "wb") as fh:
            qpy.dump([qc], fh)
        rec = dict(kind="split1014", draft="prereg/drafts-2026-12-04/split_101_104.md", psfos_role="user",
                   part=kind, device=dev.name, measured=measured_of(qc), ideal={str(k): v for k, v in ideal.items()},
                   cz_planned=cz, tau_ref_dt=a.tau_ref, valid=True, shots=a.shots,
                   export=dict(qpy=name + ".qpy", circuits=1, sha256=sha256_file(qf)))
        json.dump(rec, open(os.path.join(runs, name + ".json"), "w"), indent=1)
    man = J.assemble(dev, runs, os.path.join(a.out, "job"), max_seconds=a.max_seconds,
                     extra=dict(split1014=dict(tau_ref_dt=a.tau_ref, k=ks)))
    n = len(items)
    formula = 2.6 + 0.000269 * n * a.shots
    dly = (man.get("delays") or {}).get("delay_seconds_per_shot") or 0.0
    est = dict(circuits=n, shots=a.shots, seconds_formula=round(formula, 1),
               delay_seconds_per_shot=dly, seconds_formula_plus_delays=round(formula + a.shots * dly, 1),
               psf_os_model=man["qpu_seconds_model"])
    json.dump(est, open(os.path.join(a.out, "estimate.json"), "w"), indent=1)
    print(f"split1014 build: {n} circuits x {a.shots} shots; formula {est['seconds_formula']} s, with the delays' "
          f"term {est['seconds_formula_plus_delays']} s (shots x {dly * 1e6:.2f} us); psf-os model {est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


def cmd_check(a):
    from qiskit import qpy
    dev = load_dev(a.dev)
    du = D.durations_of(dev)
    runs = os.path.join(a.out, "runs")
    names = sorted(f[:-5] for f in os.listdir(runs) if f.endswith(".json"))
    names.sort(key=lambda s: (not s.startswith("b_cz") or not s.endswith(f"_k{K_MAX}"), s))  # k = K_MAX first
    lengths, res = {}, {}
    for name in names:
        r = json.load(open(os.path.join(runs, name + ".json")))
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        ideal = {int(k): v for k, v in r["ideal"].items()}
        res[name] = check_one(name, r["part"], qc, ideal, r["cz_planned"], dev, du, lengths)
    json.dump(dict(results=res, lengths_dt=lengths), open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = {k: v for k, v in res.items() if not v["ok"]}
    for k, v in sorted(fails.items()):
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in v.items() if y not in ("PASS", True, False)))
    print(f"split1014 check {len(res) - len(fails)} of {len(res)} PASS")
    print("split1014 check ALL PASS" if not fails else "split1014 check FAILED")
    return 0 if not fails else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("facts")
    f.add_argument("base")
    f.add_argument("dev")
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--tau-ref", type=int, required=True)
    b.add_argument("--k", default="0,2,4,8,16")
    b.add_argument("--shots", type=int, default=4000)
    b.add_argument("--base")
    b.add_argument("--max-seconds", type=float, default=60)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    sc = sub.add_parser("score")
    sc.add_argument("out")
    a = ap.parse_args()
    return {"facts": cmd_facts, "build": cmd_build, "check": cmd_check, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
