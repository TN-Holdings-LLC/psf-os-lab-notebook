"""The second detection night 2026-12-26 (prereg/detect_night2_2026-12-26.md, 6fbf6482), second hand.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-26)

Own code only: none of the notebook's gpu/, tools/, reproduce.py is run or imported. qiskit reads the QPY files only.
Reused from my own 2026-12-23 second hand (night_detect_1223.py, a copy of home_1223/vs_detect_second_hand/night_detect.py):
the circuit tokens and one-qubit matrices, the scan check, the z per clbit, the scan scores (d, SE, mean <Z> at k = 16),
the readout shares and the SE over sites. New here: the draw at 3 strengths, the delays per qubit in both readout
circuits, the coupler rule z > 4 on unrounded d, the strengths' words, and the beside readings.
Usage:
  python night_detect2.py compute <night folder> <notebook clone> <out folder>   # reads no score of the record
  python night_detect2.py compare <night folder> <notebook clone> <out folder>   # the last step
"""
import hashlib
import io
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import second_hand_common as C  # noqa: E402
import night_detect_1223 as D1  # noqa: E402

SEED = 20261224
K_MAX = 16
LINE = 0.90
ZLINE = 4.0
OTHER_DT = 10000
CZ_MULT = 3
ROT = (0.4, 0.8, 1.2)
DEL = (5000, 10000, 20000)
as_list, ek, tokens, mat, same_up_to_phase, rx, cz_len, se_sites, zs = (D1.as_list, D1.ek, D1.tokens, D1.mat,
                                                                       D1.same_up_to_phase, D1.rx, D1.cz_len, D1.se_sites, D1.zs)


def draw(dev):
    """Section 3: working edges touching no failed qubit, sorted, shuffled, first 12 sharing no qubit; then the
    working qubits sorted and shuffled with the same generator: 8 per strength, rotation then delay."""
    failed_c = [list(c) for c in dev["failed_couplers"]]
    failed_q = set(dev["failed_qubits"])
    working = [c for c in dev["couplers"] if list(c) not in failed_c and not (set(c) & failed_q)]
    edges = sorted({(min(c), max(c)) for c in working})
    rng = random.Random(SEED)
    sh = list(edges)
    rng.shuffle(sh)
    plant_e, used = [], set()
    for a, b in sh:
        if a in used or b in used:
            continue
        plant_e.append((a, b))
        used.update((a, b))
        if len(plant_e) == 12:
            break
    qubits = sorted(q for q in range(dev["num_qubits"]) if q not in failed_q)
    q2 = list(qubits)
    rng.shuffle(q2)
    rot = {s: sorted(q2[8 * i:8 * i + 8]) for i, s in enumerate(ROT)}
    dl = {s: sorted(q2[24 + 8 * i:24 + 8 * i + 8]) for i, s in enumerate(DEL)}
    return dict(edges=edges, qubits=qubits, plant_edges=sorted(plant_e), rotation=rot, delay=dl)


def delay_of(dr):
    d = {q: OTHER_DT for q in dr["qubits"]}
    for s, qs in dr["delay"].items():
        for q in qs:
            d[q] = s
    return d


def check_scan(it, dev, plant_e):
    """As 2026-12-23 (D1.check_scan) with the night's CZ multiplicity 3."""
    return D1.check_scan(it, dev, plant_e)


def check_readout(it, rot_of, del_set, dlen):
    r = it["run"]
    arm, role = r["arm"], r["role"]
    chain = as_list(r["chain"])
    tk = tokens(it["qc"])
    bad = []
    for q in chain:
        t = tk.get(q, [])
        d = ("delay", dlen[q], "dt")
        if role == "readout0":
            if arm == "P" and q in rot_of:
                g = t[1:-2]
                ok = t[0] == d and t[-2:] == [("BAR",), ("measure",)] and bool(g) and same_up_to_phase(mat(g), rx(rot_of[q]))
            else:
                ok = t == [d, ("BAR",), ("measure",)]
        else:
            if arm == "P" and q in del_set:
                ok = t == [("x",), d, ("BAR",), ("measure",)]
            else:
                ok = t == [d, ("x",), ("BAR",), ("measure",)]
        if not ok:
            bad.append(q)
    stray = [q for q, t in tk.items() if q not in chain and t]
    run_d = {int(k): v for k, v in (json.loads(r["delays_dt"]) if isinstance(r["delays_dt"], str) else r["delays_dt"]).items()}
    pr = r.get("planted_rotation", {})
    pr = json.loads(pr) if isinstance(pr, str) else pr
    pd = as_list(r.get("planted_delay", []))
    return dict(qubits=len(chain), bad=bad, stray=stray, bit_order=it["bit_order_ok"],
                measured_ok=as_list(r["measured"]) == chain, run_delays_ok=run_d == {q: dlen[q] for q in chain},
                planted_in_run=[{int(k): float(v) for k, v in pr.items()}, sorted(pd)])


