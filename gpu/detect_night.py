"""DRAFT (not declared), 2026-12-21: the detection night (form B). Faults with known answers are planted on the device
in one job, beside clean copies of the same circuits, and the existing tools' rules are applied to each arm unchanged:
how often does a rule flag a planted site, how often an unplanted one, and does the flag land on the planted site?
"Doing nothing" (running the circuit without these runs) flags no site: detection 0, false alarm 0.

Workplace Claude, 2026-12-21; author The Architect. Home's instruction of 2026-12-21, item 1. Draft:
prereg/drafts-2026-12-21/detect_night.md; pass conditions of the pre-check: notes/drafts_2026-12-21/README.md.
2026-12-21c: the coupler kind is also read by reason a alone, beside, no word (the owner's decision 6 of 2026-12-21).

Three plant kinds (sites chosen by a fixed seed from the device record before any data):
  - coupler: on --m-edges working edges (no two sharing a qubit), every CZ of the edge scan is played 2r+1 times
    (barriers between, so nothing is merged); the ideal operation is unchanged (CZ^3 = CZ), the edge's loss per
    scan CZ is raised. Read by the edge scan's reasons a (NEGATIVE AT K) and b (top quarter by d), tools/avoid_edges.py;
  - rotation: on --m-rot working qubits, an unpaired rx(theta) just before the measurement of readout0; read by the
    readout rule e (gpu/readout_pre.py score, below 0.90) on the share P(0 | |0>);
  - delay: on --m-delay other working qubits, readout1's delay is moved from before the x (the qubit idle in |0>) to
    after it (the qubit idle in |1>), standing for a slow readout or a short relaxation; read by rule e on the share
    P(1 | |1>).
The clean arm: gpu/edge_scan.py's circuit (imported, not changed; k = 0, 4, 16, spacing 1), and readout_pre's two
circuits with the same delay on every qubit placed while the qubit is in |0>. Both arms have the same length.

  build  DEV OUT [--seed 20261221] [--m-edges 12] [--m-rot 12] [--m-delay 12] [--r 1] [--theta 0.8]
               [--delay-dt 10000] [--move-delay 1] [--k 0,4,16] [--shots 4000] [--max-seconds 60]
  check  OUT DEV
  split  OUT        OUT/arm_C and OUT/arm_P, each with scan/ and readout/ in the shapes edge_scan, avoid_edges and
                    readout_pre read (names without the arm prefix; counts copied from OUT/job/raw_counts.json)
  score  OUT        splits (as split), runs the three tools on each arm, then the rates, SEs and words (score.json,
                    score.txt)

Reads only the device record's couplers, failed lists and instruction lengths; no error number.
"""
import argparse
import importlib.util
import json
import math
import os
import random
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import edge_scan as E  # noqa: E402  (read only: working_edges, groups_of, circuit, name_of, cmd_score)
import hyp_common as H  # noqa: E402  (read only: to_device, write_records, assemble)
import readout_pre as R  # noqa: E402  (read only: working_qubits, cmd_score)
import split1014 as S  # noqa: E402  (read only: load_dev, cz_len, sxdg)

DRAFT = "prereg/drafts-2026-12-21/detect_night.md"
BELOW = 0.90          # rule e's threshold (owner's decision of 2026-12-13)
DROP_TOP = 0.25       # reason b's share (tools/avoid_edges.py default)
Z0_BELOW = 0.5        # reason c's threshold (computed by the tool, not used here)
TWO = 2.0


