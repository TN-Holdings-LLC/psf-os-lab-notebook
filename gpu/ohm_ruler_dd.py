"""Dynamical decoupling beside the Ohm ruler job (workplace Claude, 2026-12-03; author The Architect; not declared).

Home's instruction 2026-12-03b. The declared tools (gpu/ohm_ruler_night.py, night3, night4, night5) are used read
only and not changed. The fifth to seventh nights' job (build5, 175 circuits) is taken as built; this tool adds a
second arm, the same 175 circuits with a dynamical decoupling (DD) sequence written into their idle windows, and puts
both arms in one job (350 circuits). SamplerV2's own DD stays off (psf_os.ibm.OPTIONS); the sequence is in the
circuits themselves.

  build   OUT_BASE DEV OUT_DD [--seq xx|xy4] [--min-window DT] [--max-seconds S]
          OUT_BASE is build5's folder, DEV the device record build5 used. For every record of OUT_BASE/runs a copy
          OUT_DD/runs/<name>_dd(.json, .qpy) is written whose circuits carry the DD sequence; psf_os.job.assemble then
          puts the 172 + 172 records into OUT_DD/job (names sorted, so every circuit is followed by its DD copy).
  check   OUT_DD                 (also run at the end of build)
  queue   QUEUE_JSON DEV --max-pending N
          Exit 1 (no run) when the fetched queue (gpu/daily_fetch.py's queue.json) shows more than N pending jobs on
          DEV, or does not list DEV; prints the count either way.
  score   OUT_DD ANS_BY_LABEL [--tau 0.3]
          Splits the counts into the two arms (OUT_DD/arms/nodd, OUT_DD/arms/dd: build5's folder with that arm's
          circuits and counts), runs score5 on each, unchanged, and writes OUT_DD/dd_side.json and dd_side.txt: per
          cell and ruler the d of each arm and their difference with its shot-noise SE, and per qubit the mirror's
          <Z> of each arm and their difference. Then the declaration's two beside questions with their words
          (`dq` in dd_side.json; read_dq below): DQ1, the t = 3 lean, and DQ2, physical 101 to 104 on the t = 4
          |0> mirror, each read by R2 (pooled over the three arms) and, beside, by R1 (per cell or per value).

How the sequence is placed (the timing is read from the device record's instruction lengths, Device.timing, allowed
since 2026-11-23; no error number is read):
  - every circuit is scheduled as late as possible (Qiskit ALAPScheduleAnalysis) with the record's lengths of x, sx,
    cz, measure and reset (rz 0, barrier 0);
  - on each qubit, an idle window is the time between two of its consecutive operations (a barrier counts as an
    operation and so bounds a window). The time before a qubit's first operation other than a barrier (the qubit is
    still |0>) and after its last are never filled, and a qubit that the circuit only crosses with barriers gets
    nothing;
  - a window of at least --min-window dt (and long enough for the sequence with every delay inside it at least the
    device's min_length) gets the sequence: xx = d X d' X d (spacing 1/4, 1/2, 1/4 of the free time); xy4 = d X d' Y d'
    X d' Y d (1/8, 1/4, 1/4, 1/4, 1/8), each Y written as rz(pi) then x (equal to Y up to a global phase; rz takes no
    time). The block fills the window exactly; nothing else of the circuit is moved and no other delay is added.

What check proves for every DD circuit against its original:
  1. the gates are only cz, rz, sx, x, delay, measure and barrier;
  2. the same unitary: on every qubit the same sequence of multi-qubit operations, measurements and barriers (with the
     same partners, in the same global order), and between two of them the same one-qubit product up to a global phase
     (2 x 2 matrices; delays are the identity) - for every circuit, also those too wide for a state vector;
  3. the sequence fits the waits: scheduled as late as possible with the same lengths, the DD circuit is as long as the
     original and every multi-qubit operation, measurement and barrier starts at the same time in both;
  4. every delay is on the device's time grid (psf_os.job.delay_grid_problems, as assemble checks);
  5. the DD circuit acts on the same qubits as the original (barriers aside): no qubit the original leaves idle gets
     a pulse or a delay.

  PYTHONPATH=<psf-os 0.3.3>:<TOQB> python gpu/ohm_ruler_dd.py build OUT/or8 OUT/fetch_in/ibm_fez/dev OUT/dd --seq xx
"""
import argparse
import cmath
import contextlib
import copy
import csv
import hashlib
import io
import json
import math
import os
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GATES_ALLOWED = {"cz", "rz", "sx", "x", "delay", "measure", "barrier"}
SEQUENCES = {"xx": ("x", "x"), "xy4": ("x", "y", "x", "y")}
SPACING = {"xx": (0.25, 0.5, 0.25), "xy4": (0.125, 0.25, 0.25, 0.25, 0.125)}
SUFFIX = "_dd"


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# ------------------------------------------------------------------------------------------------- timing and DD

