"""The verdict batches of 2027-01-01 (fez batch 9, kingston batch 8), second hand.

Author: The Architect <love.os.architect@proton.me> (home VS, 2027-01-01; vt_1226.py of 2026-12-26 unchanged but for this header
and one beside line in compare: the smaller-share median taken as the record takes it, the upper middle)
Declarations (f5bd0062): fez prereg/verdict_accuracy_2026-12-24.md with its addendum of 2026-12-25; kingston
prereg/verdict_accuracy_kingston_2026-12-25.md. Fez and kingston are never pooled.
Own code only: none of the notebook's gpu/, tools/, reproduce.py, psf-verify is run or imported. Reused from my own
second hands: vt_fez.py (2026-12-25: circuit checks, four cells, schedule) and vt_verdict_1224.py (2026-12-24: reading
the job, <Z> per label, SEs, the twin by qiskit's stabilizer simulator); second_hand_common.py.
The copy offset: every gate and measure of the 12 non-sentinel circuits differs from the other device's batch of the
same night by one constant; on the 156-qubit Heron numbering a row is 20 numbers, so constant / 20 = drow difference;
kingston's pattern touching qubit 0 (no row above) makes kingston (0, 0) and fez (constant / 20, 0).
Usage:
  python vt_0101.py compute <device fez|kingston> <night folder> <other device's night folder> <earlier own json>... -- <out folder>
  python vt_0101.py compare <device> <night folder> <out folder> <readme smaller-share min,median,max>
"""
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import second_hand_common as C  # noqa: E402
import vt_verdict_1224 as V  # noqa: E402
from vt_fez import schedule, circuit_checks, cells, LINE, TAGS  # noqa: E402


def verdicts(by, ans, tw):
    import math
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
        s = sum(math.sqrt(max(0.0, zf[k]) * max(0.0, zm[k])) for k in labs) / len(labs)
        M = sum(z[k] for k in labs) / len(labs)
        Me = sum(e[k] for k in labs) / len(labs)
        se_ind = math.sqrt(sum(se[k] ** 2 for k in labs)) / len(labs)
        se_shot = V.per_shot_mean_se(by[f"p2d_{t}"], len(labs))
        res[t] = dict(z=z, z_floor=zf, z_mirror=zm, z_twin=zt, mse=mse, mean_square=ms, A=A, r_twin=r,
                      twin_verdict="SAYS READS" if r >= LINE else "SAYS DOES NOT READ", s_mirror=s,
                      mirror_verdict="SAYS READS" if s >= LINE else "SAYS DOES NOT READ", M=M, M_exact=Me,
                      se_M_independent=se_ind, se_M_per_shot=se_shot,
                      B_independent=abs(M - Me) <= 2 * se_ind, B_per_shot=abs(M - Me) <= 2 * se_shot)
    return res


