"""Detection night 2026-12-22/23 (prereg/detect_night_2026-12-22.md, 93df389c), second hand, on second_hand_common.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-23)

Own code only: none of the notebook's gpu/, tools/, reproduce.py is run or imported. qiskit reads the QPY files only.
Usage:
  python night_detect.py compute <night folder> <notebook clone> <out folder>   # reads no score of the record
  python night_detect.py compare <night folder> <notebook clone> <out folder>   # the last step
"""
import hashlib
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402

SEED = 20261221
KS = (0, 4, 16)
K_MAX = 16
LINE = 0.90
THETA = 0.8
DELAY_DT = 10000
TOP = 0.25


def as_list(v):
    return json.loads(v) if isinstance(v, str) else v


def ek(e):
    return f"{e[0]}-{e[1]}"


# ---------- the draw (section 3, the tool's way as the instruction writes it) ----------

def draw(dev):
    failed_c = [list(c) for c in dev["failed_couplers"]]
    failed_q = set(dev["failed_qubits"])
    working = [c for c in dev["couplers"] if list(c) not in failed_c]          # compared as written
    working = [c for c in working if not (set(c) & failed_q)]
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
    qubits = [q for q in range(dev["num_qubits"]) if q not in failed_q]
    rng.shuffle(qubits)
    return dict(edges=edges, qubits=sorted(q for q in range(dev["num_qubits"]) if q not in failed_q),
                plant_edges=sorted(plant_e), rotation=sorted(qubits[:12]), delay=sorted(qubits[12:24]))


def cz_len(dev, a, b):
    t = dev["timing"]
    t = json.loads(t) if isinstance(t, str) else t
    du = t["durations"]["cz"]
    return du.get(f"{a},{b}", du.get(f"{b},{a}"))


# ---------- circuits ----------

def tokens(qc):
    """Per physical qubit, its ops in order; barriers on two qubits as ('bar', pair), wider ones as ('BAR',)."""
    out = {}
    for ins in qc.data:
        qs = [qc.find_bit(q).index for q in ins.qubits]
        nm = ins.operation.name
        if nm == "barrier":
            tok = ("bar", tuple(sorted(qs))) if len(qs) == 2 else ("BAR",)
        elif nm == "delay":
            tok = ("delay", int(round(float(ins.operation.params[0]))), ins.operation.unit)
        elif nm == "rz":
            tok = ("rz", float(ins.operation.params[0]))
        elif nm == "cz":
            tok = ("cz", tuple(sorted(qs)))
        else:
            tok = (nm,)
        for q in qs:
            out.setdefault(q, []).append(tok)
    return out


def mat(toks):
    """The one-qubit matrix of a run of rz / sx / x tokens (later gates on the left)."""
    sx = np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]]) / 2
    m = np.eye(2, dtype=complex)
    for t in toks:
        g = (np.diag([np.exp(-1j * t[1] / 2), np.exp(1j * t[1] / 2)]) if t[0] == "rz" else sx if t[0] == "sx"
             else np.array([[0, 1], [1, 0]]))
        m = g @ m
    return m


def same_up_to_phase(a, b):
    return abs(abs(np.trace(a.conj().T @ b)) / 2 - 1) < 1e-9


SXDG = np.array([[1 - 1j, 1 + 1j], [1 + 1j, 1 - 1j]]) / 2


def rx(t):
    return np.array([[math.cos(t / 2), -1j * math.sin(t / 2)], [-1j * math.sin(t / 2), math.cos(t / 2)]])


def check_scan(it, dev, plant_e):
    r = it["run"]
    arm, k = r["arm"], r["k"]
    edges = [tuple(e) for e in as_list(r["edges"])]
    tk = tokens(it["qc"])
    bad = []
    for a, b in edges:
        m = 3 if (arm == "P" and (a, b) in plant_e) else 1
        n_cz = k * m
        want_delay = m * (K_MAX - k) * cz_len(dev, a, b)
        for q in (a, b):
            t = tk.get(q, [])
            exp_head = [("sx",)] + ([("delay", want_delay, "dt")] if want_delay else []) + [("bar", (a, b))]
            exp_mid = [("cz", (a, b)), ("bar", (a, b))] * n_cz
            head, rest = t[:len(exp_head)], t[len(exp_head):]
            mid, tail = rest[:len(exp_mid)], rest[len(exp_mid):]
            ok = head == exp_head and mid == exp_mid and len(tail) >= 3 and tail[-2:] == [("BAR",), ("measure",)]
            inv = tail[:-2]
            ok = ok and all(x[0] in ("rz", "sx") for x in inv) and same_up_to_phase(mat(inv), SXDG)
            # the ideal operation: sx, then CZ^(k m) (identity, k m even), then sx^dagger: identity, as in arm C
            ok = ok and n_cz % 2 == 0
            if not ok:
                bad.append([a, b, q])
    on_edges = {q for e in edges for q in e}
    stray = [q for q, t in tk.items() if q not in on_edges and t]
    return dict(edges=len(edges), bad=bad, stray=stray, bit_order=it["bit_order_ok"],
                measured_ok=as_list(r["measured"]) == [q for e in edges for q in e])