def scan_scores(items, arm):
    per = {}
    for it in items:
        r = it["run"]
        if r["part"] != "scan" or r["arm"] != arm:
            continue
        edges = [tuple(e) for e in as_list(r["edges"])]
        z = zs(it["counts"], len(as_list(r["measured"])))
        for i, e in enumerate(edges):
            per.setdefault(e, {})[int(r["k"])] = (z[2 * i], z[2 * i + 1])
    out = {}
    for e, v in per.items():
        (za0, sa0, _), (zb0, sb0, _) = v[0]
        (za, sa, _), (zb, sb, _) = v[16]
        d = (za0 + zb0) / 2 - (za + zb) / 2
        se = math.sqrt(sa0 ** 2 + sa ** 2 + sb0 ** 2 + sb ** 2) / 2
        m16 = (za + zb) / 2
        se16 = math.sqrt(sa ** 2 + sb ** 2) / 2
        out[e] = dict(d=d, se=se, m16=m16, se16=se16, neg=m16 < -2 * se16, z={str(k): [v[k][0][0], v[k][1][0]] for k in v})
    n_top = round(len(out) * 0.25)
    order = sorted(out, key=lambda e: (-round(out[e]["d"], 4), e))      # the first night's rule (4 places), beside only
    top = set(order[:n_top])
    for e in out:
        out[e]["top"] = e in top
        out[e]["flag_first_night"] = out[e]["neg"] or out[e]["top"]
    return out, n_top


def readout_scores(items, arm):
    sh = {}
    for it in items:
        r = it["run"]
        if r["part"] != "readout" or r["arm"] != arm:
            continue
        key = "p0_given_0" if r["role"] == "readout0" else "p1_given_1"
        meas = as_list(r["measured"])
        z = zs(it["counts"], len(meas))
        n = sum(it["counts"].values())
        for j, q in enumerate(meas):
            p0 = z[j][2]
            p = p0 if key == "p0_given_0" else 1 - p0
            sh.setdefault(q, {})[key] = p
            sh[q][key + "_se"] = math.sqrt(p * (1 - p) / n)
    return sh


def rate(x, n):
    return [x, n, x / n if n else None, se_sites(x, n)]


def rates(sites, planted, flag_c, flag_p, by_strength=None):
    """Section 4: only new flags (in P, not in C); eligible = not flagged in C."""
    elig_p = [s for s in sites if s in planted and not flag_c[s]]
    elig_u = [s for s in sites if s not in planted and not flag_c[s]]
    tp = [s for s in elig_p if flag_p[s]]
    fp = [s for s in elig_u if flag_p[s]]
    new = [s for s in sites if flag_p[s] and not flag_c[s]]
    hit = [s for s in new if s in planted]
    det, fa, loc = rate(len(tp), len(elig_p)), rate(len(fp), len(elig_u)), rate(len(hit), len(new))
    dn1 = "FLAGS PLANTED SITES" if det[2] - fa[2] > 2 * math.sqrt(det[3] ** 2 + fa[3] ** 2) else "NOT SHOWN"
    dn2 = "FALSE ALARMS SEEN" if fa[2] > 2 * fa[3] else "NO FALSE ALARM SEEN"
    dn3 = "NO NEW FLAG" if not new else ("LANDS ON PLANTED SITES" if loc[2] - 2 * loc[3] > 0.5 else "LOCATION NOT SHOWN")
    out = dict(detection=det, false_alarm=fa, location=loc, DN1=dn1, DN2=dn2, DN3=dn3,
               clean_flags=sum(flag_c[s] for s in sites), clean_flags_planted=sum(flag_c[s] for s in sites if s in planted),
               new_flags=sorted(new), false_alarm_sites=sorted(fp), detected_sites=sorted(tp),
               clean_flag_sites=sorted(s for s in sites if flag_c[s]))
    if by_strength:
        out["by_strength"] = {}
        for st, qs in by_strength.items():
            el = [s for s in qs if not flag_c[s]]
            dt = rate(sum(flag_p[s] for s in el), len(el))
            w = ("FLAGS AT THIS STRENGTH" if dt[2] - fa[2] > 2 * math.sqrt(dt[3] ** 2 + fa[3] ** 2)
                 else "NOT SHOWN AT THIS STRENGTH")
            out["by_strength"][str(st)] = dict(detection=dt, DN1s=w, detected_sites=sorted(s for s in el if flag_p[s]))
    return out