def durations_of(dev):
    """Qiskit InstructionDurations from the device record's lengths (dt): x, sx, cz, measure, reset; rz and y."""
    from qiskit.transpiler import InstructionDurations
    tm = dev.timing or {}
    du = tm.get("durations") or {}
    if not du:
        raise SystemExit("STOP: the device record holds no instruction lengths (Device.timing)")
    items = []
    for g in ("x", "sx", "measure", "reset"):
        for q, d in du.get(g, {}).items():
            items.append((g, [int(q)], int(d), "dt"))
            if g == "x":
                items.append(("y", [int(q)], int(d), "dt"))   # y is written as rz(pi) x: the length of x
    for qa, d in du.get("cz", {}).items():
        a, b = (int(v) for v in qa.split(","))
        items += [("cz", [a, b], int(d), "dt"), ("cz", [b, a], int(d), "dt")]
    for q in range(dev.num_qubits):
        items.append(("rz", [q], 0, "dt"))
    return InstructionDurations(items, dt=dev.dt)


def _dur(durations, node, dag):
    if node.op.name in ("barrier",):
        return 0
    if node.op.name == "delay":
        return int(node.op.duration)
    qs = [dag.find_bit(q).index for q in node.qargs]
    return int(durations.get(node.op.name, qs, unit="dt"))


def alap_times(qc, durations):
    """(dag, {node: start}, total length) of `qc` scheduled as late as possible."""
    from qiskit.converters import circuit_to_dag
    from qiskit.transpiler.passes import ALAPScheduleAnalysis
    dag = circuit_to_dag(qc)
    p = ALAPScheduleAnalysis(durations)
    p.run(dag)
    st = p.property_set["node_start_time"]
    total = max((st[n] + _dur(durations, n, dag) for n in dag.op_nodes()), default=0)
    return dag, st, total