def _avoid_edges():
    spec = importlib.util.spec_from_file_location("avoid_edges", os.path.join(ROOT, "tools", "avoid_edges.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---------------------------------------------------------------- plan and circuits

def plan_sites(dev, seed, m_edges, m_rot, m_delay):
    rng = random.Random(seed)
    edges = list(E.working_edges(dev))
    rng.shuffle(edges)
    used, planted = set(), []
    for e in edges:
        if len(planted) == m_edges:
            break
        if used & set(e):
            continue
        planted.append(e)
        used |= set(e)
    qs = list(R.working_qubits(dev))
    rng.shuffle(qs)
    return dict(seed=seed, edges=sorted([list(e) for e in planted]), rotation=sorted(qs[:m_rot]),
                delay=sorted(qs[m_rot:m_rot + m_delay]))


def scan_circuit(dev, group, k, kmax, mult):
    """edge_scan.circuit with each CZ of edge e played mult[e] times (barriers between); mult 1 everywhere gives
    edge_scan.circuit exactly (checked)."""
    from qiskit import ClassicalRegister, QuantumCircuit
    from qiskit.circuit import Delay
    measured = [q for e in group for q in e]
    qc = QuantumCircuit(dev.num_qubits)
    qc.add_register(ClassicalRegister(len(measured), "meas"))
    for a, b in group:
        m = mult.get((a, b), 1)
        L = S.cz_len(dev, a, b)
        qc.sx(a)
        qc.sx(b)
        pad = (kmax - k) * L * m
        if pad:
            qc.append(Delay(pad, "dt"), [a])
            qc.append(Delay(pad, "dt"), [b])
        for _ in range(k * m):
            qc.barrier(a, b)
            qc.cz(a, b)
        qc.barrier(a, b)
        S.sxdg(qc, a)
        S.sxdg(qc, b)
    qc.barrier(*measured)
    for i, q in enumerate(measured):
        qc.measure(q, i)
    return qc, measured


def readout_circuit(dev, qubits, ones, delay_dt, rot=(), theta=0.0, late=()):
    """readout_pre's circuit with a delay of delay_dt on every qubit: before the x (idle in |0>), or after it for the
    qubits in `late` (idle in |1>); an rx(theta) before the measurement on the qubits in `rot`."""
    from qiskit import ClassicalRegister, QuantumCircuit
    from qiskit.circuit import Delay
    qc = QuantumCircuit(dev.num_qubits)
    qc.add_register(ClassicalRegister(len(qubits), "meas"))
    for q in qubits:
        if ones and q in late:
            qc.x(q)
            qc.append(Delay(delay_dt, "dt"), [q])
        else:
            qc.append(Delay(delay_dt, "dt"), [q])
            if ones:
                qc.x(q)
        if q in rot and theta:
            qc.rx(theta, q)
    qc.barrier(*qubits)
    for k, q in enumerate(qubits):
        qc.measure(q, k)
    return H.to_device(qc)


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    ks = [int(x) for x in a.k.split(",")]
    if any(k % 2 for k in ks) or 0 not in ks:
        raise SystemExit("STOP: every k must be even, and k = 0 must be one of them")
    kmax = max(ks)
    plan = plan_sites(dev, a.seed, a.m_edges, a.m_rot, a.m_delay)
    plan.update(r=a.r, theta=a.theta, delay_dt=a.delay_dt, move_delay=a.move_delay, k=ks, shots=a.shots,
                spacing=1, dev=dev.name)
    mult = {tuple(e): 2 * a.r + 1 for e in plan["edges"]}
    groups = E.groups_of(dev, 1)
    qs = R.working_qubits(dev)
    items = []
    for arm in ("C", "P"):
        for gi, g in enumerate(groups):
            for k in ks:
                if arm == "C":
                    qc, measured = E.circuit(dev, g, k, kmax)
                else:
                    qc, measured = scan_circuit(dev, g, k, kmax, mult)
                pl = [list(e) for e in g if arm == "P" and tuple(e) in mult]
                items.append((f"{arm}_{E.name_of(gi, k)}", qc,
                              dict(part="scan", arm=arm, group=gi, edges=[list(e) for e in g], k=k, k_max=kmax,
                                   measured=measured, spacing=1, planted_edges=pl,
                                   cz_mult=(2 * a.r + 1) if arm == "P" else 1)))
        for ones in (0, 1):
            rot = plan["rotation"] if (arm == "P" and ones == 0) else []
            late = plan["delay"] if (arm == "P" and ones == 1 and a.move_delay) else []
            qc = readout_circuit(dev, qs, ones, a.delay_dt, rot=rot, theta=a.theta, late=late)
            items.append((f"{arm}_readout_pre_ro{ones}", qc,
                          dict(part="readout", arm=arm, role=f"readout{ones}", chain=qs, measured=qs,
                               planted_rotation=rot, planted_delay=late, theta=a.theta if rot else 0.0,
                               delay_dt=a.delay_dt)))
    os.makedirs(a.out)
    json.dump(plan, open(os.path.join(a.out, "plan.json"), "w"), indent=1)
    H.write_records(dev, a.out, items, "detect_night", DRAFT, a.shots)
    est = H.assemble(dev, a.out, a.shots, len(items), dict(detect_night=plan), a.max_seconds)
    est["fez_margin_s"] = 2.0
    est["seconds_with_margin"] = round(est["seconds_formula_plus_delays"] + 2.0, 1)
    json.dump(est, open(os.path.join(a.out, "estimate.json"), "w"), indent=1)
    print(f"detect_night build: {len(items)} circuits x {a.shots} shots ({len(groups) * len(ks)} scan circuits and 2 "
          f"readout circuits per arm); planted {len(plan['edges'])} edges (each CZ x{2 * a.r + 1}), "
          f"{len(plan['rotation'])} rotations (rx {a.theta}), {len(plan['delay'])} moved delays ({a.delay_dt} dt, "
          f"moved: {bool(a.move_delay)}); formula {est['seconds_formula']} s, with the delays' term "
          f"{est['seconds_formula_plus_delays']} s, with fez's margin {est['seconds_with_margin']} s; "
          f"psf-os model {est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


# ---------------------------------------------------------------- check

def _ideal_p1_per_qubit(qc, qubits):
    """Without noise, P(1) of each qubit of a circuit without two-qubit gates (each qubit on its own)."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    small = {q: QuantumCircuit(1) for q in qubits}
    for x in qc.data:
        if x.operation.name in ("barrier", "delay", "measure"):
            continue
        q = qc.find_bit(x.qubits[0]).index
        small[q].append(x.operation, [0])
    return {q: float(Statevector(c).probabilities()[1]) for q, c in small.items()}


def _ideal_p00_per_edge(qc, group):
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    own = {q: e for e in group for q in e}
    small = {e: QuantumCircuit(2) for e in group}
    for x in qc.data:
        if x.operation.name in ("barrier", "delay", "measure"):
            continue
        qs = [qc.find_bit(q).index for q in x.qubits]
        e = own[qs[0]]
        small[e].append(x.operation, [e.index(q) for q in qs])
    return {e: float(Statevector(c).probabilities_dict().get("00", 0.0)) for e, c in small.items()}


def cmd_check(a):
    from qiskit import qpy
    from psf_os.job import delay_grid_problems
    dev = S.load_dev(a.dev)
    plan = json.load(open(os.path.join(a.out, "plan.json")))
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in sorted(os.listdir(runs)) if f.endswith(".json")}
    kmax = max(plan["k"])
    mult = {tuple(e): 2 * plan["r"] + 1 for e in plan["edges"]}
    working_e = set(E.working_edges(dev))
    failed_q = set(dev.failed_qubits)
    qs = R.working_qubits(dev)
    res, circuits = {}, []
    cover = {}
    for nm, r in recs.items():
        qc = qpy.load(open(os.path.join(runs, r["export"]["qpy"]), "rb"))[0]
        circuits.append(qc)
        c = {}
        names = {x.operation.name for x in qc.data}
        c["gates"] = "PASS" if names <= E.GATES else f"FAIL {sorted(names - E.GATES)}"
        used = {qc.find_bit(q).index for x in qc.data for q in x.qubits if x.operation.name != "barrier"}
        cz_pairs = {tuple(sorted(qc.find_bit(q).index for q in x.qubits)) for x in qc.data if x.operation.name == "cz"}
        c["failed"] = "PASS" if not (used & failed_q) and cz_pairs <= working_e else \
            f"FAIL qubits {sorted(used & failed_q)[:4]} edges {sorted(cz_pairs - working_e)[:4]}"
        if r["part"] == "scan":
            g = [tuple(e) for e in r["edges"]]
            m = mult if r["arm"] == "P" else {}
            ref, _ = E.circuit(dev, g, r["k"], kmax)
            mine, _ = scan_circuit(dev, g, r["k"], kmax, m)
            if r["arm"] == "C":
                c["same_as_edge_scan"] = "PASS" if qc == ref else "FAIL"
            else:
                one, _ = scan_circuit(dev, g, r["k"], kmax, {})
                c["mult1_is_edge_scan"] = "PASS" if one == ref else "FAIL"
                c["as_planned"] = "PASS" if qc == mine else "FAIL"
            n_cz = {e: 0 for e in g}
            for x in qc.data:
                if x.operation.name == "cz":
                    n_cz[tuple(sorted(qc.find_bit(q).index for q in x.qubits))] += 1
            wrong = {e: n for e, n in n_cz.items() if n != r["k"] * m.get(e, 1)}
            c["cz_count"] = "PASS" if not wrong else f"FAIL {list(wrong.items())[:3]}"
            p00 = _ideal_p00_per_edge(qc, g)
            c["ideal"] = "PASS" if all(abs(p - 1) < 1e-9 for p in p00.values()) else \
                f"FAIL min {min(p00.values()):.6f}"
            cover.setdefault((r["arm"], r["k"]), []).extend(g)
        else:
            c["measured"] = "PASS" if r["measured"] == qs else "FAIL"
            p1 = _ideal_p1_per_qubit(qc, qs)
            ones = r["role"] == "readout1"
            want = {q: 1.0 if ones else (math.sin(plan["theta"] / 2) ** 2 if q in r["planted_rotation"] else 0.0)
                    for q in qs}
            bad = [q for q in qs if abs(p1[q] - want[q]) > 1e-9]
            c["ideal"] = "PASS" if not bad else f"FAIL {bad[:4]}"
            # the delay sits after the x exactly on the planted-delay qubits of readout1
            late = set()
            seen_x = set()
            for x in qc.data:
                q = qc.find_bit(x.qubits[0]).index if x.qubits else None
                if x.operation.name == "x":
                    seen_x.add(q)
                elif x.operation.name == "delay" and q in seen_x:
                    late.add(q)
            c["delay_place"] = "PASS" if late == set(r["planted_delay"]) else \
                f"FAIL {sorted(late ^ set(r['planted_delay']))[:4]}"
        c["ok"] = all(v == "PASS" for v in c.values())
        res[nm] = c
    want_e = sorted(working_e)
    cover_ok = all(sorted(v) == want_e for v in cover.values()) and len(cover) == 2 * len(plan["k"])
    grid = delay_grid_problems(circuits, dev.timing)
    json.dump(dict(results=res, covers_every_working_edge=cover_ok, grid=grid),
              open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    ok = not fails and cover_ok and not grid
    print(f"detect_night check: {len(res) - len(fails)} of {len(res)} PASS; every working edge once per k and arm: "
          f"{cover_ok}; delays off the grid: {len(grid)}")
    print("detect_night check ALL PASS" if ok else "detect_night check FAILED")
    return 0 if ok else 1


# ---------------------------------------------------------------- split and score

def cmd_split(a):
    man = json.load(open(os.path.join(a.out, "job", "manifest.json")))
    raw = json.load(open(os.path.join(a.out, "job", "raw_counts.json")))
    cnt = S._counts_by_name(a.out)
    runs = os.path.join(a.out, "runs")
    for arm in ("C", "P"):
        for part in ("scan", "readout"):
            d = os.path.join(a.out, f"arm_{arm}", part)
            if os.path.exists(d):
                shutil.rmtree(d)
            os.makedirs(os.path.join(d, "runs"))
            os.makedirs(os.path.join(d, "job"))
            cells, pubs, rows = [], [], []
            for c in man["cells"]:
                nm = c["name"]
                r = json.load(open(os.path.join(runs, nm + ".json")))
                if r["arm"] != arm or r["part"] != part:
                    continue
                short = nm[2:]
                json.dump(dict(r, split_from=nm), open(os.path.join(d, "runs", short + ".json"), "w"), indent=1)
                i = len(cells)
                cells.append(dict(cell=i, name=short))
                pubs.append(dict(cell=i, point=0))
                rows.append(dict(pub=i, counts=cnt[nm]))
            json.dump(dict(cells=cells, pubs=pubs, split_from="../../job/manifest.json"),
                      open(os.path.join(d, "job", "manifest.json"), "w"), indent=1)
            json.dump(dict(fetched=raw.get("fetched"), job_id=raw.get("job_id"), status=raw.get("status"),
                           split_from="../../job/raw_counts.json", rows=rows),
                      open(os.path.join(d, "job", "raw_counts.json"), "w"))
    print("detect_night split: arm_C and arm_P written")
    return 0


def se_sites(x, n):
    """SE over sites (each site one unit, its 0/1 flag carrying shot noise and site-to-site spread):
    sqrt(p(1 - p) / n) with p = (x + 0.5) / (n + 1), so that 0 of n and n of n keep a non-zero SE. Fixed 2026-12-21."""
    if n == 0:
        return None
    p = (x + 0.5) / (n + 1)
    return math.sqrt(p * (1 - p) / n)


def rates(universe, planted, flag_c, flag_p):
    el_pl = sorted(set(planted) - flag_c)
    el_un = sorted(set(universe) - set(planted) - flag_c)
    det = sorted(set(el_pl) & flag_p)
    fal = sorted(set(el_un) & flag_p)
    dr = len(det) / len(el_pl) if el_pl else None
    fa = len(fal) / len(el_un) if el_un else None
    nf = len(det) + len(fal)
    lh = len(det) / nf if nf else None
    s_dr, s_fa, s_lh = se_sites(len(det), len(el_pl)), se_sites(len(fal), len(el_un)), se_sites(len(det), nf)
    out = dict(planted=len(planted), planted_flagged_clean=len(set(planted) & flag_c), eligible_planted=len(el_pl),
               eligible_unplanted=len(el_un), detected=len(det), false_alarms=len(fal), detected_sites=det,
               false_alarm_sites=fal, detection_rate=dr, detection_se=s_dr, false_alarm_rate=fa, false_alarm_se=s_fa,
               location_hit_rate=lh, location_hit_se=s_lh, clean_flags=len(flag_c), planted_arm_flags=len(flag_p),
               nothing=dict(detection_rate=0.0, false_alarm_rate=0.0, location_hit_rate=None))
    # words (2 SE; fixed in the draft)
    if dr is None or fa is None:
        out["word_detection"] = "NOT SCORED"
    else:
        diff_se = math.hypot(s_dr, s_fa)
        out["detection_minus_false_alarm"] = dr - fa
        out["detection_minus_false_alarm_se"] = diff_se
        out["word_detection"] = "FLAGS PLANTED SITES" if dr - fa > TWO * diff_se else "NOT SHOWN"
    out["word_false_alarm"] = "NOT SCORED" if fa is None else \
        ("FALSE ALARMS SEEN" if fa > TWO * s_fa else "NO FALSE ALARM SEEN")
    out["word_location"] = "NO NEW FLAG" if lh is None else \
        ("LANDS ON PLANTED SITES" if lh - TWO * s_lh > 0.5 else "LOCATION NOT SHOWN")
    return out


def cmd_score(a):
    cmd_split(a)          # 2026-12-21c: score splits first (one line in the procedure; split stays for a re-split)
    AE = _avoid_edges()
    plan = json.load(open(os.path.join(a.out, "plan.json")))
    flags = {}
    for arm in ("C", "P"):
        sd = os.path.join(a.out, f"arm_{arm}", "scan")
        rd = os.path.join(a.out, f"arm_{arm}", "readout")
        E.cmd_score(argparse.Namespace(out=sd))
        AE.main(sd, os.path.join(sd, "avoid.json"), DROP_TOP, Z0_BELOW)
        R.cmd_score(argparse.Namespace(out=rd, below=BELOW))
        av = json.load(open(os.path.join(sd, "avoid.json")))
        ro = json.load(open(os.path.join(rd, "readout.json")))
        sc = json.load(open(os.path.join(sd, "score.json")))
        flags[arm] = dict(
            edges_all=sorted(tuple(AE.edge_key(r["edge"])) for r in sc["rows"]),
            edges={tuple(i["qubits"]) for i in av["edges"] if set(i["reasons"]) & {"a", "b"}},
            edges_a={tuple(i["qubits"]) for i in av["edges"] if "a" in i["reasons"]},
            p0={int(q) for q, v in ro["qubits"].items() if v["p0_given_0"] < BELOW},
            p1={int(q) for q, v in ro["qubits"].items() if v["p1_given_1"] < BELOW},
            qubits=sorted(int(q) for q in ro["qubits"]))
    C, P = flags["C"], flags["P"]
    kinds = dict(
        coupler=rates(C["edges_all"], [tuple(e) for e in plan["edges"]], C["edges"], P["edges"]),
        rotation=rates(C["qubits"], plan["rotation"], C["p0"], P["p0"]),
        delay=rates(C["qubits"], plan["delay"], C["p1"], P["p1"]))   # at strength 0 the sites are still the plan's
    # beside, no word (the owner's decision 6 of 2026-12-21): the coupler kind read by reason a alone (no ranking)
    ra = rates(C["edges_all"], [tuple(e) for e in plan["edges"]], C["edges_a"], P["edges_a"])
    kinds["coupler"]["beside_reason_a_alone"] = {k: ra[k] for k in (
        "eligible_planted", "eligible_unplanted", "detected", "false_alarms", "detection_rate", "detection_se",
        "false_alarm_rate", "false_alarm_se", "location_hit_rate", "location_hit_se", "clean_flags",
        "planted_arm_flags")}
    # beside, no word: false alarms on edges sharing a qubit with a planted edge (where a misplaced flag would land)
    pq = {q for e in plan["edges"] for q in e}
    kinds["coupler"]["false_alarms_next_to_planted"] = sum(1 for e in kinds["coupler"]["false_alarm_sites"]
                                                           if set(e) & pq)
    out = dict(draft=DRAFT, plan=plan, kinds=kinds,
               rules=dict(coupler="tools/avoid_edges.py reasons a or b (drop-top 0.25)",
                          rotation=f"rule e share P(0 | |0>) below {BELOW}",
                          delay=f"rule e share P(1 | |1>) below {BELOW}"),
               se="over sites: sqrt(p(1-p)/n), p = (x + 0.5)/(n + 1)",
               words="detection: FLAGS PLANTED SITES when detection - false alarm > 2 SE (SEs in quadrature), "
                     "else NOT SHOWN; false alarm: FALSE ALARMS SEEN when rate > 2 SE, else NO FALSE ALARM SEEN; "
                     "location: LANDS ON PLANTED SITES when location-hit - 2 SE > 0.5, else LOCATION NOT SHOWN "
                     "(NO NEW FLAG when no new flag)")
    json.dump(out, open(os.path.join(a.out, "score.json"), "w"), indent=1, default=list)
    lines = ["detect_night score: planted arm against clean arm (new flags only); beside, doing nothing: 0 and 0"]
    for k, v in kinds.items():
        f = (lambda x: "none" if x is None else f"{x:.3f}")
        lines.append(f"  {k}: detection {v['detected']} of {v['eligible_planted']} = {f(v['detection_rate'])} "
                     f"(SE {f(v['detection_se'])}); false alarm {v['false_alarms']} of {v['eligible_unplanted']} = "
                     f"{f(v['false_alarm_rate'])} (SE {f(v['false_alarm_se'])}); location-hit "
                     f"{f(v['location_hit_rate'])} (SE {f(v['location_hit_se'])}); clean-arm flags {v['clean_flags']} "
                     f"(planted among them {v['planted_flagged_clean']})")
        lines.append(f"      {v['word_detection']}; {v['word_false_alarm']}; {v['word_location']}")
        if "beside_reason_a_alone" in v:
            b = v["beside_reason_a_alone"]
            lines.append(f"      beside, no word, reason a alone (NEGATIVE AT K, no ranking): detection {b['detected']} of "
                         f"{b['eligible_planted']} = {f(b['detection_rate'])} (SE {f(b['detection_se'])}); false alarm "
                         f"{b['false_alarms']} of {b['eligible_unplanted']} = {f(b['false_alarm_rate'])} (SE "
                         f"{f(b['false_alarm_se'])}); clean-arm flags {b['clean_flags']}, planted-arm flags "
                         f"{b['planted_arm_flags']}")
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--seed", type=int, default=20261221)
    b.add_argument("--m-edges", type=int, default=12)
    b.add_argument("--m-rot", type=int, default=12)
    b.add_argument("--m-delay", type=int, default=12)
    b.add_argument("--r", type=int, default=1)
    b.add_argument("--theta", type=float, default=0.8)
    b.add_argument("--delay-dt", type=int, default=10000)
    b.add_argument("--move-delay", type=int, default=1, choices=(0, 1))
    b.add_argument("--k", default="0,4,16")
    b.add_argument("--shots", type=int, default=4000)
    b.add_argument("--max-seconds", type=float, default=60)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    for nm in ("split", "score"):
        s = sub.add_parser(nm)
        s.add_argument("out")
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "split": cmd_split, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