def fmt(v):
    x, n, p, s = v
    return f"{x} of {n} = {p:.4f} (SE {s:.4f})" if n else f"{x} of {n}"


def section_3b(nb):
    decl = open(os.path.join(nb, "prereg/detect_night2_2026-12-26.md"), encoding="utf-8").read()
    sec = decl[decl.index("**3b."):decl.index("Shots 4 000")]
    flat = " ".join(sec.split())
    import re
    edges = sorted(tuple(map(int, x.split("-"))) for x in re.findall(r"\b(\d+-\d+)\b", flat.split("coupler edges:")[1].split(";")[0]))

    def nums(after, before):
        part = flat.split(after, 1)[1].split(before, 1)[0]
        return sorted(int(x) for x in re.findall(r"\b\d+\b", part))
    rot = {0.4: nums("rx(0.4):", ";"), 0.8: nums("rx(0.8):", ";"), 1.2: nums("rx(1.2):", ";")}
    dl = {5000: nums("5 000 dt:", ";"), 10000: nums("10 000 dt:", ";"), 20000: nums("20 000 dt:", ".")}
    return dict(edges=edges, rotation=rot, delay=dl)


def compute(night, nb, out_dir):
    out, L = {}, []
    dev = C.load(os.path.join(night, "fetch_in/ibm_fez/dev/device.json"))
    dr = draw(dev)
    plan = C.load(os.path.join(night, "detect/plan.json"))
    exp = C.load(os.path.join(nb, "prereg/detect_night2_expected_2026-12-26.json"))
    s3b = section_3b(nb)
    plant_e = set(dr["plant_edges"])
    rot_of = {q: s for s, qs in dr["rotation"].items() for q in qs}
    del_set = {q for qs in dr["delay"].values() for q in qs}
    dlen = delay_of(dr)
    out["draw"] = dict(working_edges=len(dr["edges"]), working_qubits=len(dr["qubits"]), edges=[list(e) for e in dr["plant_edges"]],
                       rotation={str(k): v for k, v in dr["rotation"].items()}, delay={str(k): v for k, v in dr["delay"].items()})
    norm_plan = dict(edges=sorted(map(tuple, plan["edges"])),
                     rotation={float(s): sorted(v) for s, v in plan["rotation_by_strength"].items()},
                     delay={int(s): sorted(v) for s, v in plan["delay_by_strength"].items()})
    norm_exp = dict(edges=sorted(map(tuple, exp["edges"])),
                    rotation={float(s): sorted(v) for s, v in exp["rotation_by_strength"].items()},
                    delay={int(s): sorted(v) for s, v in exp["delay_by_strength"].items()})
    mine = dict(edges=dr["plant_edges"], rotation=dr["rotation"], delay=dr["delay"])
    plan_maps_ok = ({int(k): float(v) for k, v in plan["rotation"].items()} == rot_of
                    and {int(k): int(v) for k, v in plan["delay"].items()} == {q: s for s, qs in dr["delay"].items() for q in qs})
    out["same_as_plan"] = mine == norm_plan and plan_maps_ok
    out["same_as_expected_json"] = mine == norm_exp
    out["same_as_3b"] = mine == s3b
    L.append(f"draw (seed {SEED}, fetch_in record): {len(dr['edges'])} working edges, {len(dr['qubits'])} working qubits")
    L.append("  coupler: " + ", ".join(ek(e) for e in dr["plant_edges"]))
    for s, qs in dr["rotation"].items():
        L.append(f"  rx({s}): " + ", ".join(map(str, qs)))
    for s, qs in dr["delay"].items():
        L.append(f"  {s} dt: " + ", ".join(map(str, qs)))
    L.append(f"  same as plan.json: {out['same_as_plan']}; as the expected json: {out['same_as_expected_json']}; "
             f"as the declaration's 3b lists: {out['same_as_3b']}")
    dev24 = C.load(os.path.join(nb, "results/demon-q90-vt-night-2026-12-24/fetch_in/ibm_fez/dev/device.json"))
    t = lambda d: json.loads(d["timing"]) if isinstance(d["timing"], str) else d["timing"]
    same_inputs = dict(couplers=dev["couplers"] == dev24["couplers"], failed_couplers=dev["failed_couplers"] == dev24["failed_couplers"],
                       failed_qubits=dev["failed_qubits"] == dev24["failed_qubits"],
                       cz_lengths=t(dev)["durations"]["cz"] == t(dev24)["durations"]["cz"])
    out["draw_inputs_same_as_2026_12_24"] = same_inputs
    L.append(f"  what the draw and build read, same as the 2026-12-24 record (3b's): {same_inputs}")

    # circuits
    from qiskit import qpy
    man, items = C.read_job(night, "detect")
    arms = {a: sum(it["run"]["arm"] == a for it in items) for a in "CP"}
    L.append("")
    L.append(f"circuits {len(items)}; arm C {arms['C']}, arm P {arms['P']}; shots {man['shots']}")
    checks, sha = {}, {}
    for it in items:
        n = it["name"]
        raw = open(os.path.join(night, "detect/runs", n + ".qpy"), "rb").read()
        sha[n] = hashlib.sha256(raw).hexdigest()
        same_job = [str(x) for x in qpy.load(io.BytesIO(raw))[0].data] == [str(x) for x in it["qc"].data]
        if it["run"]["part"] == "scan":
            c = check_scan(it, dev, plant_e)
            run_pl = sorted(tuple(e) for e in as_list(it["run"].get("planted_edges", [])))
            on = {tuple(x) for x in as_list(it["run"]["edges"])}
            c["planted_in_run_ok"] = run_pl == (sorted(e for e in plant_e if e in on) if it["run"]["arm"] == "P" else [])
        else:
            c = check_readout(it, rot_of, del_set, dlen)
            want = ([rot_of, []] if it["run"]["role"] == "readout0" else [{}, sorted(del_set)]) if it["run"]["arm"] == "P" else [{}, []]
            c["planted_in_run_ok"] = c["planted_in_run"] == want
            c["planted_in_run"] = [{str(k): v for k, v in c["planted_in_run"][0].items()}, c["planted_in_run"][1]]
        c["same_as_job_circuit"] = same_job
        checks[n] = c
    scan_items = [it for it in items if it["run"]["part"] == "scan"]
    groups = {}
    for it in scan_items:
        r = it["run"]
        groups.setdefault((r["arm"], r["k"]), []).extend(tuple(e) for e in as_list(r["edges"]))
    part_ok = all(sorted(v) == dr["edges"] for v in groups.values())
    all_ok = all(not c["bad"] and not c["stray"] and c["bit_order"] and c["measured_ok"] and c["same_as_job_circuit"]
                 and c.get("planted_in_run_ok", True) and c.get("run_delays_ok", True) for c in checks.values())
    sha_exp = {n: sha[n] == exp["circuits_sha256"].get(n) for n in sha}
    man_sha = {c["name"]: c["qpy_sha256"] == sha[c["name"]] for c in man["cells"]}
    out.update(circuit_checks=checks, every_edge_once_per_arm_and_k=part_ok, circuits_ok=all_ok, qpy_sha256=sha,
               qpy_sha256_same_as_expected_json=sha_exp, manifest_qpy_sha_same=man_sha)
    L.append(f"  every circuit as rebuilt (scan: sx, delay m(16-k)L_cz, k m CZ with barriers, sx^-1, m = 3 on planted edges in P; "
             f"readout: each qubit's delay (strength or 10 000 dt) while in |0>, rx(s) before readout0's measure, readout1's "
             f"delay after the x on planted qubits): {all_ok}")
    L.append(f"  every working edge once per arm and k: {part_ok}")
    L.append(f"  qpy sha256 as the expected json (made on the 2026-12-24 record): {sum(sha_exp.values())} of {len(sha)}; "
             f"manifest qpy_sha256: {sum(man_sha.values())} of {len(sha)}")
    bad_n = [n for n, c in checks.items() if c["bad"] or c["stray"]]
    if bad_n:
        L.append(f"  circuits with a difference: {bad_n}")

    # scores
    sc = {a: scan_scores(items, a) for a in "CP"}
    ro = {a: readout_scores(items, a) for a in "CP"}
    edges = dr["edges"]
    S = {a: sc[a][0] for a in "CP"}
    zed = {e: (S["P"][e]["d"] - S["C"][e]["d"]) / math.sqrt(S["P"][e]["se"] ** 2 + S["C"][e]["se"] ** 2) for e in edges}
    no_c = {e: False for e in edges}
    kinds = {}
    kinds["coupler"] = rates(edges, plant_e, no_c, {e: zed[e] > ZLINE for e in edges})
    beside = {}
    beside["coupler_3SE"] = rates(edges, plant_e, no_c, {e: zed[e] > 3 for e in edges})
    beside["coupler_first_night_rule"] = rates(edges, plant_e, {e: S["C"][e]["flag_first_night"] for e in edges},
                                               {e: S["P"][e]["flag_first_night"] for e in edges})
    qs = sorted(ro["C"])
    rc = {q: ro["C"][q]["p0_given_0"] < LINE for q in qs}
    rp = {q: ro["P"][q]["p0_given_0"] < LINE for q in qs}
    kinds["rotation"] = rates(qs, set(rot_of), rc, rp, dr["rotation"])
    dc = {q: ro["C"][q]["p1_given_1"] < LINE for q in qs}
    dp = {q: ro["P"][q]["p1_given_1"] < LINE for q in qs}
    kinds["delay"] = rates(qs, del_set, dc, dp, dr["delay"])
    zr = {q: (ro["C"][q]["p0_given_0"] - ro["P"][q]["p0_given_0"]) / math.sqrt(ro["C"][q]["p0_given_0_se"] ** 2 + ro["P"][q]["p0_given_0_se"] ** 2 or 1e-300) for q in qs}
    zd = {q: (ro["C"][q]["p1_given_1"] - ro["P"][q]["p1_given_1"]) / math.sqrt(ro["C"][q]["p1_given_1_se"] ** 2 + ro["P"][q]["p1_given_1_se"] ** 2 or 1e-300) for q in qs}
    nq = {q: False for q in qs}
    beside["rotation_arms_difference_3SE"] = rates(qs, set(rot_of), nq, {q: zr[q] > 3 for q in qs}, dr["rotation"])
    beside["delay_arms_difference_3SE"] = rates(qs, del_set, nq, {q: zd[q] > 3 for q in qs}, dr["delay"])
    for k in ("coupler",):
        for f in ("new_flags", "false_alarm_sites", "detected_sites", "clean_flag_sites"):
            kinds[k][f] = [ek(e) for e in kinds[k][f]]
    for k in ("coupler_3SE", "coupler_first_night_rule"):
        for f in ("new_flags", "false_alarm_sites", "detected_sites", "clean_flag_sites"):
            beside[k][f] = [ek(e) for e in beside[k][f]]
    out["kinds"] = kinds
    out["beside"] = beside
    out["scan"] = {a: {ek(e): v for e, v in S[a].items()} for a in "CP"}
    out["z_per_edge"] = {ek(e): zed[e] for e in edges}
    out["readout"] = {a: {str(q): v for q, v in ro[a].items()} for a in "CP"}
    out["readout_z"] = dict(rotation={str(q): zr[q] for q in qs}, delay={str(q): zd[q] for q in qs})
    out["n_top_first_night"] = sc["C"][1]
    L.append("")
    L.append(f"scores: {len(edges)} edges, coupler z = (d_P - d_C)/sqrt(SE_P^2 + SE_C^2) > {ZLINE} (d unrounded); "
             f"{len(qs)} qubits, readout line {LINE}")
    for k, v in kinds.items():
        L.append(f"{k}: detection {fmt(v['detection'])}; false alarm {fmt(v['false_alarm'])}; location {fmt(v['location'])}")
        L.append(f"   DN-1 {v['DN1']} / DN-2 {v['DN2']} / DN-3 {v['DN3']}; clean-arm flags {v['clean_flags']} "
                 f"(planted among them {v['clean_flags_planted']}); new flags {v['new_flags']}")
        for st, w in v.get("by_strength", {}).items():
            L.append(f"   strength {st}: detection {fmt(w['detection'])}: DN-1s {w['DN1s']}; found {w['detected_sites']}")
    L.append("")
    L.append("beside (no words):")
    for k, v in beside.items():
        L.append(f"  {k}: detection {fmt(v['detection'])}; false alarm {fmt(v['false_alarm'])}; location {fmt(v['location'])}; "
                 f"new flags {len(v['new_flags'])}" + (f"; clean-arm flags {v['clean_flags']}" if v['clean_flags'] else ""))
        for st, w in v.get("by_strength", {}).items():
            L.append(f"     strength {st}: {fmt(w['detection'])}")
    L.append(f"  coupler edges above 3 SE: {sum(z > 3 for z in zed.values())}, above 4 SE: {sum(z > 4 for z in zed.values())}, "
             f"below -3 SE: {sum(z < -3 for z in zed.values())} {[ek(e) for e in edges if zed[e] < -3]}")
    L.append("planted edges: d (SE) C -> P, z")
    for e in sorted(plant_e):
        c, p = S["C"][e], S["P"][e]
        L.append(f"  {ek(e)}: {c['d']:+.4f} ({c['se']:.4f}) -> {p['d']:+.4f} ({p['se']:.4f}); z {zed[e]:+.2f}")
    L.append(f"  39-53 drawn again: {(39, 53) in plant_e}" + (f"; its z {zed[(39, 53)]:+.2f}" if (39, 53) in zed else ""))
    top_un = sorted((e for e in edges if e not in plant_e), key=lambda e: -zed[e])[:5]
    L.append("  largest z among unplanted edges: " + ", ".join(f"{ek(e)} {zed[e]:+.2f}" for e in top_un))
    L.append("planted rotation qubits: P(0|0) C -> P")
    for s, qs_ in dr["rotation"].items():
        L.append(f"  rx({s}): " + ", ".join(f"{q} {ro['C'][q]['p0_given_0']:.4f}->{ro['P'][q]['p0_given_0']:.4f}" for q in qs_))
    L.append("planted delay qubits: P(1|1) C -> P")
    for s, qs_ in dr["delay"].items():
        L.append(f"  {s} dt: " + ", ".join(f"{q} {ro['C'][q]['p1_given_1']:.4f}->{ro['P'][q]['p1_given_1']:.4f}" for q in qs_))

    pre = C.readout_shares(night)
    pl_q = sorted(set(rot_of) | del_set | {q for e in plant_e for q in e})
    out["pre_shares_planted"] = {str(q): pre[str(q)] for q in pl_q}
    out["pre_below_0_90"] = C.below(pre, LINE)
    L.append("")
    L.append(f"small readout job (pre/, beside): {len(pre)} qubits; below 0.9: {C.below(pre, LINE)}")
    L.append("  planted sites below 0.9 in the small job: " + str([q for q in pl_q if q in set(C.below(pre, LINE))]))
    print(C.write_out(out_dir, ("detect2_second_hand.json", "detect2_second_hand_out.txt"), out, L))