def check_readout(it, plant_rot, plant_del):
    r = it["run"]
    arm, role = r["arm"], r["role"]
    chain = as_list(r["chain"])
    tk = tokens(it["qc"])
    bad = []
    for q in chain:
        t = tk.get(q, [])
        d = ("delay", DELAY_DT, "dt")
        if role == "readout0":
            if arm == "P" and q in plant_rot:
                g = t[1:-2]
                ok = t[0] == d and t[-2:] == [("BAR",), ("measure",)] and g and same_up_to_phase(mat(g), rx(THETA))
            else:
                ok = t == [d, ("BAR",), ("measure",)]
        else:
            if arm == "P" and q in plant_del:
                ok = t == [("x",), d, ("BAR",), ("measure",)]
            else:
                ok = t == [d, ("x",), ("BAR",), ("measure",)]
        if not ok:
            bad.append(q)
    stray = [q for q, t in tk.items() if q not in chain and t]
    return dict(qubits=len(chain), bad=bad, stray=stray, bit_order=it["bit_order_ok"],
                measured_ok=as_list(r["measured"]) == chain,
                planted_in_run=[sorted(r.get("planted_rotation", [])), sorted(r.get("planted_delay", []))])


# ---------- scores (section 4) ----------

def zs(counts, nclb):
    n = sum(counts.values())
    z = []
    for j in range(nclb):
        n0 = sum(c for b, c in counts.items() if C.bit(b, j) == 0)
        p0 = n0 / n
        z.append((2 * p0 - 1, math.sqrt(max(0.0, 1 - (2 * p0 - 1) ** 2) / n), p0))
    return z


def scan_scores(items, arm):
    per = {}
    for it in items:
        r = it["run"]
        if r["part"] != "scan" or r["arm"] != arm:
            continue
        edges = [tuple(e) for e in as_list(r["edges"])]
        z = zs(it["counts"], len(as_list(r["measured"])))
        for i, e in enumerate(edges):
            per.setdefault(e, {})[r["k"]] = (z[2 * i], z[2 * i + 1])
    out = {}
    for e, v in per.items():
        (za0, sa0, _), (zb0, sb0, _) = v[0]
        (za, sa, _), (zb, sb, _) = v[16]
        d = (za0 + zb0) / 2 - (za + zb) / 2
        se = math.sqrt(sa0 ** 2 + sa ** 2 + sb0 ** 2 + sb ** 2) / 2
        m16 = (za + zb) / 2
        se16 = math.sqrt(sa ** 2 + sb ** 2) / 2
        out[e] = dict(d=d, se=se, m16=m16, se16=se16, neg=m16 < -2 * se16,
                      z={str(k): [v[k][0][0], v[k][1][0]] for k in v})
    n_top = round(len(out) * TOP)
    order = sorted(out, key=lambda e: (-round(out[e]["d"], 4), e))
    top = set(order[:n_top])
    for e in out:
        out[e]["top"] = e in top
        out[e]["flag"] = out[e]["neg"] or out[e]["top"]
    return out, n_top


def readout_scores(items, arm):
    sh = {}
    for it in items:
        r = it["run"]
        if r["part"] != "readout" or r["arm"] != arm:
            continue
        key = "p0_given_0" if r["role"] == "readout0" else "p1_given_1"
        z = zs(it["counts"], len(as_list(r["measured"])))
        for j, q in enumerate(as_list(r["measured"])):
            p0 = z[j][2]
            sh.setdefault(q, {})[key] = p0 if key == "p0_given_0" else 1 - p0
    return sh


def se_sites(x, n):
    p = (x + 0.5) / (n + 1)
    return math.sqrt(p * (1 - p) / n) if n else None


