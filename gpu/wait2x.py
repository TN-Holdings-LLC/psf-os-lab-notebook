"""Draft 2 of 2026-12-04 (not declared): the t = 3 lean with every wait made at least twice as long.

Workplace Claude, 2026-12-04; author The Architect. Home's instruction 2026-12-04b, draft 2. Arm "original": the DD
night's 175 circuits as build5 makes them. Arm "wait 2x": the same circuits (`<name>_l2`) stretched in time so that
every idle window that gpu/ohm_ruler_dd.py finds (the windows the DD arm filled with X X) lasts at least twice as
long, the gates themselves unchanged. Both arms in one job, every record followed by its copy.

  build   OUT_BASE DEV OUT_L2 [--max-seconds S]
  check   OUT_L2 DEV                    (also run at the end of build)

The windows (read from the record's instruction lengths, Device.timing, allowed since 2026-11-23; no error number):
each circuit is scheduled as late as possible; on each qubit a window is the time between two of its consecutive
operations (a barrier bounds a window); the time before a qubit's first operation other than a barrier and after its
last are never counted (gpu/ohm_ruler_dd.py's rule, read only).

Why not simply a delay as long as the window: a delay of g dt put into a window of g dt only fills it; the
schedule does not move and the wait stays g (seen on the first try-build: idle 514 216 dt before and after). A wait
ends when the operation that closes it starts, so lengthening it moves that operation, and with it every qubit that
operation touches. The copy is therefore built on a new schedule: every operation starts as early as it can (in the
original's order) under "the gap between two consecutive operations of a qubit is at least twice the original's
window there, and at least 0 elsewhere"; then, on every qubit, from its first operation other than a barrier to its
last, the gap before each operation is written as one delay (a gap shorter than min_length is left and counted). The
windows end at least twice as long; some grow more (an operation that waits for a partner), and some qubits that
had no window get one (a partner's wait passes on): the build writes, per circuit, the idle dt inside windows before
and after (delays counted as waiting), their ratio, and the windows newly made.

check, for every copy against its original: only cz, rz, sx, x, delay, measure, barrier; the same operations apart
from delays (per name, the same count of every non-delay operation, and gpu/ohm_ruler_dd.py's same_unitary: the same
multi-qubit operations, measurements and barriers in the same order on every qubit, the same one-qubit products
between them); the same qubits (barriers aside); every delay on the device's time grid and at least min_length; and
the stretch holds when the copy is scheduled as late as possible again: every original window, matched by its
operations, is at least twice as long in the copy (a window that loses up to the left-over short gaps is counted).
"""
import argparse
import collections
import contextlib
import copy
import io
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ohm_ruler_dd as D  # noqa: E402  (read only)

# psf-os sorts records by file name: the copy's suffix has to sort before "_mirror" and "_smirror" so that every
# record is followed by its own copy ("_dd" did; "_w2" would not)
SUFFIX = "_l2"
GATES = {"cz", "rz", "sx", "x", "delay", "measure", "barrier"}


def windows_of(qc, durations):
    """[(node, qubit, gap dt)] of every idle window (gpu/ohm_ruler_dd.py's rule), with the dag and schedule."""
    dag, st, total = D.alap_times(qc, durations)
    q_index = {q: dag.find_bit(q).index for q in dag.qubits}
    per_q = {}
    for n in dag.topological_op_nodes():
        if n.op.name == "delay":
            continue                                    # a delay is waiting: it belongs to the window it sits in
        for q in n.qargs:
            per_q.setdefault(q_index[q], []).append(n)
    out = []
    for q, ops in per_q.items():
        ops = sorted(ops, key=lambda n: st[n])
        real = [k for k, n in enumerate(ops) if n.op.name != "barrier"]
        if not real:
            continue
        for k, (p, n) in enumerate(zip(ops, ops[1:])):
            if k + 1 <= real[0] or k >= real[-1]:
                continue
            gap = st[n] - (st[p] + D._dur(durations, p, dag))   # delays inside it included
            if gap > 0:
                out.append((p, q, int(gap)))
    return dag, q_index, out, int(total)


def idle_dt(qc, durations):
    return sum(g for _, _, g in windows_of(qc, durations)[2])


def _keyed(qc):
    """Per qubit the non-delay operations in order, as (name, qubits, k-th occurrence) keys, for matching windows."""
    seen, per = collections.Counter(), {}
    for i in qc.data:
        nm = i.operation.name
        if nm == "delay":
            continue
        qs = tuple(qc.find_bit(q).index for q in i.qubits)
        key = (nm, qs, seen[(nm, qs)])
        seen[(nm, qs)] += 1
        for q in qs:
            per.setdefault(q, []).append(key)
    return per


def window_map(qc, durations):
    """{(qubit, key of the operation that opens the window, key of the one that closes it): gap dt}."""
    dag, q_index, wins, total = windows_of(qc, durations)
    # the dag's nodes in the circuit's order give the same keys as _keyed
    seen, key_of = collections.Counter(), {}
    for n in dag.topological_op_nodes():
        if n.op.name == "delay":
            continue
        qs = tuple(q_index[q] for q in n.qargs)
        key_of[n] = (n.op.name, qs, seen[(n.op.name, qs)])
        seen[(n.op.name, qs)] += 1
    per = _keyed(qc)
    out = {}
    for p, q, g in wins:
        kp = key_of[p]
        seq = per[q]
        kn = seq[seq.index(kp) + 1]
        out[(q, kp, kn)] = g
    return out, int(total)