def block(seq, free, min_len):
    """The DD block filling a window of `free` + len(seq) x pulse dt: [('delay', d) | ('x',) | ('y',)], or None when
    a delay would fall below min_len."""
    sp = SPACING[seq]
    gaps = [int(math.floor(free * f)) for f in sp]
    gaps[len(gaps) // 2] += free - sum(gaps)          # the rounding remainder goes to the middle gap
    if any(0 < g < min_len for g in gaps):
        return None
    out = []
    for k, g in enumerate(gaps):
        if g:
            out.append(("delay", g))
        if k < len(SEQUENCES[seq]):
            out.append((SEQUENCES[seq][k],))
    return out


def add_dd(qc, durations, seq, min_window, min_len, pulse):
    """`qc` with the DD sequence in its idle windows, and the windows' record."""
    from math import pi
    from qiskit.circuit import Delay
    from qiskit.circuit.library import RZGate, XGate
    dag, st, total = alap_times(qc, durations)
    q_index = {q: dag.find_bit(q).index for q in dag.qubits}
    per_q = {}
    for n in dag.topological_op_nodes():
        for q in n.qargs:
            per_q.setdefault(q_index[q], []).append(n)
    windows = {}     # node -> [(qubit, block)]
    rec = dict(windows=0, filled=0, filled_dt=0, idle_dt=0, short=0)
    seq_len = len(SEQUENCES[seq]) * pulse
    for q, ops in per_q.items():
        ops = sorted(ops, key=lambda n: st[n])
        real = [k for k, n in enumerate(ops) if n.op.name != "barrier"]
        if not real:
            continue                                    # a qubit the circuit only crosses with barriers: left idle
        for k, (p, n) in enumerate(zip(ops, ops[1:])):
            if k + 1 <= real[0] or k >= real[-1]:
                continue                                # before its first operation (still |0>) or after its last
            gap = st[n] - (st[p] + _dur(durations, p, dag))
            if gap <= 0:
                continue
            rec["windows"] += 1
            rec["idle_dt"] += gap
            if gap < max(min_window, seq_len + 1):
                rec["short"] += 1
                continue
            b = block(seq, gap - seq_len, min_len)
            if b is None:
                rec["short"] += 1
                continue
            windows.setdefault(p, []).append((q, b))
            rec["filled"] += 1
            rec["filled_dt"] += gap
    out = qc.copy_empty_like()
    for n in dag.topological_op_nodes():
        out.append(n.op, [qc.qubits[q_index[q]] for q in n.qargs], [qc.clbits[dag.find_bit(c).index] for c in n.cargs])
        for q, b in windows.get(n, []):
            for item in b:
                if item[0] == "delay":
                    out.append(Delay(item[1], "dt"), [qc.qubits[q]])
                elif item[0] == "x":
                    out.append(XGate(), [qc.qubits[q]])
                else:                                   # y = rz(pi) then x, up to a global phase
                    out.append(RZGate(pi), [qc.qubits[q]])
                    out.append(XGate(), [qc.qubits[q]])
    rec["length_dt"] = int(total)
    return out, rec


# --------------------------------------------------------------------------------------------------------- checks

def _one_q_matrix(op):
    from qiskit.quantum_info import Operator
    if op.name == "delay":
        return np.eye(2, dtype=complex)
    return Operator(op).data


def _same_up_to_phase(a, b, tol=1e-9):
    k = np.unravel_index(np.argmax(np.abs(a)), a.shape)
    if abs(b[k]) < 1e-12:
        return False
    ph = a[k] / b[k]
    return abs(abs(ph) - 1) < tol and np.allclose(a, ph * b, atol=tol)


def events(qc):
    """Per qubit: the list of (multi-qubit/measure/barrier event id, one-qubit product before it), and the global
    event list [(name, qubits, clbits)]. The trailing one-qubit product of each qubit is the last entry with id None."""
    glob, per = [], {}
    acc = {q: np.eye(2, dtype=complex) for q in range(qc.num_qubits)}
    for ins in qc.data:
        qs = tuple(qc.find_bit(q).index for q in ins.qubits)
        nm = ins.operation.name
        if len(qs) == 1 and nm not in ("measure", "barrier", "reset"):
            acc[qs[0]] = _one_q_matrix(ins.operation) @ acc[qs[0]]
            continue
        eid = len(glob)
        glob.append((nm, qs, tuple(qc.find_bit(c).index for c in ins.clbits)))
        for q in qs:
            per.setdefault(q, []).append((eid, acc[q]))
            acc[q] = np.eye(2, dtype=complex)
    for q in range(qc.num_qubits):
        per.setdefault(q, []).append((None, acc[q]))
    return glob, per


def same_unitary(a, b):
    """'' when `a` and `b` are the same circuit up to one-qubit identities between the same events, else a reason."""
    ga, pa = events(a)
    gb, pb = events(b)
    if ga != gb:
        return "multi-qubit operations, measurements or barriers differ"
    for q in range(a.num_qubits):
        if [e for e, _ in pa[q]] != [e for e, _ in pb[q]]:
            return f"qubit {q}: event order differs"
        for (e, ma), (_, mb) in zip(pa[q], pb[q]):
            if not _same_up_to_phase(ma, mb):
                return f"qubit {q}: one-qubit product before event {e} differs"
    return ""


def fits_waits(orig, dd, durations):
    """'' when, both scheduled as late as possible with the same lengths, the two circuits are equally long and every
    multi-qubit operation, measurement and barrier starts at the same time in both (taken in their global order, which
    same_unitary has found equal), else a reason. A block longer than its window would move an earlier operation."""
    def ev_times(qc):
        dag, st, tot = alap_times(qc, durations)
        evs = []
        for n in dag.topological_op_nodes():
            if len(n.qargs) > 1 or n.op.name in ("measure", "barrier", "reset"):
                evs.append((n.op.name, tuple(dag.find_bit(q).index for q in n.qargs), st[n]))
        return evs, tot
    eo, to = ev_times(orig)
    ed, td = ev_times(dd)
    if td != to:
        return f"lengths differ ({td} dt with DD, {to} dt without)"
    if [e[:2] for e in eo] != [e[:2] for e in ed]:
        return "the operations differ"
    for (nm, qs, t0), (_, _, t1) in zip(eo, ed):
        if t0 != t1:
            return f"{nm}{qs} starts at {t1} dt with DD, {t0} dt without"
    return ""


def check_pair(orig, dd, durations, timing):
    from psf_os.job import delay_grid_problems
    bad = sorted({i.operation.name for i in dd.data} - GATES_ALLOWED)
    r = dict(gates="PASS" if not bad else f"FAIL {bad}")
    why = same_unitary(orig, dd)
    r["unitary"] = "PASS" if not why else f"FAIL {why}"
    why = fits_waits(orig, dd, durations)
    r["fits_waits"] = "PASS" if not why else f"FAIL {why}"
    grid = delay_grid_problems([dd], timing)
    r["grid"] = "PASS" if not grid else f"FAIL {grid[:3]}"

    def active(c):
        return {c.find_bit(q).index for i in c.data if i.operation.name != "barrier" for q in i.qubits}
    extra = sorted(active(dd) - active(orig))
    r["same_qubits"] = "PASS" if not extra else f"FAIL {extra[:10]}"
    r["ok"] = all(v == "PASS" for k, v in r.items())
    return r


# ---------------------------------------------------------------------------------------------------------- build

def cmd_build(a):
    from qiskit import qpy
    from psf_os import device as Dv
    from psf_os import job as J
    dev = Dv.Device.load(a.dev)
    durations = durations_of(dev)
    con = dev.timing["constraints"]
    min_len = int(con.get("min_length") or 0)
    pulse = int(dev.timing["durations"]["x"][next(iter(dev.timing["durations"]["x"]))])
    if len(set(dev.timing["durations"]["x"].values())) != 1:
        raise SystemExit("STOP: the x length differs between qubits; the block lengths assume one length")
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    runs_in = os.path.join(a.base, "runs")
    runs = os.path.join(a.out, "runs")
    os.makedirs(runs)
    names = sorted(f[:-5] for f in os.listdir(runs_in) if f.endswith(".json"))
    if any(n.endswith(SUFFIX) for n in names):
        raise SystemExit(f"STOP: a record of {runs_in} already ends in {SUFFIX}")
    stats = {}
    for name in names:
        r = json.load(open(os.path.join(runs_in, name + ".json")))
        for ext in (".json", ".qpy"):
            shutil.copy2(os.path.join(runs_in, name + ext), os.path.join(runs, name + ext))
        circs = qpy.load(open(os.path.join(runs_in, r["export"]["qpy"]), "rb"))
        outs, recs = [], []
        for c in circs:
            o, rec = add_dd(c, durations, a.seq, a.min_window, min_len, pulse)
            outs.append(o)
            recs.append(rec)
        qf = name + SUFFIX + ".qpy"
        with open(os.path.join(runs, qf), "wb") as fh:
            qpy.dump(outs, fh)
        r2 = copy.deepcopy(r)
        r2["export"] = dict(r["export"], qpy=qf, sha256=sha256_file(os.path.join(runs, qf)))
        if r2.get("tag"):
            r2["tag"] = r["tag"] + SUFFIX
        r2["dd"] = dict(of=name, seq=a.seq, min_window_dt=a.min_window, per_circuit=recs,
                        tool="gpu/ohm_ruler_dd.py")
        json.dump(r2, open(os.path.join(runs, name + SUFFIX + ".json"), "w"), indent=1)
        stats[name] = recs
    shutil.copy2(os.path.join(a.base, "build.json"), os.path.join(a.out, "build.json"))
    with contextlib.redirect_stdout(io.StringIO()):
        man = J.assemble(dev, runs, os.path.join(a.out, "job"), max_seconds=a.max_seconds, allow_long_delay=False)
    cells = [c["name"] for c in man["cells"]]
    n = len(man["pubs"])
    pairs_ok = len(cells) % 2 == 0 and all(cells[k + 1] == cells[k] + SUFFIX for k in range(0, len(cells), 2))
    tot = {k: sum(r[k] for v in stats.values() for r in v) for k in ("windows", "filled", "filled_dt", "idle_dt",
                                                                       "short")}
    with_dd = sum(1 for v in stats.values() for r in v if r["filled"])
    info = dict(base=a.base, dev=a.dev, device=dev.name, seq=a.seq, min_window_dt=a.min_window, min_length_dt=min_len,
                x_dt=pulse, dt=dev.dt, circuits=n, interleaved=pairs_ok, circuits_with_dd=with_dd,
                circuits_per_arm=n // 2, totals=tot, charge_seconds=round(2.6 + 0.000269 * n * man["shots"], 1),
                qpu_seconds_model_psf_os=man["qpu_seconds_model"], circuits_sha256=man["circuits_sha256"],
                per_record=stats)
    json.dump(info, open(os.path.join(a.out, "dd.json"), "w"), indent=1)
    print(f"dd build: {dev.name}, sequence {a.seq}, windows of {a.min_window} dt or more; {n} circuits "
          f"({n // 2} per arm, {'every record followed by its DD copy' if pairs_ok else 'NOT PAIRED'}); DD in {with_dd} of "
          f"{n // 2} circuits; windows {tot['windows']}, filled {tot['filled']} "
          f"({tot['filled_dt']} of {tot['idle_dt']} idle dt), left {tot['short']}; charge {info['charge_seconds']} s "
          f"(2.6 + 0.000269 x circuits x shots); psf-os model {man['qpu_seconds_model']} s")
    if not pairs_ok:
        raise SystemExit("STOP: the job does not alternate original and DD copy")
    ok = cmd_check(argparse.Namespace(out=a.out))
    if not ok:
        raise SystemExit("STOP: check failed")


# ---------------------------------------------------------------------------------------------------------- check

def cmd_check(a):
    from qiskit import qpy
    from psf_os import device as Dv
    info = json.load(open(os.path.join(a.out, "dd.json")))
    dev = Dv.Device.load(info["dev"])
    durations = durations_of(dev)
    runs = os.path.join(a.out, "runs")
    res, ok = {}, True
    for name in info["per_record"]:
        r = json.load(open(os.path.join(runs, name + ".json")))
        r2 = json.load(open(os.path.join(runs, name + SUFFIX + ".json")))
        co = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))
        cd = qpy.load(open(os.path.join(runs, r2["export"]["qpy"]), "rb"))
        if len(co) != len(cd):
            res[name] = dict(ok=False, why="circuit count differs")
            ok = False
            continue
        rows = [check_pair(x, y, durations, dev.timing) for x, y in zip(co, cd)]
        res[name] = dict(ok=all(r_["ok"] for r_ in rows), circuits=rows)
        ok &= res[name]["ok"]
    summary = {k: sum(1 for v in res.values() for r_ in v.get("circuits", []) if r_.get(k) == "PASS")
               for k in ("gates", "unitary", "fits_waits", "grid", "same_qubits")}
    n = sum(len(v.get("circuits", [])) for v in res.values())
    json.dump(dict(ALL="PASS" if ok else "FAIL", circuits=n, passed=summary, records=res),
              open(os.path.join(a.out, "check_dd.json"), "w"), indent=1)
    for k, v in summary.items():
        print(f"dd check {k}: {v} of {n} PASS")
    print("dd check ALL", "PASS" if ok else "FAIL")
    return ok


