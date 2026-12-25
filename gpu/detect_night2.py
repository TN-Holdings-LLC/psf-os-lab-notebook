"""DRAFT (not declared), 2026-12-25: the second detection night (form B), the tool of
prereg/drafts-2026-12-24/detect_night2.md. Faults with known places are planted in arm P beside a clean arm C of the
same circuits, in one job of 34 circuits; the couplers are read per edge by the arms' difference over its SE (unrounded
d, score_raw.json), the readout kinds by rule e (share below 0.90) at three strengths.

Workplace Claude, 2026-12-25; author The Architect. Home's handover of 2026-12-25, task 5 (after the tool fixes of the
same day; decision 6 of 2026-12-24). Pass conditions: notes/drafts_2026-12-25/detect_night2/README.md. The first
night's tool gpu/detect_night.py is imported read-only (scan_circuit, the ideal-probability helpers, se_sites, rates,
split) and not changed.

Plants (sites drawn by random.Random(seed) from the device record before any data):
  - coupler: 12 working edges touching no failed qubit, no two sharing a qubit; every scan CZ of the edge played 3
    times (barriers between; CZ^3 = CZ). Read: z = (d_P - d_C) / sqrt(SE_P^2 + SE_C^2) > 4, every edge eligible.
  - rotation: 8 qubits each at rx(0.4), rx(0.8), rx(1.2), just before readout0's measurement. Read: rule e on
    P(0 | |0>), new flags only (eligible: not flagged in C).
  - delay: 8 other qubits each at 5 000, 10 000, 20 000 dt: readout1's delay moved from before the x to after it.
    Every qubit of both readout circuits carries a delay, in both arms: its strength's length on the delay qubits,
    10 000 dt on the others; in readout0 it comes first (idle in |0>, before any rx), as on the first night (the
    owner's decision of 2026-12-25).

  build  DEV OUT [--seed 20261224] [--k 0,4,16] [--shots 4000] [--max-seconds 60]
  check  OUT DEV
  fake   OUT [--seed 20261225]      made-up counts with the plants' expected effects (never a result)
  score  OUT                        splits into arm_C / arm_P (as the first night), scores each arm with
                                    gpu/edge_scan.py and gpu/readout_pre.py, then rates, SEs, words (score.json, .txt)

Reads only the device record's couplers, failed lists and instruction lengths; no error number.
"""
import argparse
import importlib.util
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import detect_night as DN  # noqa: E402  (read only)
import edge_scan as E  # noqa: E402  (read only)
import hyp_common as H  # noqa: E402  (read only: to_device, write_records, assemble, fake_counts)
import readout_pre as R  # noqa: E402  (read only: working_qubits, cmd_score)
import split1014 as S  # noqa: E402  (read only: load_dev)

DRAFT = "prereg/drafts-2026-12-24/detect_night2.md"
BELOW = 0.90                    # rule e (owner's decision of 2026-12-13)
LINE = 4.0                      # the coupler line (decided 2026-12-24, 1)
BESIDE_LINE = 3.0               # beside, no word
READOUT_BESIDE = 3.0            # beside, no word: the arms' difference over its SE
THETAS = (0.4, 0.8, 1.2)
DELAYS = (5000, 10000, 20000)
OTHER_DELAY = 10000
PER = 8
M_EDGES = 12
TWO = 2.0