def rates(sites, planted, flag_c, flag_p):
    """Section 4: only new flags (in P, not in C)."""
    elig_p = [s for s in sites if s in planted and not flag_c[s]]
    elig_u = [s for s in sites if s not in planted and not flag_c[s]]
    tp = [s for s in elig_p if flag_p[s]]
    fp = [s for s in elig_u if flag_p[s]]
    new = [s for s in sites if flag_p[s] and not flag_c[s]]
    hit = [s for s in new if s in planted]
    tpr, fpr = len(tp) / len(elig_p) if elig_p else None, len(fp) / len(elig_u) if elig_u else None
    s1, s2 = se_sites(len(tp), len(elig_p)), se_sites(len(fp), len(elig_u))
    loc = len(hit) / len(new) if new else None
    s3 = se_sites(len(hit), len(new))
    dn1 = "FLAGS PLANTED SITES" if tpr - fpr > 2 * math.sqrt(s1 ** 2 + s2 ** 2) else "NOT SHOWN"
    dn2 = "FALSE ALARMS SEEN" if fpr > 2 * s2 else "NO FALSE ALARM SEEN"
    dn3 = "NO NEW FLAG" if not new else ("LANDS ON PLANTED SITES" if loc - 2 * s3 > 0.5 else "LOCATION NOT SHOWN")
    return dict(detection=[len(tp), len(elig_p), tpr, s1], false_alarm=[len(fp), len(elig_u), fpr, s2],
                location=[len(hit), len(new), loc, s3], DN1=dn1, DN2=dn2, DN3=dn3,
                clean_flags=sum(flag_c[s] for s in sites), clean_flags_planted=sum(flag_c[s] for s in sites if s in planted),
                new_flags=sorted(new), false_alarm_sites=sorted(fp), detected_sites=sorted(tp),
                clean_flag_sites=sorted(s for s in sites if flag_c[s]))


def fmt_rate(v):
    x, n, p, s = v
    return f"{x} of {n} = {p:.4f} (SE {s:.4f})" if n else f"{x} of {n}"