# ---------------------------------------------------------------------------------------------------------- score

def make_arms(out):
    """OUT_DD/arms/nodd and arms/dd: build5's folder with that arm's circuits and counts, in build5's pub order."""
    from qiskit import qpy
    info = json.load(open(os.path.join(out, "dd.json")))
    base = info["base"]
    jobd = os.path.join(out, "job")
    man = json.load(open(os.path.join(jobd, "manifest.json")))
    rows = json.load(open(os.path.join(jobd, "raw_counts.json")))["rows"]
    circs = qpy.load(open(os.path.join(jobd, "circuits.qpy"), "rb"))
    where = {}
    for k, p in enumerate(man["pubs"]):
        where[(man["cells"][p["cell"]]["name"], p["point"])] = k
    bman = json.load(open(os.path.join(base, "job", "manifest.json")))
    arms = {}
    for arm, suf in (("nodd", ""), ("dd", SUFFIX)):
        d = os.path.join(out, "arms", arm)
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(os.path.join(d, "job"))
        shutil.copy2(os.path.join(base, "build.json"), os.path.join(d, "build.json"))
        shutil.copytree(os.path.join(base, "runs"), os.path.join(d, "runs"))
        shutil.copy2(os.path.join(base, "job", "manifest.json"), os.path.join(d, "job", "manifest.json"))
        idx = [where[(bman["cells"][p["cell"]]["name"] + suf, p["point"])] for p in bman["pubs"]]
        with open(os.path.join(d, "job", "circuits.qpy"), "wb") as fh:
            qpy.dump([circs[k] for k in idx], fh)
        raw = json.load(open(os.path.join(jobd, "raw_counts.json")))
        raw["rows"] = [dict(rows[k], pub=j, pub_in_dd_job=k) for j, k in enumerate(idx)]
        raw["arm"] = arm
        json.dump(raw, open(os.path.join(d, "job", "raw_counts.json"), "w"))
        for f in ("submission.json", "collect_status.json"):
            if os.path.exists(os.path.join(jobd, f)):
                shutil.copy2(os.path.join(jobd, f), os.path.join(d, "job", f))
        open(os.path.join(d, "ARM.txt"), "w").write(
            f"arm {arm} of {out}/job: job/circuits.qpy and job/raw_counts.json are this arm's circuits as sent and "
            f"their counts, in build5's pub order; runs/, build.json and job/manifest.json are build5's (the records "
            f"give the labels and layout, which DD does not change).\n")
        arms[arm] = d
    return arms