def add_waits(qc, durations, min_len):
    from qiskit.circuit import Delay
    dag, q_index, wins, total = windows_of(qc, durations)
    want = {(p, q): 2 * g for p, q, g in wins}          # the opening node and qubit -> the least gap after it
    last_end, first_real, t_new = {}, {}, {}
    prev_node = {}
    order = [n for n in dag.topological_op_nodes() if n.op.name != "delay"]
    for n in order:
        qs = [q_index[q] for q in n.qargs]
        t = 0
        for q in qs:
            if q in last_end:
                p = prev_node[q]
                t = max(t, last_end[q] + want.get((p, q), 0))
        t_new[n] = t
        d = D._dur(durations, n, dag)
        for q in qs:
            last_end[q] = t + d
            prev_node[q] = n
            if n.op.name != "barrier" and q not in first_real:
                first_real[q] = n
    out = qc.copy_empty_like()
    end_on, started, short = {}, set(), 0
    for n in order:
        qs = [q_index[q] for q in n.qargs]
        for q in qs:
            if q in started:
                gap = t_new[n] - end_on[q]
                if gap >= max(min_len, 1):
                    out.append(Delay(int(gap), "dt"), [qc.qubits[q]])
                elif gap > 0:
                    short += 1
        out.append(n.op, [qc.qubits[q] for q in qs], [qc.clbits[dag.find_bit(c).index] for c in n.cargs])
        d = D._dur(durations, n, dag)
        for q in qs:
            end_on[q] = t_new[n] + d
            if first_real.get(q) is n or q in started:
                started.add(q)
    before, _ = window_map(qc, durations)
    after, total2 = window_map(out, durations)
    met = sum(1 for k, g in before.items() if after.get(k, 0) >= 2 * g)
    rec = dict(windows=len(before), stretched=met, short_gaps=short, idle_dt=sum(before.values()),
               idle_dt_after=sum(after.values()), new_windows=len(set(after) - set(before)), length_dt=total,
               length_dt_after=total2)
    rec["idle_ratio"] = round(rec["idle_dt_after"] / rec["idle_dt"], 3) if rec["idle_dt"] else None
    return out, rec


def check_pair(orig, new, timing, min_len, durations=None):
    from psf_os.job import delay_grid_problems
    r = {}
    bad = sorted({i.operation.name for i in new.data} - GATES)
    r["gates"] = "PASS" if not bad else f"FAIL {bad}"

    def ops(c):
        return collections.Counter(i.operation.name for i in c.data if i.operation.name != "delay")
    why = "" if ops(orig) == ops(new) else "the non-delay operations differ in count"
    why = why or D.same_unitary(orig, new)
    r["only_delays_added"] = "PASS" if not why else f"FAIL {why}"

    def active(c):
        return {c.find_bit(q).index for i in c.data if i.operation.name != "barrier" for q in i.qubits}
    extra = sorted(active(new) - active(orig))
    r["same_qubits"] = "PASS" if not extra else f"FAIL {extra[:10]}"
    grid = delay_grid_problems([new], timing)
    short = [int(i.operation.duration) for i in new.data if i.operation.name == "delay" and
             int(i.operation.duration) < min_len]
    r["grid"] = "PASS" if not grid and not short else f"FAIL {grid[:2] or short[:3]}"
    if durations is not None:
        before, _ = window_map(orig, durations)
        after, _ = window_map(new, durations)
        miss = [(k[0], g, after.get(k, 0)) for k, g in before.items() if after.get(k, 0) < 2 * g]
        r["stretched"] = "PASS" if not miss else f"FAIL {len(miss)} window(s) under twice, e.g. {miss[:2]}"
    r["ok"] = all(v == "PASS" for v in r.values())
    return r