def compute(night, nb, out_dir):
    out, L = {}, []
    dev = C.load(os.path.join(night, "fetch_in/ibm_fez/dev/device.json"))
    dr = draw(dev)
    plan = C.load(os.path.join(night, "detect/plan.json"))
    exp = C.load(os.path.join(nb, "prereg/drafts-2026-12-22/detect_night_expected.json"))
    plant_e = set(dr["plant_edges"])
    out["draw"] = dict(working_edges=len(dr["edges"]), working_qubits=len(dr["qubits"]),
                       edges=[list(e) for e in dr["plant_edges"]], rotation=dr["rotation"], delay=dr["delay"])
    same_plan = ([list(e) for e in dr["plant_edges"]] == sorted(plan["edges"]) and dr["rotation"] == sorted(plan["rotation"])
                 and dr["delay"] == sorted(plan["delay"]))
    out["expected_json_keys"] = list(exp)
    L.append(f"draw (seed {SEED}, fetch_in record): {len(dr['edges'])} working edges, {len(dr['qubits'])} working qubits")
    L.append("  coupler: " + ", ".join(ek(e) for e in dr["plant_edges"]))
    L.append("  rotation: " + ", ".join(map(str, dr["rotation"])))
    L.append("  delay: " + ", ".join(map(str, dr["delay"])))
    L.append(f"  same as plan.json: {same_plan}")
    out["same_as_plan"] = same_plan

    # section 3b lists, as written in the declaration
    decl = open(os.path.join(nb, "prereg/detect_night_2026-12-22.md"), encoding="utf-8").read()
    sec = decl[decl.index("## 3b."):decl.index("## 4.")]
    lines = sec.splitlines()
    pick = lambda tag: next(l for l in lines if l.startswith(f"- {tag}")).split(":", 1)[1]
    d_edges = sorted(tuple(map(int, x.strip().split("-"))) for x in pick("coupler (12 edges)").split(","))
    d_rot = sorted(int(x) for x in pick("rotation (12 qubits)").split(","))
    d_del = sorted(int(x) for x in pick("delay (12 qubits)").split(","))
    d_sha = {l.split()[1]: l.split()[0] for l in sec.splitlines() if len(l.split()) == 2 and len(l.split()[0]) == 64}
    same_3b = (d_edges == dr["plant_edges"] and d_rot == dr["rotation"] and d_del == dr["delay"])
    out["same_as_3b"] = same_3b
    L.append(f"  same as the declaration's section 3b lists: {same_3b}")
    exp_txt = json.dumps(exp)
    out["expected_json_has_same_sites"] = all(str(x) in exp_txt for x in dr["rotation"])

    # beside: what the draw reads, against the 2026-12-21 record (section 3b's record)
    dev21 = C.load(os.path.join(nb, "results/echo-night-2026-12-21/fetch_in/ibm_fez/dev/device.json"))
    t = lambda d: json.loads(d["timing"]) if isinstance(d["timing"], str) else d["timing"]
    same_inputs = dict(couplers=dev["couplers"] == dev21["couplers"], failed_couplers=dev["failed_couplers"] == dev21["failed_couplers"],
                       failed_qubits=dev["failed_qubits"] == dev21["failed_qubits"],
                       cz_lengths=t(dev)["durations"]["cz"] == t(dev21)["durations"]["cz"])
    out["draw_inputs_same_as_2026_12_21"] = same_inputs
    L.append(f"  what the draw reads, same as the 2026-12-21 record: {same_inputs}")

    # circuits
    man, items = C.read_job(night, "detect")
    arms = {a: sum(it["run"]["arm"] == a for it in items) for a in "CP"}
    L.append("")
    L.append(f"circuits {len(items)}; arm C {arms['C']}, arm P {arms['P']}; shots {man['shots']}")
    checks, sha = {}, {}
    for it in items:
        n = it["name"]
        raw = open(os.path.join(night, "detect/runs", n + ".qpy"), "rb").read()
        sha[n] = hashlib.sha256(raw).hexdigest()
        from qiskit import qpy
        import io
        same_job = [str(x) for x in qpy.load(io.BytesIO(raw))[0].data] == [str(x) for x in it["qc"].data]
        if it["run"]["part"] == "scan":
            c = check_scan(it, dev, plant_e)
            run_pl = sorted(tuple(e) for e in as_list(it["run"].get("planted_edges", [])))
            c["planted_in_run_ok"] = (run_pl == sorted(e for e in plant_e if e in {tuple(x) for x in as_list(it["run"]["edges"])})
                                      if it["run"]["arm"] == "P" else run_pl == [])
        else:
            c = check_readout(it, set(dr["rotation"]), set(dr["delay"]))
        c["same_as_job_circuit"] = same_job
        checks[n] = c
    scan_items = [it for it in items if it["run"]["part"] == "scan"]
    groups = {}
    for it in scan_items:
        r = it["run"]
        groups.setdefault((r["arm"], r["k"]), []).extend(tuple(e) for e in as_list(r["edges"]))
    part_ok = all(sorted(v) == dr["edges"] for v in groups.values())
    same_groups = len({tuple(sorted((it["run"]["group"], tuple(map(tuple, as_list(it["run"]["edges"])))) for it in scan_items
                                   if (it["run"]["arm"], it["run"]["k"]) == key)) for key in groups}) == 1
    all_ok = all(not c["bad"] and not c["stray"] and c["bit_order"] and c["measured_ok"] and c["same_as_job_circuit"]
                 and c.get("planted_in_run_ok", True) for c in checks.values())
    ro_planted_ok = all(checks[f"P_readout_pre_ro{i}"]["planted_in_run"] == ([dr["rotation"], []] if i == 0 else [[], dr["delay"]])
                        for i in (0, 1))
    sha_same = {n: sha[n] == d_sha.get(n) for n in sha}
    out.update(circuit_checks=checks, every_edge_once_per_arm_and_k=part_ok, same_groups_for_all_k_and_arms=same_groups,
               circuits_ok=all_ok, readout_planted_lists_ok=ro_planted_ok, qpy_sha256=sha,
               qpy_sha256_same_as_3b=sha_same, manifest_qpy_sha_same={c["name"]: c["qpy_sha256"] == sha[c["name"]] for c in man["cells"]})
    L.append(f"  every circuit as rebuilt (scan: sx, delay m(16-k)L_cz, k m CZ with barriers, sx^-1; readout as declared): {all_ok}")
    L.append(f"  every working edge once per arm and k: {part_ok}; the same groups for every k and arm: {same_groups}")
    L.append(f"  the readout runs' planted lists equal the draw: {ro_planted_ok}")
    L.append(f"  qpy sha256 as section 3b: {sum(sha_same.values())} of {len(sha_same)}; manifest qpy_sha256: "
             f"{sum(out['manifest_qpy_sha_same'].values())} of {len(sha)}")

    # scores
    res = {}
    sc = {a: scan_scores(items, a) for a in "CP"}
    ro = {a: readout_scores(items, a) for a in "CP"}
    n_top = sc["C"][1]
    edges = dr["edges"]
    res["n_top"] = n_top
    res["scan"] = {a: {ek(e): v for e, v in sc[a][0].items()} for a in "CP"}
    res["readout"] = {a: {str(q): v for q, v in ro[a].items()} for a in "CP"}
    kinds = {}
    fc = {e: sc["C"][0][e]["flag"] for e in edges}
    fp = {e: sc["P"][0][e]["flag"] for e in edges}
    kinds["coupler"] = rates(edges, plant_e, fc, fp)
    ac = {e: sc["C"][0][e]["neg"] for e in edges}
    ap = {e: sc["P"][0][e]["neg"] for e in edges}
    kinds["coupler_reason_a_only"] = rates(edges, plant_e, ac, ap)
    qs = sorted(ro["C"])
    rc = {q: ro["C"][q]["p0_given_0"] < LINE for q in qs}
    rp = {q: ro["P"][q]["p0_given_0"] < LINE for q in qs}
    kinds["rotation"] = rates(qs, set(dr["rotation"]), rc, rp)
    dc = {q: ro["C"][q]["p1_given_1"] < LINE for q in qs}
    dp = {q: ro["P"][q]["p1_given_1"] < LINE for q in qs}
    kinds["delay"] = rates(qs, set(dr["delay"]), dc, dp)
    near = {e for e in edges if e not in plant_e and any(set(e) & set(p) for p in plant_e)}
    for k in ("coupler", "coupler_reason_a_only"):
        kinds[k]["false_alarms_next_to_planted"] = sorted(ek(e) for e in kinds[k]["false_alarm_sites"] if e in near)
        for f in ("new_flags", "false_alarm_sites", "detected_sites", "clean_flag_sites"):
            kinds[k][f] = [ek(e) for e in kinds[k][f]]
    res["kinds"] = kinds
    res["planted_edge_scores"] = {ek(e): dict(C=sc["C"][0][e], P=sc["P"][0][e]) for e in sorted(plant_e)}
    L.append("")
    L.append(f"scores: {len(edges)} edges, top quarter round({len(edges)} x 0.25) = {n_top}; {len(qs)} qubits, line {LINE}")
    L.append("kind        detection              false alarm              location hit           DN-1 / DN-2 / DN-3")
    for k, v in kinds.items():
        L.append(f"{k}: detection {fmt_rate(v['detection'])}; false alarm {fmt_rate(v['false_alarm'])}; "
                 f"location {fmt_rate(v['location'])}")
        L.append(f"   {v['DN1']} / {v['DN2']} / {v['DN3']}; clean-arm flags {v['clean_flags']} "
                 f"(planted among them {v['clean_flags_planted']}); new flags {v['new_flags']}")
        if "false_alarms_next_to_planted" in v:
            L.append(f"   false alarms next to a planted edge: {len(v['false_alarms_next_to_planted'])} {v['false_alarms_next_to_planted']}")
    L.append("")
    L.append("planted edges: d (SE) C -> P, NEGATIVE AT K C/P, top quarter C/P")
    for e in sorted(plant_e):
        c, p = sc["C"][0][e], sc["P"][0][e]
        L.append(f"  {ek(e)}: {c['d']:+.4f} ({c['se']:.4f}) -> {p['d']:+.4f} ({p['se']:.4f}); {c['neg']}/{p['neg']}; {c['top']}/{p['top']}")
    L.append("planted rotation qubits: P(0|0) C -> P;  planted delay qubits: P(1|1) C -> P")
    L.append("  " + ", ".join(f"{q} {ro['C'][q]['p0_given_0']:.4f}->{ro['P'][q]['p0_given_0']:.4f}" for q in dr["rotation"]))
    L.append("  " + ", ".join(f"{q} {ro['C'][q]['p1_given_1']:.4f}->{ro['P'][q]['p1_given_1']:.4f}" for q in dr["delay"]))

    # the small readout job (pre/), beside: the planted sites' shares
    pre = C.readout_shares(night)
    pl_q = sorted(set(dr["rotation"]) | set(dr["delay"]) | {q for e in plant_e for q in e})
    res["pre_shares_planted"] = {str(q): pre[str(q)] for q in pl_q}
    L.append("")
    L.append(f"small readout job (pre/): {len(pre)} qubits; below 0.9: {C.below(pre, LINE)}")
    L.append("  rotation qubits P(0|0): " + ", ".join(f"{q} {pre[str(q)]['p0_given_0']:.4f}" for q in dr["rotation"]))
    L.append("  delay qubits P(1|1): " + ", ".join(f"{q} {pre[str(q)]['p1_given_1']:.4f}" for q in dr["delay"]))
    L.append("  planted edges' qubits, smaller share: " + ", ".join(
        f"{ek(e)} {min(pre[str(e[0])].values()):.4f}/{min(pre[str(e[1])].values()):.4f}" for e in sorted(plant_e)))
    out.update(res)
    print(C.write_out(out_dir, ("detect_second_hand.json", "detect_second_hand_out.txt"), out, L))