def _rulers(s3, s5):
    """{(cell, ruler): (d, se)} of every ruler entry with d and se in scores3 and scores5."""
    out = {}
    for cell, c in s3["cells"].items():
        for rn, r in (c.get("rulers") or {}).items():
            if isinstance(r, dict) and r.get("d") is not None and r.get("se") is not None:
                out[(cell, rn)] = (float(r["d"]), float(r["se"]))
        if c.get("W_excess") is not None and c.get("W_excess_se") is not None:
            out[(cell, "raw_W_excess")] = (float(c["W_excess"]), float(c["W_excess_se"]))
    for cell, c in s5["cells"].items():
        for rn in ("e", "de", "a_prime"):
            r = c.get(rn)
            if isinstance(r, dict) and r.get("d") is not None and r.get("se") is not None:
                out[(cell, rn)] = (float(r["d"]), float(r["se"]))
    return out


DQ1_RULERS = ("d", "de", "raw_W_excess")
DQ2 = dict(t=4, physical=(101, 102, 103, 104), tau=0.3)
ARMS = ("A0", "A1", "A2")


def _word_lean(m0, m1, se):
    """DQ1's words: |d| with DD against |d| without, a difference beyond 2 SE."""
    if se is None or se <= 0:
        return "NOT READ"
    if abs(m1 - m0) <= 2 * se:
        return "NO CHANGE SEEN"
    return "SMALLER WITH DD" if abs(m1) < abs(m0) else "LARGER WITH DD"