def compute(dev, night, other, earlier, out_dir):
    man, items = V.read_job(night)
    by = {it["name"]: it for it in items}
    ans = C.load(os.path.join(night, "vt_answers.json"))
    tw = C.load(os.path.join(night, "vt_answers_twin.json"))
    out, L = {}, []
    L.append(f"{dev} vt job: {len(items)} circuits x {man['shots']} shots, {len(by)} run files")
    co, cl = circuit_checks(items)
    out["circuits"] = co
    L += cl
    from qiskit import qpy
    same_job, k_in = {}, {}
    for it in items:
        with open(os.path.join(night, "vt/runs", it["name"] + ".qpy"), "rb") as f:
            q2 = qpy.load(f)
        k = k_in.get(it["name"], 0)
        k_in[it["name"]] = k + 1
        same_job[f"{it['pub']} {it['name']}"] = [str(x) for x in q2[k].data] == [str(x) for x in it["qc"].data]
    out["runs_qpy_same_as_job"] = same_job
    L.append(f"  vt/runs = the job's circuits, pub by pub: {sum(same_job.values())} of {len(items)}")
    # copy offset against the other device's batch of the same night
    _, oth = V.read_job(other)
    oby = {it["name"]: it for it in oth}
    fz, kg = (by, oby) if dev == "fez" else (oby, by)
    shifts, low_k, same_names = set(), [], True
    for nm in by:
        if nm.startswith("ksent"):
            continue
        a, b = schedule(kg[nm]["qc"], lambda n: True), schedule(fz[nm]["qc"], lambda n: True)
        same_names &= [g for g, _ in a] == [g for g, _ in b]
        shifts |= {y - x for (_, qa), (_, qb) in zip(a, b) for x, y in zip(qa, qb)}
        shifts |= {y - x for x, y in zip(C.measure_order(kg[nm]["qc"]), C.measure_order(fz[nm]["qc"]))}
        low_k.append(min(q for _, qs in a for q in qs))
    one = len(shifts) == 1
    k = next(iter(shifts)) if one else None
    off_k = (0, 0) if one and min(low_k) == 0 else None
    off_f = (k // 20, 0) if one and k % 20 == 0 and off_k else None
    out["copy_offset"] = dict(gate_lists_same=same_names, shift_fez_minus_kingston=sorted(shifts), one_constant=one,
                              kingston_lowest_qubit=min(low_k), kingston=off_k, fez=off_f,
                              this_device=(off_f if dev == "fez" else off_k))
    L.append(f"  copy offset: gate lists same as the other device's {same_names}; fez - kingston = {sorted(shifts)} for every gate "
             f"and measure ({one}); kingston's lowest qubit {min(low_k)} -> kingston {off_k}, fez {off_f}; this device {out['copy_offset']['this_device']}")
    twin_diff = {}
    for t in TAGS:
        n = f"p2d_{t}_twin"
        ex = V.twin_exact(by[n]["qc"], by[n]["run"])
        twin_diff[t] = max(abs(ex[k] - tw[t][k]) for k in tw[t])
    out["twin_answers_check"] = twin_diff
    L.append("  twin answers by own stabilizer run, max |diff| vs vt_answers_twin.json: " + ", ".join(f"{t[-3:]} {d:.1e}" for t, d in twin_diff.items()))
    res = verdicts(by, ans, tw)
    out["verdicts"] = res
    L.append("")
    L.append("tag   MSE      ms/2     A             r_twin   twin verdict        s_mirror  mirror verdict      | B: M - M_exact (2 SE indep / per-shot)")
    for t in TAGS:
        v = res[t]
        L.append(f"{t[-3:]}   {v['mse']:.4f}   {v['mean_square'] / 2:.4f}   {v['A']:13s} {v['r_twin']:.4f}   {v['twin_verdict']:19s} "
                 f"{v['s_mirror']:.4f}    {v['mirror_verdict']:19s} | {v['M'] - v['M_exact']:+.4f} ({2 * v['se_M_independent']:.4f} / "
                 f"{2 * v['se_M_per_shot']:.4f}) {v['B_independent']}/{v['B_per_shot']}")
    L.append(f"line 1 - 1/sqrt(2) = {LINE:.6f}")
    # four cells: this device's batches so far (earlier own jsons, in night order) + tonight
    rows = []
    for i, f in enumerate(earlier + ["tonight"]):
        vv = res if f == "tonight" else C.load(f)["verdicts"]
        rows += [dict(batch=i + 1, tag=t, A=vv[t]["A"], twin=vv[t]["twin_verdict"] == "SAYS READS",
                      mirror=vv[t]["mirror_verdict"] == "SAYS READS") for t in TAGS]
    out["four_cells"] = {}
    L.append("")
    L.append(f"four cells, {dev} only (no words; N = 30 not reached):  hit&reads  trusted wrongly  hit&not  thrown away wrongly | reads share")
    for nm, rr in ((f"tonight (3)", rows[-3:]), (f"batches 1..{len(earlier) + 1} ({len(rows)})", rows)):
        d = {}
        reads = sum(r["A"] == "READS" for r in rr)
        for key in ("twin", "mirror"):
            d[key] = cells(rr, key)
            c = d[key]
            L.append(f"  {nm:16s} {key:6s}  {c['hit_reads']}          {c['trusted_wrongly']}                {c['hit_not_reads']}        "
                     f"{c['thrown_away_wrongly']}                   | {reads}/{len(rr)}")
        d["doing_nothing_reads_share"] = dict(x=reads, n=len(rr), raw=reads / len(rr))
        d["twin_mirror_agree"] = sum(r["twin"] == r["mirror"] for r in rr)
        d["rows"] = rr
        out["four_cells"][nm] = d
    for nm, d in out["four_cells"].items():
        for key in ("twin", "mirror"):
            rt = d[key]["rates"]
            L.append(f"  {nm} {key} rates (p=(x+.5)/(n+1), SE): " + "; ".join(
                f"{k} {v['x']}/{v['n']} p {v['p']:.3f} SE {v['se']:.3f}" if v else f"{k} -" for k, v in rt.items()))
        L.append(f"  {nm}: twin and mirror agree on {d['twin_mirror_agree']} of {len(d['rows'])}")
    pre = C.readout_shares(night)
    p0 = [v["p0_given_0"] for v in pre.values()]
    p1 = [v["p1_given_1"] for v in pre.values()]
    low = C.below(pre, 0.90)
    out["pre"] = dict(shares=pre, below_0_90=low,
                      p0_given_0=dict(min=min(p0), median=statistics.median(p0), max=max(p0)),
                      p1_given_1=dict(min=min(p1), median=statistics.median(p1), max=max(p1)))
    L.append("")
    L.append(f"small readout job (beside, no words): {len(pre)} qubits")
    for kk in ("p0_given_0", "p1_given_1"):
        s = out["pre"][kk]
        L.append(f"  {kk}: min {s['min']:.4f}, median {s['median']:.4f}, max {s['max']:.4f}")
    L.append(f"  below 0.90 (smaller of the two): {len(low)} qubits: {low}")
    L.append("  " + ", ".join(f"{q} {pre[str(q)]['p0_given_0']:.4f}/{pre[str(q)]['p1_given_1']:.4f}" for q in low))
    print(C.write_out(out_dir, (f"vt_{dev}_second_hand.json", f"vt_{dev}_second_hand_out.txt"), out, L))


def compare(dev, night, out_dir, readme):
    m = C.load(os.path.join(out_dir, f"vt_{dev}_second_hand.json"))
    rec = C.load(os.path.join(night, "vt/verdict_scores.json"))
    ro = C.load(os.path.join(night, "pre/readout.json"))
    ans = C.load(os.path.join(night, "vt_answers.json"))
    base, count, words = C.Compare(), {}, []

    def note(key, a, b):
        count[key] = count.get(key, 0) + 1
        base.note(key, a, b)
    note("line", LINE, rec["line"])
    for t in TAGS:
        v, r = m["verdicts"][t], rec["circuits"][t]
        note("A: mean square error", v["mse"], r["A"]["mse"])
        note("A: mean square of the answer", v["mean_square"], r["A"]["mean_square"])
        note("r_twin", v["r_twin"], r["r_twin"])
        note("mirror shrink s", v["s_mirror"], r["mirror_shrink"])
        e = ans[t]
        note("beside: the record's A r (user circuit, sum z e / sum e^2)", sum(v["z"][k] * e[k] for k in e) / sum(e[k] ** 2 for k in e), r["A"]["r"])
        for item, mine, theirs in (("A", v["A"], r["A"]["reads"]), ("A (bool)", v["A"] == "READS", r["measure_A"]),
                                   ("twin verdict", v["twin_verdict"] == "SAYS READS", r["twin_says_reads"]),
                                   ("mirror verdict", v["mirror_verdict"] == "SAYS READS", r["mirror_says_reads"]),
                                   ("beside B close (SE of the mean, qubits independent)", v["B_independent"], r["beside_B_close"]),
                                   ("beside B close (SE of the mean, per shot)", v["B_per_shot"], r["beside_B_close"])):
            words.append([t, item, mine, theirs, mine == theirs])
    mp = m["pre"]["shares"]
    keys_same = sorted(mp, key=int) == sorted(ro["qubits"], key=int)
    for q, v in ro["qubits"].items():
        for k in ("p0_given_0", "p1_given_1"):
            note(f"readout {k}", mp[q][k], v[k])
    words.append(["pre", "qubits below 0.90", m["pre"]["below_0_90"], sorted(ro["low_qubits"]), m["pre"]["below_0_90"] == sorted(ro["low_qubits"])])
    words.append(["pre", "line", 0.9, float(ro["below"]), float(ro["below"]) == 0.9])
    small = [min(v["p0_given_0"], v["p1_given_1"]) for v in mp.values()]
    sm = [round(x, 3) for x in (min(small), statistics.median(small), max(small))]
    rm = [float(x) for x in readme.split(",")]
    words.append(["pre", f"smaller share min/median/max (3 decimals) vs README {readme}", sm, rm, sm == rm])
    ss = sorted(small)
    upper = [f"{x:.3f}" for x in (ss[0], ss[len(ss) // 2], ss[-1])]
    beside_median = dict(n=len(ss), middle=[ss[(len(ss) - 1) // 2], ss[len(ss) // 2]], mean_of_middle=statistics.median(ss),
                         upper_middle_3=upper, readme=readme.split(","), upper_same_as_readme=upper == readme.split(","))
    L = [f"{k}: {count[k]} values, largest difference {base.diff[k]:.1e}" for k in count]
    L.append(f"readout: the same {len(ro['qubits'])} qubit keys: {keys_same}")
    wd = [w for w in words if not w[4]]
    L.append(f"verdicts and lists: {len(words) - len(wd)} of {len(words)} the same; different: {wd or 'none'}")
    L += [f"  {w[0]} {w[1]}: mine {w[2]}, record {w[3]}" for w in words]
    L.append(f"beside (not counted): smaller share min/median/max with the median as the record takes it (upper middle, "
             f"sorted[n // 2]), .3f: {upper} vs README {readme.split(',')}: same {beside_median['upper_same_as_readme']}; "
             f"n {len(ss)}, middle value(s) {beside_median['middle']}, mean of the middle {beside_median['mean_of_middle']!r}")
    L.append("not compared: the record's A 'agrees' (its meaning is not in the declaration); the record holds no four cells")
    print(C.write_out(out_dir, ("compare.json", "compare_out.txt"), dict(diff=base.diff, count=count, words=words, readout_keys_same=keys_same, beside_median=beside_median), L))


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "compute":
        i = a.index("--")
        compute(a[2], a[3], a[4], a[5:i], a[i + 1])
    else:
        compare(a[2], a[3], a[4], a[5])