def cmd_build(a):
    from qiskit import qpy
    from psf_os import device as Dv
    from psf_os import job as J
    dev = Dv.Device.load(a.dev)
    du = D.durations_of(dev)
    min_len = int(dev.timing["constraints"].get("min_length") or 0)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    runs_in = os.path.join(a.base, "runs")
    runs = os.path.join(a.out, "runs")
    os.makedirs(runs)
    names = sorted(f[:-5] for f in os.listdir(runs_in) if f.endswith(".json"))
    stats = {}
    for name in names:
        r = json.load(open(os.path.join(runs_in, name + ".json")))
        src = os.path.join(runs_in, r["export"]["qpy"])
        if not os.path.exists(src) and os.path.exists(src + ".gz"):
            raise SystemExit(f"STOP: {src} is gzipped; unzip the base folder first")
        for ext in (".json", ".qpy"):
            shutil.copy2(os.path.join(runs_in, name + ext), os.path.join(runs, name + ext))
        circs = qpy.load(open(src, "rb"))
        outs, recs = [], []
        for c in circs:
            o, rec = add_waits(c, du, min_len)
            outs.append(o)
            recs.append(rec)
        qf = name + SUFFIX + ".qpy"
        with open(os.path.join(runs, qf), "wb") as fh:
            qpy.dump(outs, fh)
        r2 = copy.deepcopy(r)
        r2["export"] = dict(r["export"], qpy=qf, sha256=D.sha256_file(os.path.join(runs, qf)))
        if r2.get("tag"):
            r2["tag"] = r["tag"] + SUFFIX
        r2["wait2x"] = dict(of=name, per_circuit=recs, tool="gpu/wait2x.py")
        json.dump(r2, open(os.path.join(runs, name + SUFFIX + ".json"), "w"), indent=1)
        stats[name] = recs
    if os.path.exists(os.path.join(a.base, "build.json")):
        shutil.copy2(os.path.join(a.base, "build.json"), os.path.join(a.out, "build.json"))
    with contextlib.redirect_stdout(io.StringIO()):
        man = J.assemble(dev, runs, os.path.join(a.out, "job"), max_seconds=a.max_seconds, allow_long_delay=False)
    cells = [c["name"] for c in man["cells"]]
    n = len(man["pubs"])
    pairs_ok = len(cells) % 2 == 0 and all(cells[k + 1] == cells[k] + SUFFIX for k in range(0, len(cells), 2))
    allr = [r for v in stats.values() for r in v]
    tot = {k: sum(r[k] for r in allr) for k in ("windows", "stretched", "short_gaps", "new_windows", "idle_dt",
                                                "idle_dt_after", "length_dt", "length_dt_after")}
    ratios = sorted(r["idle_ratio"] for r in allr if r["idle_ratio"] is not None)
    dly = (man.get("delays") or {}).get("delay_seconds_per_shot") or 0.0
    formula = 2.6 + 0.000269 * n * man["shots"]
    info = dict(base=a.base, device=dev.name, circuits=n, interleaved=pairs_ok, totals=tot,
                idle_ratio=dict(min=ratios[0], median=ratios[len(ratios) // 2], max=ratios[-1]) if ratios else None,
                circuits_lengthened=sum(1 for r in allr if r["windows"]),
                seconds_formula=round(formula, 1), delay_seconds_per_shot=dly,
                seconds_formula_plus_delays=round(formula + man["shots"] * dly, 1),
                qpu_seconds_model_psf_os=man["qpu_seconds_model"], per_record=stats)
    json.dump(info, open(os.path.join(a.out, "wait2x.json"), "w"), indent=1)
    print(f"wait2x build: {dev.name}; {n} circuits ({n // 2} per arm, "
          f"{'every record followed by its copy' if pairs_ok else 'NOT PAIRED'}); lengthened in "
          f"{info['circuits_lengthened']} of {n // 2}; windows {tot['windows']}, at least twice as long {tot['stretched']}, "
          f"new windows {tot['new_windows']}, gaps left (under min_length) {tot['short_gaps']}; length "
          f"{tot['length_dt']} dt -> {tot['length_dt_after']} dt summed over circuits; idle {tot['idle_dt']} dt -> {tot['idle_dt_after']} dt "
          f"(per circuit ratio {info['idle_ratio']}); formula {info['seconds_formula']} s, with the delays' term "
          f"{info['seconds_formula_plus_delays']} s; psf-os model {man['qpu_seconds_model']} s")
    if not pairs_ok:
        raise SystemExit("STOP: the job does not alternate original and copy")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


def cmd_check(a):
    from qiskit import qpy
    from psf_os import device as Dv
    dev = Dv.Device.load(a.dev)
    min_len = int(dev.timing["constraints"].get("min_length") or 0)
    runs = os.path.join(a.out, "runs")
    names = sorted(f[:-5] for f in os.listdir(runs) if f.endswith(".json") and not f[:-5].endswith(SUFFIX))
    res, fails = {}, 0
    for name in names:
        r1 = json.load(open(os.path.join(runs, name + ".json")))
        r2 = json.load(open(os.path.join(runs, name + SUFFIX + ".json")))
        c1 = qpy.load(open(os.path.join(runs, r1["export"]["qpy"]), "rb"))
        c2 = qpy.load(open(os.path.join(runs, r2["export"]["qpy"]), "rb"))
        du = D.durations_of(dev)
        rr = [check_pair(x, y, dev.timing, min_len, du) for x, y in zip(c1, c2)]
        ok = len(c1) == len(c2) and all(x["ok"] for x in rr)
        res[name] = dict(ok=ok, per_circuit=rr)
        fails += not ok
        if not ok:
            print(f"FAIL {name}: {[{k: v for k, v in x.items() if v not in ('PASS', True)} for x in rr if not x['ok']]}")
    json.dump(res, open(os.path.join(a.out, "check_w2.json"), "w"), indent=1)
    print(f"wait2x check {len(res) - fails} of {len(res)} pairs PASS")
    print("wait2x check ALL PASS" if not fails else "wait2x check FAILED")
    return 0 if not fails else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("base")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--max-seconds", type=float, default=200)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