def compare(night, nb, out_dir):
    """Own numbers against the record's scores (opened only here)."""
    m = C.load(os.path.join(out_dir, "detect_second_hand.json"))
    rec = C.load(os.path.join(night, "detect/score.json"))
    base = C.Compare()
    count, none_mismatch = {}, []

    class _Cmp:
        diff = base.diff

        @staticmethod
        def note(key, a, b):
            count[key] = count.get(key, 0) + 1
            if a is None or b is None:
                if (a is None) != (b is None):
                    none_mismatch.append([key, a, b])
                return
            base.note(key, a, b)
    cmp = _Cmp()
    words, lists = [], []
    # kinds
    for k in ("coupler", "rotation", "delay"):
        mk, rk = m["kinds"][k], rec["kinds"][k]
        for key, v in (("detected", mk["detection"][0]), ("eligible_planted", mk["detection"][1]),
                       ("false_alarms", mk["false_alarm"][0]), ("eligible_unplanted", mk["false_alarm"][1]),
                       ("detection_rate", mk["detection"][2]), ("detection_se", mk["detection"][3]),
                       ("false_alarm_rate", mk["false_alarm"][2]), ("false_alarm_se", mk["false_alarm"][3]),
                       ("location_hit_rate", mk["location"][2]), ("location_hit_se", mk["location"][3]),
                       ("clean_flags", mk["clean_flags"]), ("planted_flagged_clean", mk["clean_flags_planted"])):
            cmp.note(f"kinds: {key}", v, rk[key])
        for wk, mw in (("word_detection", mk["DN1"]), ("word_false_alarm", mk["DN2"]), ("word_location", mk["DN3"])):
            words.append([k, wk, mw, rk[wk], mw == rk[wk]])
        norm = lambda xs: sorted(ek(x) if isinstance(x, list) else str(x) for x in xs)
        for f, mine in (("detected_sites", mk["detected_sites"]), ("false_alarm_sites", mk["false_alarm_sites"])):
            lists.append([k, f, norm(mine), norm(rk[f]), norm(mine) == norm(rk[f])])
        if k == "coupler":
            cmp.note("kinds: false alarms next to planted", len(mk["false_alarms_next_to_planted"]), rk["false_alarms_next_to_planted"])
            ma, ra = m["kinds"]["coupler_reason_a_only"], rk["beside_reason_a_alone"]
            for key, v in (("detected", ma["detection"][0]), ("eligible_planted", ma["detection"][1]),
                           ("false_alarms", ma["false_alarm"][0]), ("eligible_unplanted", ma["false_alarm"][1]),
                           ("detection_rate", ma["detection"][2]), ("detection_se", ma["detection"][3]),
                           ("false_alarm_rate", ma["false_alarm"][2]), ("false_alarm_se", ma["false_alarm"][3]),
                           ("location_hit_rate", ma["location"][2]), ("location_hit_se", ma["location"][3]),
                           ("clean_flags", ma["clean_flags"])):
                cmp.note(f"reason a alone: {key}", v, ra[key])
    # per arm: the scan rows, the avoid flags (reasons a, b), the readout shares
    for arm in "CP":
        sc = C.load(os.path.join(night, f"detect/arm_{arm}/scan/score.json"))
        rows = {r["edge"]: r for r in sc["rows"]}
        mine = m["scan"][arm]
        same_set = set(rows) == set(mine)
        for e, r in rows.items():
            v = mine[e]
            cmp.note("scan d (record 4 places)", round(v["d"], 4), r["d"])
            cmp.note("scan SE (record 4 places)", round(v["se"], 4), r["se"])
            cmp.note("scan mean <Z> at k = 16 (record 4 places)", round(v["m16"], 4), r["mean_z_at_kmax"])
            words.append([f"arm {arm} edge {e}", "NEGATIVE AT K", v["neg"], r["negative_at_kmax"], v["neg"] == r["negative_at_kmax"]])
        lists.append([f"arm {arm}", "scan edges", len(mine), len(rows), same_set])
        lists.append([f"arm {arm}", "NEGATIVE AT K", sorted(e for e, v in mine.items() if v["neg"]),
                      sorted(sc["negative_at_kmax"]), sorted(e for e, v in mine.items() if v["neg"]) == sorted(sc["negative_at_kmax"])])
        av = C.load(os.path.join(night, f"detect/arm_{arm}/scan/avoid.json"))
        rec_ab = sorted(x["edge"] for x in av["edges"] if set(x["reasons"]) & {"a", "b"})
        rec_b = sorted(x["edge"] for x in av["edges"] if "b" in x["reasons"])
        my_ab = sorted(e for e, v in mine.items() if v["flag"])
        my_b = sorted(e for e, v in mine.items() if v["top"])
        lists.append([f"arm {arm}", "flagged by reason a or b", my_ab, rec_ab, my_ab == rec_ab])
        lists.append([f"arm {arm}", "top quarter (reason b)", my_b, rec_b, my_b == rec_b])
        ro = C.load(os.path.join(night, f"detect/arm_{arm}/readout/readout.json"))["qubits"]
        lists.append([f"arm {arm}", "readout qubits", len(m["readout"][arm]), len(ro), set(ro) == set(m["readout"][arm])])
        for q, r in ro.items():
            for key in ("p0_given_0", "p1_given_1"):
                cmp.note("readout shares (main job)", m["readout"][arm][q][key], r[key])
    # the small readout job
    pre = C.load(os.path.join(night, "pre/readout.json"))["qubits"]
    mine_pre = C.readout_shares(night)
    for q, r in pre.items():
        for key in ("p0_given_0", "p1_given_1"):
            cmp.note("readout shares (small job)", mine_pre[q][key], r[key])
    rec_below = sorted(int(q) for q, r in pre.items() if min(r["p0_given_0"], r["p1_given_1"]) < LINE)
    lists.append(["small job", "below 0.9", C.below(mine_pre, LINE), rec_below, C.below(mine_pre, LINE) == rec_below])
    # beside.txt (3 places)
    import re
    bes = open(os.path.join(night, "beside.txt")).read()
    nb_ = 0
    for q, a, b in re.findall(r"(\d+) ([01]\.\d{3})/([01]\.\d{3})", bes):
        cmp.note("beside.txt shares (3 places)", round(mine_pre[q]["p0_given_0"], 3), float(a))
        cmp.note("beside.txt shares (3 places)", round(mine_pre[q]["p1_given_1"], 3), float(b))
        nb_ += 1
    L = []
    for key, n in count.items():
        L.append(f"{key}: {n} values, largest difference {base.diff.get(key, 0.0):.1e}")
    L.append(f"one side empty where the other has a value: {none_mismatch or 'none'}")
    wd = [w for w in words if not w[4]]
    L.append(f"words: {len(words) - len(wd)} of {len(words)} the same; different: {wd or 'none'}")
    for w in words:
        if not w[0].startswith("arm "):
            L.append(f"  {w[0]} {w[1]}: mine {w[2]}, record {w[3]}")
    ld = [x for x in lists if not x[4]]
    L.append(f"site lists: {len(lists) - len(ld)} of {len(lists)} the same; different: {ld or 'none'}")
    for x in lists:
        L.append(f"  {x[0]} {x[1]}: {'same' if x[4] else 'DIFFERENT'} ({x[2] if not isinstance(x[2], list) else len(x[2])})")
    print(C.write_out(out_dir, ("compare.json", "compare_out.txt"), dict(diff=base.diff, count=count, none_mismatch=none_mismatch, words=words, lists=lists), L))


if __name__ == "__main__":
    {"compute": compute, "compare": compare}[sys.argv[1]](*sys.argv[2:5])
