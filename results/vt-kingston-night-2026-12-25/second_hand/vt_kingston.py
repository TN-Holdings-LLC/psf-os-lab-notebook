"""The kingston night of 2026-12-25 (small readout job + verdict batch on ibm_kingston), second hand.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-25)
Declaration: prereg/verdict_accuracy_kingston_2026-12-25.md (f5bd0062); kingston only, never pooled with fez.
Made from my own vt_fez.py of the same evening (the fez night's second hand); the changes: the four cells on kingston's
3 circuits only, and the copy-offset check (against the fez night's batch, built with offset (4, 0)).
Own code only: none of the notebook's gpu/, tools/, reproduce.py, psf-verify is run or imported. Reused from my own
2026-12-24 second hand: second_hand_common.py (load, bit, readout_shares, below, Compare, write_out) and, from
vt_verdict_1224.py (a copy of home_1224/vs_demon_second_hand/vt/vt_verdict.py), read_job, per_label, per_shot_mean_se
and twin_exact (qiskit's stabilizer simulator on the twin). qiskit is used to read QPY and to run the twins.
Usage:
  python vt_kingston.py compute <night folder> <fez night folder> <out folder>
  python vt_kingston.py compare <night folder> <fez night folder> <out folder>
"""
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_hand_common as C  # noqa: E402
import vt_verdict_1224 as V  # noqa: E402
from vt_fez import schedule  # noqa: E402  (own, same evening)

TAGS = V.TAGS
LINE = V.LINE
NON_GATE = ("measure", "barrier", "delay")


def role_of(name):
    if name.startswith("ksent"):
        return "sentinel"
    for r in ("floor", "mirror", "twin"):
        if name.endswith("_" + r):
            return r
    return "user"


def schedule(qc, keep):
    """The list of (gate name, physical qubits) for gates passing `keep`."""
    return [(x.operation.name, tuple(qc.find_bit(q).index for q in x.qubits))
            for x in qc.data if x.operation.name not in NON_GATE and keep(x.operation.name)]


def circuit_checks(items):
    out, L = {}, []
    roles = {}
    for it in items:
        roles.setdefault(role_of(it["name"]), []).append(it["name"])
    out["roles"] = {r: len(v) for r, v in roles.items()}
    L.append(f"16 circuits by role: " + ", ".join(f"{r} {len(v)}" for r, v in roles.items())
             + f" (total {len(items)}; sentinel pubs from {len(set(roles.get('sentinel', [])))} run file)")
    by = {it["name"]: it for it in items}
    tw = {}
    for t in TAGS:
        u, w = by[f"p2d_{t}"]["qc"], by[f"p2d_{t}_twin"]["qc"]
        rz = [float(x.operation.params[0]) for x in w.data if x.operation.name == "rz"]
        mult = all(abs(a / (math.pi / 2) - round(a / (math.pi / 2))) < 1e-9 for a in rz)
        cz_u, cz_w = schedule(u, lambda n: n == "cz"), schedule(w, lambda n: n == "cz")
        nrz_u, nrz_w = schedule(u, lambda n: n != "rz"), schedule(w, lambda n: n != "rz")
        meas_u = sorted(C.measure_order(u)) == sorted(C.measure_order(w))
        tw[t] = dict(twin_rz_count=len(rz), twin_rz_all_multiples_of_pi_2=mult, cz_count=len(cz_u),
                     cz_sequence_same=cz_u == cz_w, non_rz_schedule_same=nrz_u == nrz_w, measured_qubits_same=meas_u)
        L.append(f"  {t[-3:]} twin: {len(rz)} rz, all multiples of pi/2 {mult}; CZ {len(cz_u)}, sequence same as user "
                 f"{cz_u == cz_w}; beside: whole non-rz schedule same {nrz_u == nrz_w}, measured qubits same {meas_u}")
    out["twin"] = tw
    return out, L


def cells(rows, key):
    c = dict(hit_reads=0, trusted_wrongly=0, hit_not_reads=0, thrown_away_wrongly=0)
    for r in rows:
        says, reads = r[key], r["A"] == "READS"
        c["hit_reads" if says and reads else "trusted_wrongly" if says else "thrown_away_wrongly" if reads else "hit_not_reads"] += 1
    n = len(rows)

    def rate(x, m):
        if m == 0:
            return None
        p = (x + 0.5) / (m + 1)
        return dict(x=x, n=m, raw=x / m, p=p, se=math.sqrt(p * (1 - p) / m))
    says_r = c["hit_reads"] + c["trusted_wrongly"]
    says_n = n - says_r
    c["rates"] = dict(hit=rate(c["hit_reads"] + c["hit_not_reads"], n),
                      trusted_wrongly_among_says_reads=rate(c["trusted_wrongly"], says_r),
                      thrown_away_wrongly_among_says_not=rate(c["thrown_away_wrongly"], says_n))
    return c