def compare(night, nb, out_dir):
    """Own numbers against the record's scores (opened only here)."""
    import re
    m = C.load(os.path.join(out_dir, "detect2_second_hand.json"))
    rec = C.load(os.path.join(night, "detect/score.json"))
    base, count, none_mismatch, words, lists = C.Compare(), {}, [], [], []

    def note(key, a, b):
        count[key] = count.get(key, 0) + 1
        if a is None or b is None:
            if (a is None) != (b is None):
                none_mismatch.append([key, a, b])
            return
        base.note(key, a, b)

    def norm(xs):
        return sorted(ek(x) if isinstance(x, (list, tuple)) else str(x) for x in xs)

    def rate_keys(prefix, mk, rk, extra=()):
        for key, v in (("detected", mk["detection"][0]), ("false_alarms", mk["false_alarm"][0]),
                       ("detection_rate", mk["detection"][2]), ("detection_se", mk["detection"][3]),
                       ("false_alarm_rate", mk["false_alarm"][2]), ("false_alarm_se", mk["false_alarm"][3]),
                       ("location_hit_rate", mk["location"][2]), ("location_hit_se", mk["location"][3])) + tuple(extra):
            if key in rk:
                note(f"{prefix}: {key}", v, rk[key])

    pf = {}   # flags in arm P (all, not only new), as the record's planted_arm_flags
    zed = m["z_per_edge"]
    pf["coupler"] = sum(z > ZLINE for z in zed.values())
    pf["coupler_3"] = sum(z > 3 for z in zed.values())
    pf["first"] = sum(v["flag_first_night"] for v in m["scan"]["P"].values())
    pf["rotation"] = sum(v["p0_given_0"] < LINE for v in m["readout"]["P"].values())
    pf["delay"] = sum(v["p1_given_1"] < LINE for v in m["readout"]["P"].values())
    for k in ("coupler", "rotation", "delay"):
        mk, rk = m["kinds"][k], rec["kinds"][k]
        rate_keys(f"{k}", mk, rk, (("eligible_planted", mk["detection"][1]), ("eligible_unplanted", mk["false_alarm"][1]),
                                   ("clean_flags", mk["clean_flags"]), ("planted_flagged_clean", mk["clean_flags_planted"]),
                                   ("planted_arm_flags", pf[k]), ("planted", 12 if k == "coupler" else 24)))
        note(f"{k}: detection - false alarm", mk["detection"][2] - mk["false_alarm"][2], rk["detection_minus_false_alarm"])
        note(f"{k}: its SE", math.sqrt(mk["detection"][3] ** 2 + mk["false_alarm"][3] ** 2), rk["detection_minus_false_alarm_se"])
        for wk, mw in (("word_detection", mk["DN1"]), ("word_false_alarm", mk["DN2"]), ("word_location", mk["DN3"])):
            words.append([k, wk, mw, rk[wk], mw == rk[wk]])
        for f in ("detected_sites", "false_alarm_sites"):
            lists.append([k, f, norm(mk[f]), norm(rk[f]), norm(mk[f]) == norm(rk[f])])
        for st, w in mk.get("by_strength", {}).items():
            r = rk["by_strength"][st]
            note(f"{k} by strength: detected", w["detection"][0], r["detected"])
            note(f"{k} by strength: eligible", w["detection"][1], r["eligible"])
            note(f"{k} by strength: detection_rate", w["detection"][2], r["detection_rate"])
            note(f"{k} by strength: detection_se", w["detection"][3], r["detection_se"])
            note(f"{k} by strength: detection - false alarm", w["detection"][2] - mk["false_alarm"][2], r["detection_minus_false_alarm"])
            note(f"{k} by strength: its SE", math.sqrt(w["detection"][3] ** 2 + mk["false_alarm"][3] ** 2), r["detection_minus_false_alarm_se"])
            words.append([f"{k} {st}", "DN-1s", w["DN1s"], r["word"], w["DN1s"] == r["word"]])
            lists.append([f"{k} {st}", "detected_sites", norm(w["detected_sites"]), norm(r["detected_sites"]),
                          norm(w["detected_sites"]) == norm(r["detected_sites"])])
    rc = rec["kinds"]["coupler"]
    rate_keys("beside 3 SE", m["beside"]["coupler_3SE"], rc["beside_3_se"], (("planted_arm_flags", pf["coupler_3"]),))
    fn = m["beside"]["coupler_first_night_rule"]
    rate_keys("beside first night's rule", fn, rc["beside_first_night_rule"],
              (("planted_arm_flags", pf["first"]), ("eligible_planted", fn["detection"][1]), ("eligible_unplanted", fn["false_alarm"][1])))
    for e, z in rc["z_planted"].items():
        note("z of planted edges (record 4 places)", round(zed[e], 4), z)
    note("z of 39-53 (record 3 places)", round(zed["39-53"], 3), rc["z_39_53"])
    for k, bk in (("rotation", "rotation_arms_difference_3SE"), ("delay", "delay_arms_difference_3SE")):
        mb, rb = m["beside"][bk], rec["kinds"][k]["beside_arms_difference"]
        rate_keys(f"beside arms' difference {k}", mb, rb, (("planted_arm_flags", len(mb["new_flags"])),))
        for st, w in mb["by_strength"].items():
            note(f"beside arms' difference {k} by strength", w["detection"][0], rb["by_strength"][st])
    # per arm: unrounded scan rows, rounded rows, NEGATIVE AT K, the first night's flags, readout shares
    for arm in "CP":
        raw = {r["edge"]: r for r in C.load(os.path.join(night, f"detect/arm_{arm}/scan/score_raw.json"))["rows"]}
        sc = C.load(os.path.join(night, f"detect/arm_{arm}/scan/score.json"))
        rows = {r["edge"]: r for r in sc["rows"]}
        mine = m["scan"][arm]
        lists.append([f"arm {arm}", "scan edges", len(mine), len(raw), set(raw) == set(mine) == set(rows)])
        for e, r in raw.items():
            note("scan d (unrounded)", mine[e]["d"], r["d_raw"])
            note("scan SE (unrounded)", mine[e]["se"], r["se_raw"])
            note("scan mean <Z> at k = 16 (unrounded)", mine[e]["m16"], r["mean_z_at_kmax_raw"])
            note("scan SE of mean <Z> at k = 16 (unrounded)", mine[e]["se16"], r["se_mean_z_at_kmax_raw"])
        for e, r in rows.items():
            note("scan d (record 4 places)", round(mine[e]["d"], 4), r["d"])
            words.append([f"arm {arm} edge {e}", "NEGATIVE AT K", mine[e]["neg"], r["negative_at_kmax"], mine[e]["neg"] == r["negative_at_kmax"]])
        my_neg = sorted(e for e, v in mine.items() if v["neg"])
        lists.append([f"arm {arm}", "NEGATIVE AT K", my_neg, sorted(sc["negative_at_kmax"]), my_neg == sorted(sc["negative_at_kmax"])])
        av = C.load(os.path.join(night, f"detect/arm_{arm}/scan/avoid.json"))
        rec_ab = sorted(x["edge"] for x in av["edges"] if set(x["reasons"]) & {"a", "b"})
        my_ab = sorted(e for e, v in mine.items() if v["flag_first_night"])
        lists.append([f"arm {arm}", "first night's rule: reason a or b", my_ab, rec_ab, my_ab == rec_ab])
        ro = C.load(os.path.join(night, f"detect/arm_{arm}/readout/readout.json"))
        lists.append([f"arm {arm}", "readout qubits", len(m["readout"][arm]), len(ro["qubits"]), set(ro["qubits"]) == set(m["readout"][arm])])
        for q, r in ro["qubits"].items():
            for key, sek in (("p0_given_0", "se0"), ("p1_given_1", "se1")):
                note("readout shares (main job)", m["readout"][arm][q][key], r[key])
                note("readout shares' SE (main job)", m["readout"][arm][q][key + "_se"], r[sek])
        my_low = sorted(int(q) for q, v in m["readout"][arm].items() if min(v["p0_given_0"], v["p1_given_1"]) < LINE)
        lists.append([f"arm {arm}", "readout below 0.9", my_low, sorted(ro["low_qubits"]), my_low == sorted(ro["low_qubits"])])
    pre = C.load(os.path.join(night, "pre/readout.json"))
    mine_pre = C.readout_shares(night)
    for q, r in pre["qubits"].items():
        for key in ("p0_given_0", "p1_given_1"):
            note("readout shares (small job)", mine_pre[q][key], r[key])
    lists.append(["small job", "below 0.9", C.below(mine_pre, LINE), sorted(pre["low_qubits"]), C.below(mine_pre, LINE) == sorted(pre["low_qubits"])])
    bes = open(os.path.join(night, "beside.txt")).read()
    for q, a, b in re.findall(r"(\d+) ([01]\.\d{3})/([01]\.\d{3})", bes):
        note("beside.txt shares (3 places)", round(mine_pre[q]["p0_given_0"], 3), float(a))
        note("beside.txt shares (3 places)", round(mine_pre[q]["p1_given_1"], 3), float(b))
    L = [f"{k}: {n} values, largest difference {base.diff.get(k, 0.0):.1e}" for k, n in count.items()]
    L.append(f"one side empty where the other has a value: {none_mismatch or 'none'}")
    wd = [w for w in words if not w[4]]
    L.append(f"words: {len(words) - len(wd)} of {len(words)} the same (with NEGATIVE AT K per edge and arm); different: {wd or 'none'}")
    for w in words:
        if not w[0].startswith("arm "):
            L.append(f"  {w[0]} {w[1]}: mine {w[2]}, record {w[3]}")
    ld = [x for x in lists if not x[4]]
    L.append(f"site lists: {len(lists) - len(ld)} of {len(lists)} the same; different: {ld or 'none'}")
    for x in lists:
        L.append(f"  {x[0]} {x[1]}: {'same' if x[4] else 'DIFFERENT'} ({x[2] if not isinstance(x[2], list) else len(x[2])})")
    print(C.write_out(out_dir, ("compare.json", "compare_out.txt"),
                      dict(diff=base.diff, count=count, none_mismatch=none_mismatch, words=words, lists=lists), L))


if __name__ == "__main__":
    {"compute": compute, "compare": compare}[sys.argv[1]](*sys.argv[2:5])