def _word_raise(diff, se):
    """DQ2's words: the DD value against the one without, a difference beyond 2 SE."""
    if se is None or se <= 0:
        return "NOT READ"
    if diff > 2 * se:
        return "RAISED BY DD"
    if diff < -2 * se:
        return "LOWERED BY DD"
    return "NO CHANGE SEEN"


def read_dq(rows, mirrors, or52):
    """The declaration's beside questions from dd_side's rows (prereg/ohm_ruler_dd_night_2026-12-03.md).
    DQ1 at t = 3, per ruler of DQ1_RULERS: R2 = the mean over the three arms of d with DD against the same mean without
    (SE: the three SEs in quadrature, divided by 3); R1 beside = per arm. DQ2 on the t = 4 |0> mirror, physical 101 to
    104: R2 = per qubit, the mean over the three arms (SE: the three SEs in quadrature, divided by 3); R1 beside = each
    of the twelve values; beside, whether all twelve DD values are below tau 0.3. DQ2 is NOT READ when score5's OR5-2
    field is NOT READ in either arm (another device or copy)."""
    by = {(r["cell"], r["ruler"]): r for r in rows}
    dq1 = {}
    for ru in DQ1_RULERS:
        cells = [f"{arm}_t3_L" for arm in ARMS]
        got = [by.get((c, ru)) for c in cells]
        if any(g is None for g in got):
            dq1[ru] = dict(R2="NOT READ", why="a cell without this ruler")
            continue
        m0 = sum(g["d_nodd"] for g in got) / 3
        m1 = sum(g["d_dd"] for g in got) / 3
        se = math.sqrt(sum(g["se_diff"] ** 2 for g in got)) / 3
        dq1[ru] = dict(mean_nodd=m0, mean_dd=m1, diff=m1 - m0, se=se, R2=_word_lean(m0, m1, se),
                       R1={g["cell"]: _word_lean(g["d_nodd"], g["d_dd"], g["se_diff"]) for g in got})
    if any(o.get("word") == "NOT READ" for o in or52.values()):
        dq2 = dict(R2="NOT READ", why="OR5-2's field is NOT READ (another device or copy)")
    else:
        m = {(x["arm"], x["physical"]): x for x in mirrors if x["t"] == DQ2["t"]}
        r2, r1 = {}, {}
        for q in DQ2["physical"]:
            got = [m.get((arm, q)) for arm in ARMS]
            if any(g is None for g in got):
                r2[str(q)] = dict(word="NOT READ", why="a qubit not on the t = 4 cone")
                continue
            d = sum(g["diff"] for g in got) / 3
            se = math.sqrt(sum(g["se_diff"] ** 2 for g in got)) / 3
            r2[str(q)] = dict(diff=d, se=se, word=_word_raise(d, se))
            for g in got:
                r1[f"{g['arm']} q{q}"] = _word_raise(g["diff"], g["se_diff"])
        counts = {w: sum(1 for v in r1.values() if v == w) for w in ("RAISED BY DD", "LOWERED BY DD",
                                                                     "NO CHANGE SEEN")}
        dd_vals = [m[(arm, q)]["z_dd"] for arm in ARMS for q in DQ2["physical"] if (arm, q) in m]
        dq2 = dict(R2=r2, R1=r1, R1_counts=counts,
                   all_dd_below_tau=bool(len(dd_vals) == 12 and all(v < DQ2["tau"] for v in dd_vals)))
    return dict(DQ1=dq1, DQ2=dq2)