def compute(night, fez_night, out_dir):
    man, items = V.read_job(night)
    by = {it["name"]: it for it in items}
    ans = C.load(os.path.join(night, "vt_answers.json"))
    tw = C.load(os.path.join(night, "vt_answers_twin.json"))
    out, L = {}, []
    L.append(f"vt job: {len(items)} circuits x {man['shots']} shots, {len(by)} run files")
    co, cl = circuit_checks(items)
    out["circuits"] = co
    L += cl
    from qiskit import qpy
    same_job, k_in_file = {}, {}
    for it in items:
        with open(os.path.join(night, "vt/runs", it["name"] + ".qpy"), "rb") as f:
            q2 = qpy.load(f)
        k = k_in_file.get(it["name"], 0)
        k_in_file[it["name"]] = k + 1
        same_job[f"{it['pub']} {it['name']}"] = [str(x) for x in q2[k].data] == [str(x) for x in it["qc"].data]
    out["runs_qpy_same_as_job"] = same_job
    L.append(f"  vt/runs = the job's circuits, pub by pub: {sum(same_job.values())} of {len(items)}")
    # copy offset: the batch is one pattern placed with a (drow, dcol) shift. On the 156-qubit Heron layout a row step is
    # 20 qubit numbers (16 in a row + 4 bridges), so a shift of (drow, 0) adds 20 x drow to every qubit. Own check:
    # (1) kingston's 12 non-sentinel circuits, gate by gate (every gate, not only CZ) and measure by measure, differ from
    # the fez night's by one constant; (2) that constant / 20 is the drow difference; (3) kingston's pattern touches qubit 0
    # and qubit 0..15 is the first row, so no smaller shift exists: kingston's is (0, 0) when fez's is (constant/20, 0).
    _, fez_items = V.read_job(fez_night)
    fby = {it["name"]: it for it in fez_items}
    shifts, lowest, same_names = set(), [], True
    for nm in by:
        if nm.startswith("ksent"):
            continue
        a, b = schedule(by[nm]["qc"], lambda n: True), schedule(fby[nm]["qc"], lambda n: True)
        same_names &= [g for g, _ in a] == [g for g, _ in b]
        shifts |= {y - x for (_, qa), (_, qb) in zip(a, b) for x, y in zip(qa, qb)}
        shifts |= {y - x for x, y in zip(C.measure_order(by[nm]["qc"]), C.measure_order(fby[nm]["qc"]))}
        lowest.append(min(q for _, qs in a for q in qs))
    one = len(shifts) == 1
    k = next(iter(shifts)) if one else None
    out["copy_offset"] = dict(gate_names_same_as_fez=same_names, shift_vs_fez_qubit_numbers=sorted(shifts),
                              one_constant_shift=one, drow_difference=(k / 20 if one else None), dcol_difference=(0 if one and k % 20 == 0 else None),
                              lowest_qubit_used=min(lowest), kingston_offset_is_0_0=one and k % 20 == 0 and min(lowest) == 0)
    L.append(f"  copy offset: 12 circuits, same gate list as fez {same_names}; every gate and measure shifted by one constant "
             f"{one} ({sorted(shifts)} qubit numbers = {k / 20 if one else '-'} rows of 20); lowest qubit used {min(lowest)} "
             f"-> kingston offset (0, 0): {out['copy_offset']['kingston_offset_is_0_0']}")
    twin_diff = {}
    for t in TAGS:
        n = f"p2d_{t}_twin"
        ex = V.twin_exact(by[n]["qc"], by[n]["run"])
        twin_diff[t] = max(abs(ex[k] - tw[t][k]) for k in tw[t])
    out["twin_answers_check"] = twin_diff
    L.append("  twin answers by own stabilizer run, max |diff| vs vt_answers_twin.json: " + ", ".join(f"{t[-3:]} {d:.1e}" for t, d in twin_diff.items()))
    L.append("")
    L.append("tag   MSE      ms/2     A             r_twin   twin verdict        s_mirror  mirror verdict      | B: M - M_exact (2 SE indep / per-shot)")
    res = {}
    for t in TAGS:
        z, se, n = V.per_label(by[f"p2d_{t}"])
        zf = V.per_label(by[f"p2d_{t}_floor"])[0]
        zm = V.per_label(by[f"p2d_{t}_mirror"])[0]
        zt = V.per_label(by[f"p2d_{t}_twin"])[0]
        e, et = ans[t], tw[t]
        labs = sorted(e, key=int)
        mse = sum((z[k] - e[k]) ** 2 for k in labs) / len(labs)
        ms = sum(e[k] ** 2 for k in labs) / len(labs)
        A = "READS" if mse <= ms / 2 else "DOES NOT READ"
        r = sum(zt[k] * et[k] for k in labs) / sum(et[k] ** 2 for k in labs)
        v_twin = "SAYS READS" if r >= LINE else "SAYS DOES NOT READ"
        s = sum(math.sqrt(max(0.0, zf[k]) * max(0.0, zm[k])) for k in labs) / len(labs)
        v_mir = "SAYS READS" if s >= LINE else "SAYS DOES NOT READ"
        M = sum(z[k] for k in labs) / len(labs)
        Me = sum(e[k] for k in labs) / len(labs)
        se_ind = math.sqrt(sum(se[k] ** 2 for k in labs)) / len(labs)
        se_shot = V.per_shot_mean_se(by[f"p2d_{t}"], len(labs))
        res[t] = dict(z=z, z_floor=zf, z_mirror=zm, z_twin=zt, mse=mse, mean_square=ms, A=A, r_twin=r, twin_verdict=v_twin,
                      s_mirror=s, mirror_verdict=v_mir, M=M, M_exact=Me, se_M_independent=se_ind, se_M_per_shot=se_shot,
                      B_independent=abs(M - Me) <= 2 * se_ind, B_per_shot=abs(M - Me) <= 2 * se_shot)
        L.append(f"{t[-3:]}   {mse:.4f}   {ms / 2:.4f}   {A:13s} {r:.4f}   {v_twin:19s} {s:.4f}    {v_mir:19s} | "
                 f"{M - Me:+.4f} ({2 * se_ind:.4f} / {2 * se_shot:.4f}) {res[t]['B_independent']}/{res[t]['B_per_shot']}")
    out["verdicts"] = res
    L.append(f"line 1 - 1/sqrt(2) = {LINE:.6f}")

    # the four cells: kingston's 3 only (never pooled with fez)
    def row(t, v):
        return dict(tag=t, A=v["A"], twin=v["twin_verdict"] == "SAYS READS", mirror=v["mirror_verdict"] == "SAYS READS")
    rows = [row(t, res[t]) for t in TAGS]
    out["four_cells"] = {}
    L.append("")
    L.append("four cells, kingston batch 1 (no words; N = 30 not reached):  hit&reads  trusted wrongly  hit&not  thrown away wrongly | reads share")
    d = {}
    reads = sum(r["A"] == "READS" for r in rows)
    for key in ("twin", "mirror"):
        d[key] = cells(rows, key)
        c = d[key]
        L.append(f"  {key:6s}  {c['hit_reads']}          {c['trusted_wrongly']}                {c['hit_not_reads']}        "
                 f"{c['thrown_away_wrongly']}                   | {reads}/{len(rows)}")
    d["doing_nothing_reads_share"] = dict(x=reads, n=len(rows), raw=reads / len(rows))
    d["twin_mirror_agree"] = sum(r["twin"] == r["mirror"] for r in rows)
    d["rows"] = rows
    out["four_cells"]["kingston batch 1 (3)"] = d
    for key in ("twin", "mirror"):
        rt = d[key]["rates"]
        L.append(f"  {key} rates (p=(x+.5)/(n+1), SE): " + "; ".join(
            f"{k} {v['x']}/{v['n']} p {v['p']:.3f} SE {v['se']:.3f}" if v else f"{k} -" for k, v in rt.items()))
    L.append(f"  twin and mirror agree on {d['twin_mirror_agree']} of {len(rows)}")

    # beside: the small readout job
    pre = C.readout_shares(night)
    p0 = [v["p0_given_0"] for v in pre.values()]
    p1 = [v["p1_given_1"] for v in pre.values()]
    low = C.below(pre, 0.90)
    out["pre"] = dict(shares=pre, below_0_90=low,
                      p0_given_0=dict(min=min(p0), median=statistics.median(p0), max=max(p0)),
                      p1_given_1=dict(min=min(p1), median=statistics.median(p1), max=max(p1)))
    L.append("")
    L.append(f"small readout job (beside, no words): {len(pre)} qubits")
    for k in ("p0_given_0", "p1_given_1"):
        s = out["pre"][k]
        L.append(f"  {k}: min {s['min']:.4f}, median {s['median']:.4f}, max {s['max']:.4f}")
    L.append(f"  below 0.90 (smaller of the two): {len(low)} qubits: {low}")
    L.append("  " + ", ".join(f"{q} {pre[str(q)]['p0_given_0']:.4f}/{pre[str(q)]['p1_given_1']:.4f}" for q in low))
    print(C.write_out(out_dir, ("vt_kingston_second_hand.json", "vt_kingston_second_hand_out.txt"), out, L))