def _avoid_edges():
    spec = importlib.util.spec_from_file_location("avoid_edges", os.path.join(ROOT, "tools", "avoid_edges.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---------------------------------------------------------------- plan and circuits

def plan_sites(dev, seed):
    """The draft's draw: edges (sorted, failed qubits excluded) shuffled, the first 12 sharing no qubit; then the
    working qubits sorted and shuffled with the same generator, taken 8 at a time in the order rx(0.4), rx(0.8),
    rx(1.2), 5 000, 10 000, 20 000 dt."""
    rng = random.Random(seed)
    edges = list(E.working_edges(dev))
    rng.shuffle(edges)
    used, planted = set(), []
    for e in edges:
        if len(planted) == M_EDGES:
            break
        if used & set(e):
            continue
        planted.append(e)
        used |= set(e)
    qs = list(R.working_qubits(dev))
    rng.shuffle(qs)
    rot, dly = {}, {}
    for i, th in enumerate(THETAS):
        for q in qs[i * PER:(i + 1) * PER]:
            rot[q] = th
    off = len(THETAS) * PER
    for i, d in enumerate(DELAYS):
        for q in qs[off + i * PER:off + (i + 1) * PER]:
            dly[q] = d
    return dict(seed=seed, edges=sorted([list(e) for e in planted]),
                rotation={str(q): rot[q] for q in sorted(rot)}, delay={str(q): dly[q] for q in sorted(dly)},
                rotation_by_strength={str(th): sorted(q for q in rot if rot[q] == th) for th in THETAS},
                delay_by_strength={str(d): sorted(q for q in dly if dly[q] == d) for d in DELAYS})


def readout_circuit(dev, qubits, ones, delay_of=None, late=(), rot=None):
    """readout_pre's circuit with a delay of delay_of[q] dt on every qubit: in readout1 before the x (idle in |0>), or
    after it for the qubits in `late` (idle in |1>); in readout0 first, then an rx(rot[q]) where given."""
    from qiskit import ClassicalRegister, QuantumCircuit
    from qiskit.circuit import Delay
    qc = QuantumCircuit(dev.num_qubits)
    qc.add_register(ClassicalRegister(len(qubits), "meas"))
    for q in qubits:
        if ones:
            d = delay_of[q]
            if q in late:
                qc.x(q)
                qc.append(Delay(d, "dt"), [q])
            else:
                qc.append(Delay(d, "dt"), [q])
                qc.x(q)
        else:
            qc.append(Delay(delay_of[q], "dt"), [q])
            if rot and q in rot:
                qc.rx(rot[q], q)
    qc.barrier(*qubits)
    for k, q in enumerate(qubits):
        qc.measure(q, k)
    return H.to_device(qc)


def _delay_of(plan, qs):
    dl = {int(q): d for q, d in plan["delay"].items()}
    return {q: dl.get(q, OTHER_DELAY) for q in qs}


def cmd_build(a):
    dev = S.load_dev(a.dev)
    if os.path.exists(a.out):
        raise SystemExit(f"STOP: {a.out} exists")
    ks = [int(x) for x in a.k.split(",")]
    if any(k % 2 for k in ks) or 0 not in ks:
        raise SystemExit("STOP: every k must be even, and k = 0 must be one of them")
    kmax = max(ks)
    plan = plan_sites(dev, a.seed)
    plan.update(r=1, cz_mult=3, other_delay_dt=OTHER_DELAY, k=ks, shots=a.shots, spacing=1, dev=dev.name)
    mult = {tuple(e): 3 for e in plan["edges"]}
    groups = E.groups_of(dev, 1)
    qs = R.working_qubits(dev)
    rot = {int(q): t for q, t in plan["rotation"].items()}
    dly = {int(q) for q in plan["delay"]}
    delay_of = _delay_of(plan, qs)
    items = []
    for arm in ("C", "P"):
        for gi, g in enumerate(groups):
            for k in ks:
                if arm == "C":
                    qc, measured = E.circuit(dev, g, k, kmax)
                else:
                    qc, measured = DN.scan_circuit(dev, g, k, kmax, mult)
                pl = [list(e) for e in g if arm == "P" and tuple(e) in mult]
                items.append((f"{arm}_{E.name_of(gi, k)}", qc,
                              dict(part="scan", arm=arm, group=gi, edges=[list(e) for e in g], k=k, k_max=kmax,
                                   measured=measured, spacing=1, planted_edges=pl)))
        for ones in (0, 1):
            r0 = rot if (arm == "P" and ones == 0) else {}
            late = sorted(dly) if (arm == "P" and ones == 1) else []
            qc = readout_circuit(dev, qs, ones, delay_of=delay_of, late=set(late), rot=r0)
            items.append((f"{arm}_readout_pre_ro{ones}", qc,
                          dict(part="readout", arm=arm, role=f"readout{ones}", chain=qs, measured=qs,
                               planted_rotation={str(q): t for q, t in sorted(r0.items())}, planted_delay=late,
                               delays_dt={str(q): delay_of[q] for q in qs})))
    os.makedirs(a.out)
    json.dump(plan, open(os.path.join(a.out, "plan.json"), "w"), indent=1)
    H.write_records(dev, a.out, items, "detect_night2", DRAFT, a.shots)
    est = H.assemble(dev, a.out, a.shots, len(items), dict(detect_night2=plan), a.max_seconds)
    est["fez_margin_s"] = 2.0
    est["seconds_with_margin"] = round(est["seconds_formula_plus_delays"] + 2.0, 1)
    json.dump(est, open(os.path.join(a.out, "estimate.json"), "w"), indent=1)
    print(f"detect_night2 build: {len(items)} circuits x {a.shots} shots ({len(groups) * len(ks)} scan and 2 readout "
          f"circuits per arm); planted {len(plan['edges'])} edges (each CZ x3), rotations "
          f"{ {t: len(v) for t, v in plan['rotation_by_strength'].items()} }, delays "
          f"{ {d: len(v) for d, v in plan['delay_by_strength'].items()} }; formula {est['seconds_formula']} s, with the "
          f"delays' term {est['seconds_formula_plus_delays']} s, with fez's margin {est['seconds_with_margin']} s; "
          f"psf-os model {est['psf_os_model']} s")
    return cmd_check(argparse.Namespace(out=a.out, dev=a.dev))


# ---------------------------------------------------------------- check

def cmd_check(a):
    from qiskit import qpy
    from psf_os.job import delay_grid_problems
    dev = S.load_dev(a.dev)
    plan = json.load(open(os.path.join(a.out, "plan.json")))
    runs = os.path.join(a.out, "runs")
    recs = {f[:-5]: json.load(open(os.path.join(runs, f))) for f in sorted(os.listdir(runs)) if f.endswith(".json")}
    kmax = max(plan["k"])
    mult = {tuple(e): 3 for e in plan["edges"]}
    working_e = set(E.working_edges(dev))
    failed_q = set(dev.failed_qubits)
    qs = R.working_qubits(dev)
    delay_of = _delay_of(plan, qs)
    rot = {int(q): t for q, t in plan["rotation"].items()}
    res, circuits, cover = {}, [], {}
    # the plan itself: sizes, no shared qubit, rotation and delay sites apart, none on a failed qubit
    pe = [tuple(e) for e in plan["edges"]]
    pq = [q for e in pe for q in e]
    plan_ok = (len(pe) == M_EDGES and len(set(pq)) == len(pq) and all(e in working_e for e in pe)
               and len(rot) == len(THETAS) * PER and len(plan["delay"]) == len(DELAYS) * PER
               and not (set(rot) & {int(q) for q in plan["delay"]})
               and not ((set(rot) | {int(q) for q in plan["delay"]}) & failed_q))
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
            if r["arm"] == "C":
                c["same_as_edge_scan"] = "PASS" if qc == ref else "FAIL"
            else:
                one, _ = DN.scan_circuit(dev, g, r["k"], kmax, {})
                mine, _ = DN.scan_circuit(dev, g, r["k"], kmax, m)
                c["mult1_is_edge_scan"] = "PASS" if one == ref else "FAIL"
                c["as_planned"] = "PASS" if qc == mine else "FAIL"
            n_cz = {e: 0 for e in g}
            for x in qc.data:
                if x.operation.name == "cz":
                    n_cz[tuple(sorted(qc.find_bit(q).index for q in x.qubits))] += 1
            wrong = {e: n for e, n in n_cz.items() if n != r["k"] * m.get(e, 1)}
            c["cz_count"] = "PASS" if not wrong else f"FAIL {list(wrong.items())[:3]}"
            p00 = DN._ideal_p00_per_edge(qc, g)
            c["ideal"] = "PASS" if all(abs(p - 1) < 1e-9 for p in p00.values()) else \
                f"FAIL min {min(p00.values()):.6f}"
            cover.setdefault((r["arm"], r["k"]), []).extend(g)
        else:
            c["measured"] = "PASS" if r["measured"] == qs else "FAIL"
            p1 = DN._ideal_p1_per_qubit(qc, qs)
            ones = r["role"] == "readout1"
            prot = {int(q): t for q, t in r["planted_rotation"].items()}
            if r["arm"] == "P" and not ones and prot != rot:
                c["rotation_sites"] = "FAIL"
            want = {q: 1.0 if ones else (math.sin(prot[q] / 2) ** 2 if q in prot else 0.0) for q in qs}
            bad = [q for q in qs if abs(p1[q] - want[q]) > 1e-9]
            c["ideal"] = "PASS" if not bad else f"FAIL {bad[:4]}"
            late, seen_x, dlen = set(), set(), {}
            for x in qc.data:
                q = qc.find_bit(x.qubits[0]).index if x.qubits else None
                if x.operation.name == "x":
                    seen_x.add(q)
                elif x.operation.name == "delay":
                    dlen[q] = dlen.get(q, 0) + int(x.operation.duration)
                    if q in seen_x:
                        late.add(q)
            want_late = set(int(q) for q in r["planted_delay"])
            if r["arm"] == "P" and ones and want_late != {int(q) for q in plan["delay"]}:
                c["delay_sites"] = "FAIL"
            c["delay_place"] = "PASS" if late == want_late else f"FAIL {sorted(late ^ want_late)[:4]}"
            want_len = {q: delay_of[q] for q in qs}
            c["delay_length"] = "PASS" if dlen == want_len else \
                f"FAIL {[q for q in set(dlen) | set(want_len) if dlen.get(q) != want_len.get(q)][:4]}"
        c["ok"] = all(v == "PASS" for v in c.values())
        res[nm] = c
    want_e = sorted(working_e)
    cover_ok = all(sorted(v) == want_e for v in cover.values()) and len(cover) == 2 * len(plan["k"])
    grid = delay_grid_problems(circuits, dev.timing)
    json.dump(dict(results=res, plan_ok=plan_ok, covers_every_working_edge=cover_ok, grid=grid),
              open(os.path.join(a.out, "check.json"), "w"), indent=1)
    fails = [k for k, v in res.items() if not v["ok"]]
    for k in fails:
        print(f"FAIL {k}: " + ", ".join(f"{x} {y}" for x, y in res[k].items() if y not in ("PASS", True, False)))
    ok = not fails and cover_ok and plan_ok and not grid
    print(f"detect_night2 check: {len(res) - len(fails)} of {len(res)} PASS; plan as drawn: {plan_ok}; every working "
          f"edge once per k and arm: {cover_ok}; delays off the grid: {len(grid)}")
    print("detect_night2 check ALL PASS" if ok else "detect_night2 check FAILED")
    return 0 if ok else 1


# ---------------------------------------------------------------- fake (made-up counts; never a result)

def cmd_fake(a):
    """Made-up <Z>: scan qubits z0 0.95 times 0.99 per CZ played (a planted edge plays each scan CZ 3 times);
    readout0 share P(0|0) 1 - sin^2(theta/2) on rotation qubits of P, 1 elsewhere; readout1 P(1|1) 0.97, times
    exp(-t / 100 us) on P's delay qubits (dt 4 ns)."""
    plan = json.load(open(os.path.join(a.out, "plan.json")))
    rot = {int(q): t for q, t in plan["rotation"].items()}
    dly = {int(q): d for q, d in plan["delay"].items()}

    def z(r, q):
        if r["part"] == "scan":
            m = 3 if r["arm"] == "P" and any(q in e for e in r["planted_edges"]) else 1
            return 0.95 * 0.99 ** (r["k"] * m)
        if r["role"] == "readout0":
            p1 = math.sin(rot[q] / 2) ** 2 if (r["arm"] == "P" and q in rot) else 0.0
            return 1 - 2 * p1
        p11 = 0.97 * (math.exp(-dly[q] * 4e-9 / 100e-6) if (r["arm"] == "P" and q in dly) else 1.0)
        return 1 - 2 * p11
    H.fake_counts(a.out, z, a.seed)
    print("detect_night2 fake: made-up counts written (never a result)")
    return 0


# ---------------------------------------------------------------- score

def _coupler(sd_c, sd_p, planted, line):
    rc = {tuple(sorted((r["a"], r["b"]))): r for r in json.load(open(os.path.join(sd_c, "score_raw.json")))["rows"]}
    rp = {tuple(sorted((r["a"], r["b"]))): r for r in json.load(open(os.path.join(sd_p, "score_raw.json")))["rows"]}
    zs = {}
    for e in sorted(set(rc) & set(rp)):
        s = math.hypot(rc[e]["se_raw"], rp[e]["se_raw"])
        zs[e] = (rp[e]["d_raw"] - rc[e]["d_raw"]) / s if s > 0 else 0.0
    flag = {e for e, v in zs.items() if v > line}
    return zs, DN.rates(sorted(zs), planted, set(), flag)


def _readout_flags(rd):
    ro = json.load(open(os.path.join(rd, "readout.json")))
    return ro, {int(q) for q, v in ro["qubits"].items() if v["p0_given_0"] < BELOW}, \
        {int(q) for q, v in ro["qubits"].items() if v["p1_given_1"] < BELOW}


def _strength_word(sites, flag_c, flag_p, fa, fa_se):
    el = sorted(set(sites) - flag_c)
    det = sorted(set(el) & flag_p)
    dr = len(det) / len(el) if el else None
    se = DN.se_sites(len(det), len(el))
    out = dict(sites=len(sites), eligible=len(el), detected=len(det), detected_sites=det, detection_rate=dr,
               detection_se=se)
    if dr is None or fa is None:
        out["word"] = "NOT SCORED"
    else:
        dse = math.hypot(se, fa_se)
        out["detection_minus_false_alarm"], out["detection_minus_false_alarm_se"] = dr - fa, dse
        out["word"] = "FLAGS AT THIS STRENGTH" if dr - fa > TWO * dse else "NOT SHOWN AT THIS STRENGTH"
    return out


def cmd_score(a):
    DN.cmd_split(a)
    AE = _avoid_edges()
    plan = json.load(open(os.path.join(a.out, "plan.json")))
    planted = [tuple(e) for e in plan["edges"]]
    for arm in ("C", "P"):
        sd = os.path.join(a.out, f"arm_{arm}", "scan")
        E.cmd_score(argparse.Namespace(out=sd))
        AE.main(sd, os.path.join(sd, "avoid.json"), DN.DROP_TOP, DN.Z0_BELOW)
        R.cmd_score(argparse.Namespace(out=os.path.join(a.out, f"arm_{arm}", "readout"), below=BELOW))
    sdc, sdp = (os.path.join(a.out, f"arm_{x}", "scan") for x in "CP")
    zs, coupler = _coupler(sdc, sdp, planted, LINE)
    _, c3 = _coupler(sdc, sdp, planted, BESIDE_LINE)
    beside_keys = ("detected", "false_alarms", "detection_rate", "detection_se", "false_alarm_rate", "false_alarm_se",
                   "location_hit_rate", "location_hit_se", "planted_arm_flags")
    coupler["beside_3_se"] = {k: c3[k] for k in beside_keys}
    coupler["z_planted"] = {f"{a_}-{b_}": round(zs[(a_, b_)], 4) for a_, b_ in planted if (a_, b_) in zs}
    if (39, 53) in zs:
        coupler["z_39_53"] = round(zs[(39, 53)], 4)
    # beside, no word: the first night's rule (reasons a or b; eligible: not flagged in C)
    fl = {}
    for arm, sd in (("C", sdc), ("P", sdp)):
        av = json.load(open(os.path.join(sd, "avoid.json")))
        fl[arm] = {tuple(i["qubits"]) for i in av["edges"] if set(i["reasons"]) & {"a", "b"}}
    fn = DN.rates(sorted(zs), planted, fl["C"], fl["P"])
    coupler["beside_first_night_rule"] = {k: fn[k] for k in beside_keys + ("eligible_planted", "eligible_unplanted")}
    # readout kinds
    roC, p0C, p1C = _readout_flags(os.path.join(a.out, "arm_C", "readout"))
    roP, p0P, p1P = _readout_flags(os.path.join(a.out, "arm_P", "readout"))
    qs = sorted(int(q) for q in roC["qubits"])
    kinds = dict(coupler=coupler)
    for kind, sites_by, fc, fp, key, sek in (
            ("rotation", plan["rotation_by_strength"], p0C, p0P, "p0_given_0", "se0"),
            ("delay", plan["delay_by_strength"], p1C, p1P, "p1_given_1", "se1")):
        allsites = sorted(q for v in sites_by.values() for q in v)
        k = DN.rates(qs, allsites, fc, fp)
        k["by_strength"] = {s: _strength_word(v, fc, fp, k["false_alarm_rate"], k["false_alarm_se"])
                            for s, v in sites_by.items()}
        # beside, no word: the arms' difference over its SE (> 3), the VS's proposal
        diff = {}
        for q in qs:
            c, p = roC["qubits"][str(q)], roP["qubits"][str(q)]
            s = math.hypot(c[sek], p[sek])
            diff[q] = (c[key] - p[key]) / s if s > 0 else 0.0
        flag_d = {q for q, v in diff.items() if v > READOUT_BESIDE}
        bd = DN.rates(qs, allsites, set(), flag_d)
        k["beside_arms_difference"] = {**{x: bd[x] for x in beside_keys},
                                       "by_strength": {s: len(set(v) & flag_d) for s, v in sites_by.items()}}
        kinds[kind] = k
    out = dict(draft=DRAFT, plan=plan, kinds=kinds,
               rules=dict(coupler=f"z = (d_P - d_C) / sqrt(SE_P^2 + SE_C^2) > {LINE}, unrounded (score_raw.json), "
                                  "every edge eligible",
                          rotation=f"rule e share P(0 | |0>) below {BELOW}; new flags only",
                          delay=f"rule e share P(1 | |1>) below {BELOW}; new flags only"),
               se="over sites: sqrt(p(1-p)/n), p = (x + 0.5)/(n + 1)",
               words="DN-1 FLAGS PLANTED SITES when detection - false alarm > 2 SE (SEs in quadrature), else NOT "
                     "SHOWN; DN-1s FLAGS AT THIS STRENGTH when that strength's detection - the kind's false alarm > "
                     "2 SE, else NOT SHOWN AT THIS STRENGTH; DN-2 FALSE ALARMS SEEN when rate > 2 SE, else NO FALSE "
                     "ALARM SEEN; DN-3 LANDS ON PLANTED SITES when location-hit - 2 SE > 0.5, else LOCATION NOT SHOWN "
                     "(NO NEW FLAG when no new flag)")
    json.dump(out, open(os.path.join(a.out, "score.json"), "w"), indent=1, default=list)
    f = (lambda x: "none" if x is None else f"{x:.3f}")
    lines = ["detect_night2 score: arm P against arm C; beside, doing nothing: 0 and 0"]
    for k, v in kinds.items():
        lines.append(f"  {k}: detection {v['detected']} of {v['eligible_planted']} = {f(v['detection_rate'])} "
                     f"(SE {f(v['detection_se'])}); false alarm {v['false_alarms']} of {v['eligible_unplanted']} = "
                     f"{f(v['false_alarm_rate'])} (SE {f(v['false_alarm_se'])}); location-hit "
                     f"{f(v['location_hit_rate'])} (SE {f(v['location_hit_se'])})")
        lines.append(f"      DN-1 {v['word_detection']}; DN-2 {v['word_false_alarm']}; DN-3 {v['word_location']}")
        for s, w in v.get("by_strength", {}).items():
            lines.append(f"      DN-1s {s}: {w['detected']} of {w['eligible']} = {f(w['detection_rate'])} "
                         f"(SE {f(w['detection_se'])}): {w['word']}")
        if "beside_3_se" in v:
            b = v["beside_3_se"]
            lines.append(f"      beside, no word, 3 SE: detection {b['detected']}, false alarms {b['false_alarms']}; "
                         f"first night's rule: detection {v['beside_first_night_rule']['detected']} of "
                         f"{v['beside_first_night_rule']['eligible_planted']}, false alarms "
                         f"{v['beside_first_night_rule']['false_alarms']}; z of planted edges {v['z_planted']}"
                         + (f"; z 39-53 {v['z_39_53']}" if "z_39_53" in v else ""))
        if "beside_arms_difference" in v:
            b = v["beside_arms_difference"]
            lines.append(f"      beside, no word, arms' difference > {READOUT_BESIDE} SE: detection {b['detected']} "
                         f"(by strength {b['by_strength']}), false alarms {b['false_alarms']}")
    open(os.path.join(a.out, "score.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("dev")
    b.add_argument("out")
    b.add_argument("--seed", type=int, default=20261224)
    b.add_argument("--k", default="0,4,16")
    b.add_argument("--shots", type=int, default=4000)
    b.add_argument("--max-seconds", type=float, default=60)
    c = sub.add_parser("check")
    c.add_argument("out")
    c.add_argument("dev")
    k = sub.add_parser("fake")
    k.add_argument("out")
    k.add_argument("--seed", type=int, default=20261225)
    for nm in ("split", "score"):
        s = sub.add_parser(nm)
        s.add_argument("out")
    a = ap.parse_args()
    return {"build": cmd_build, "check": cmd_check, "fake": cmd_fake, "split": DN.cmd_split,
            "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