def cmd_score(a):
    arms = make_arms(a.out)
    env = dict(os.environ)
    texts = {}
    for arm, d in arms.items():
        p = subprocess.run([sys.executable, os.path.join(HERE, "ohm_ruler_night5.py"), "score5", d, a.answers,
                            "--tau", str(a.tau)], capture_output=True, text=True, env=env)
        open(os.path.join(d, "score.txt"), "w").write(p.stdout + p.stderr)
        if p.returncode:
            raise SystemExit(f"STOP: score5 failed on arm {arm}:\n{p.stdout[-2000:]}{p.stderr[-2000:]}")
        texts[arm] = p.stdout
    sc = {arm: (json.load(open(os.path.join(d, "scores3.json"))), json.load(open(os.path.join(d, "scores5.json"))))
          for arm, d in arms.items()}
    rn = _rulers(*sc["nodd"])
    rd = _rulers(*sc["dd"])
    rows = []
    for key in sorted(set(rn) & set(rd)):
        (d0, s0), (d1, s1) = rn[key], rd[key]
        se = math.sqrt(s0 ** 2 + s1 ** 2)
        rows.append(dict(cell=key[0], ruler=key[1], d_nodd=d0, se_nodd=s0, d_dd=d1, se_dd=s1, diff=d1 - d0,
                         se_diff=se, diff_over_se=(d1 - d0) / se if se > 0 else None))
    raw = []
    for cell in sorted(sc["nodd"][0]["cells"]):
        c0, c1 = sc["nodd"][0]["cells"][cell], sc["dd"][0]["cells"][cell]
        raw.append(dict(cell=cell, W_nodd=c0.get("W_ratio"), W_dd=c1.get("W_ratio"), word_nodd=c0.get("W"),
                        word_dd=c1.get("W"), M_nodd=c0.get("M_ratio"), M_dd=c1.get("M_ratio")))
    shots = json.load(open(os.path.join(a.out, "job", "manifest.json")))["shots"]
    q = {}
    for arm, d in arms.items():
        for r in csv.DictReader(open(os.path.join(d, "qubits.csv"))):
            q.setdefault((r["arm"], int(r["t"]), int(r["physical"])), {})[arm] = r
    mirrors = []
    for (cell_arm, t, phys), v in sorted(q.items()):
        if "nodd" not in v or "dd" not in v or v["nodd"]["mirror_z"] in ("", None):
            continue
        z0, z1 = float(v["nodd"]["mirror_z"]), float(v["dd"]["mirror_z"])
        se = math.sqrt(max(1 - z0 * z0, 0) / shots + max(1 - z1 * z1, 0) / shots)
        mirrors.append(dict(arm=cell_arm, t=t, physical=phys, position=int(v["nodd"]["position"]), z_nodd=z0, z_dd=z1,
                            diff=z1 - z0, se_diff=se, diff_over_se=(z1 - z0) / se if se > 0 else None))
    or52 = {arm: sc[arm][1].get("or5_2", {}) for arm in sc}
    dq = read_dq(rows, mirrors, or52)
    json.dump(dict(note="beside values: the difference is DD minus no DD, its SE the two arms' SEs in quadrature (the "
                        "arms' shots are independent); mirror_z from qubits.csv (3 decimals) with the binomial SE of "
                        "each arm; dq holds the declaration's beside questions with their words (never a verdict)",
                   rulers=rows, raw=raw, mirrors=mirrors, dq=dq), open(os.path.join(a.out, "dd_side.json"), "w"),
              indent=1)
    lines = ["DD minus no DD, beside values (no word, no verdict); SE = both arms' SEs in quadrature", "",
             "raw W per cell (ratio, word): no DD | DD"]
    for r in raw:
        lines.append(f"  {r['cell']:9s} {r['W_nodd']:.3f} {r['word_nodd']:9s} | {r['W_dd']:.3f} {r['word_dd']}")
    lines += ["", "rulers: cell, ruler, d no DD (SE), d DD (SE), difference (SE), difference / SE"]
    for r in rows:
        lines.append(f"  {r['cell']:9s} {r['ruler']:13s} {r['d_nodd']:+.3f} ({r['se_nodd']:.3f})  "
                     f"{r['d_dd']:+.3f} ({r['se_dd']:.3f})  {r['diff']:+.3f} ({r['se_diff']:.3f})  "
                     f"{'' if r['diff_over_se'] is None else format(r['diff_over_se'], '+.1f')}")
    lines += ["", "|0> mirror <Z> per qubit (t = 4 rows): arm, physical, no DD, DD, difference (SE)"]
    for m in mirrors:
        if m["t"] == 4:
            lines.append(f"  {m['arm']} q{m['physical']:<4d} {m['z_nodd']:.3f} {m['z_dd']:.3f} "
                         f"{m['diff']:+.3f} ({m['se_diff']:.3f})")
    lines += ["", "DQ1, the t = 3 lean (R2: the mean over A0, A1, A2; R1 per cell beside)"]
    for ru, v in dq["DQ1"].items():
        if "mean_nodd" in v:
            lines.append(f"  {ru:13s} no DD {v['mean_nodd']:+.3f}, DD {v['mean_dd']:+.3f}, difference {v['diff']:+.3f} "
                         f"(SE {v['se']:.3f}): {v['R2']}; R1 " + ", ".join(f"{c} {w}" for c, w in v["R1"].items()))
        else:
            lines.append(f"  {ru:13s} {v['R2']} ({v.get('why')})")
    d2 = dq["DQ2"]
    lines += ["", "DQ2, physical 101 to 104 on the t = 4 |0> mirror (R2: per qubit over the three arms; R1 beside)"]
    if isinstance(d2["R2"], str):
        lines.append(f"  {d2['R2']} ({d2.get('why')})")
    else:
        for q, v in d2["R2"].items():
            lines.append(f"  q{q}: " + (f"difference {v['diff']:+.3f} (SE {v['se']:.3f}): {v['word']}" if "diff" in v
                                        else f"{v['word']} ({v.get('why')})"))
        lines.append(f"  R1 (twelve values): {d2['R1_counts']}; all twelve DD values below 0.3: "
                     f"{d2['all_dd_below_tau']}")
    open(os.path.join(a.out, "dd_side.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


def cmd_queue(a):
    q = json.load(open(a.queue))
    pend = (q.get("pending") or {}).get(a.dev)
    if pend is None:
        print(f"queue: {a.dev} not in the fetched queue: no run")
        return False
    ok = int(pend) <= a.max_pending
    print(f"queue: {a.dev} {pend} pending (read {q.get('read')}); at most {a.max_pending}: "
          f"{'run' if ok else 'no run'}")
    return ok


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("build")
    p.add_argument("base")
    p.add_argument("dev")
    p.add_argument("out")
    p.add_argument("--seq", choices=sorted(SEQUENCES), default="xx")
    p.add_argument("--min-window", type=int, default=0, help="the shortest idle window filled, in dt")
    p.add_argument("--max-seconds", type=float, default=300.0)
    p = sp.add_parser("check")
    p.add_argument("out")
    p = sp.add_parser("queue")
    p.add_argument("queue")
    p.add_argument("dev")
    p.add_argument("--max-pending", type=int, required=True)
    p = sp.add_parser("score")
    p.add_argument("out")
    p.add_argument("answers")
    p.add_argument("--tau", type=float, default=0.3)
    a = ap.parse_args()
    if a.cmd == "build":
        cmd_build(a)
    elif a.cmd == "check":
        sys.exit(0 if cmd_check(a) else 1)
    elif a.cmd == "queue":
        sys.exit(0 if cmd_queue(a) else 1)
    else:
        cmd_score(a)


if __name__ == "__main__":
    main()