def compare(night, fez_night, out_dir):
    """Own numbers against the record's vt/verdict_scores.json and pre/readout.json (opened only here)."""
    m = C.load(os.path.join(out_dir, "vt_kingston_second_hand.json"))
    rec = C.load(os.path.join(night, "vt/verdict_scores.json"))
    ro = C.load(os.path.join(night, "pre/readout.json"))
    base, count, words = C.Compare(), {}, []

    def note(key, a, b):
        count[key] = count.get(key, 0) + 1
        base.note(key, a, b)
    note("line", LINE, rec["line"])
    ans = C.load(os.path.join(night, "vt_answers.json"))
    for t in TAGS:
        v, r = m["verdicts"][t], rec["circuits"][t]
        note("A: mean square error", v["mse"], r["A"]["mse"])
        note("A: mean square of the answer", v["mean_square"], r["A"]["mean_square"])
        note("r_twin", v["r_twin"], r["r_twin"])
        note("mirror shrink s", v["s_mirror"], r["mirror_shrink"])
        e = ans[t]
        r_user = sum(v["z"][k] * e[k] for k in e) / sum(e[k] ** 2 for k in e)
        note("beside: the record's A r (user circuit, sum z e / sum e^2)", r_user, r["A"]["r"])
        for item, mine, theirs in (("A", v["A"], r["A"]["reads"]), ("A (bool)", v["A"] == "READS", r["measure_A"]),
                                   ("twin verdict", v["twin_verdict"] == "SAYS READS", r["twin_says_reads"]),
                                   ("mirror verdict", v["mirror_verdict"] == "SAYS READS", r["mirror_says_reads"]),
                                   ("beside B close (SE of the mean, qubits independent)", v["B_independent"], r["beside_B_close"]),
                                   ("beside B close (SE of the mean, per shot)", v["B_per_shot"], r["beside_B_close"])):
            words.append([t, item, mine, theirs, mine == theirs])
    mine_pre = m["pre"]["shares"]
    keys_same = sorted(mine_pre, key=int) == sorted(ro["qubits"], key=int)
    for q, v in ro["qubits"].items():
        for k in ("p0_given_0", "p1_given_1"):
            note(f"readout {k}", mine_pre[q][k], v[k])
    low_same = m["pre"]["below_0_90"] == sorted(ro["low_qubits"])
    words.append(["pre", "qubits below 0.90", m["pre"]["below_0_90"], sorted(ro["low_qubits"]), low_same])
    words.append(["pre", "line", 0.9, float(ro["below"]), float(ro["below"]) == 0.9])
    # beside, added after the record's README was read: the smaller of the two shares per qubit (README gives 3 decimals)
    small = [min(v["p0_given_0"], v["p1_given_1"]) for v in mine_pre.values()]
    sm = [round(x, 3) for x in (min(small), statistics.median(small), max(small))]
    words.append(["pre", "smaller share min/median/max (3 decimals) vs README 0.876/0.986/0.996", sm, [0.876, 0.986, 0.996],
                  sm == [0.876, 0.986, 0.996]])
    L = [f"{k}: {count[k]} values, largest difference {base.diff[k]:.1e}" for k in count]
    L.append(f"readout: the same {len(ro['qubits'])} qubit keys: {keys_same}")
    wd = [w for w in words if not w[4]]
    L.append(f"verdicts and lists: {len(words) - len(wd)} of {len(words)} the same; different: {wd or 'none'}")
    L += [f"  {w[0]} {w[1]}: mine {w[2]}, record {w[3]}" for w in words]
    L.append("not compared: the record's A 'agrees' (its meaning is not in the declaration); the record holds no four cells")
    print(C.write_out(out_dir, ("compare.json", "compare_out.txt"), dict(diff=base.diff, count=count, words=words, readout_keys_same=keys_same), L))


if __name__ == "__main__":
    {"compute": compute, "compare": compare}[sys.argv[1]](*sys.argv[2:5])
