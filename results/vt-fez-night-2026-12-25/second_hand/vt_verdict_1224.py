"""The verdict batch (third job, vt/) of 2026-12-24 (prereg/verdict_accuracy_2026-12-24.md, f3a82054), second hand.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-24)

Own code only: none of the notebook's gpu/, tools/, psf-verify is run or imported. qiskit reads the QPY files, and its
stabilizer simulator runs the twin circuits (to check the twin answers).
Usage:
  python vt_verdict.py compute <night folder> <xx check folder of 2026-12-22> <out folder>
  python vt_verdict.py compare <night folder> <xx check folder of 2026-12-22> <out folder>
"""
import hashlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import second_hand_common as C  # noqa: E402

TAGS = ("N33_th0785_s04", "N33_th0785_s08", "N33_th0785_s12")
LINE = 1 - 1 / math.sqrt(2)


def as_dict(v):
    return json.loads(v) if isinstance(v, str) else v


def read_job(night):
    """vt/job in pub order: name, run, counts, qc (the vt runs carry no `measured` list; the bit order is read from the
    circuits' own measure instructions, per label, in per_label)."""
    from qiskit import qpy
    man = C.load(os.path.join(night, "vt/job/manifest.json"))
    raw = C.load(os.path.join(night, "vt/job/raw_counts.json"))
    cells = {c["cell"]: c["name"] for c in man["cells"]}
    rows = {r["pub"]: r["counts"] for r in raw["rows"]}
    with open(os.path.join(night, "vt/job/circuits.qpy"), "rb") as f:
        circs = qpy.load(f)
    items = []
    for pub, pc in enumerate(man["pubs"]):
        name = cells[pc["cell"]]
        items.append(dict(pub=pub, name=name, run=C.load(os.path.join(night, "vt/runs", f"{name}.json")),
                          counts=rows[pub], qc=circs[pub]))
    return man, items


def per_label(it):
    """<Z> and its binomial SE per label; the clbit -> physical qubit from the circuit, physical -> label from the run."""
    qc, run, counts = it["qc"], it["run"], it["counts"]
    phys_of = {qc.find_bit(x.clbits[0]).index: qc.find_bit(x.qubits[0]).index for x in qc.data if x.operation.name == "measure"}
    label_of = {p: int(l) for l, p in as_dict(run["mapping"]).items()}
    n = sum(counts.values())
    z, se = {}, {}
    for cb, p in phys_of.items():
        n1 = sum(c for b, c in counts.items() if C.bit(b.replace(" ", ""), cb) == 1)
        v = 1 - 2 * n1 / n
        z[str(label_of[p])] = v
        se[str(label_of[p])] = math.sqrt(max(0.0, 1 - v * v) / n)
    return z, se, n


def per_shot_mean_se(it, labels_n):
    """SE of the mean <Z> over qubits from the per-shot means (keeps the correlations between qubits)."""
    counts = it["counts"]
    qc = it["qc"]
    cbs = [qc.find_bit(x.clbits[0]).index for x in qc.data if x.operation.name == "measure"]
    n = sum(counts.values())
    m1 = m2 = 0.0
    for b, c in counts.items():
        b = b.replace(" ", "")
        v = sum(1 - 2 * C.bit(b, cb) for cb in cbs) / len(cbs)
        m1 += c * v
        m2 += c * v * v
    m1 /= n
    m2 /= n
    return math.sqrt(max(0.0, m2 - m1 * m1) / n)


def twin_exact(qc, run):
    """The twin's <Z> per label by qiskit's stabilizer simulator on the circuit's own qubits (measures dropped)."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import StabilizerState, Pauli
    used = sorted({qc.find_bit(q).index for x in qc.data for q in x.qubits if x.operation.name not in ("barrier",)})
    idx = {p: i for i, p in enumerate(used)}
    small = QuantumCircuit(len(used))
    for x in qc.data:
        nm = x.operation.name
        qs = [idx[qc.find_bit(q).index] for q in x.qubits]
        if nm in ("measure", "barrier", "delay"):
            continue
        if nm == "rz":
            k = float(x.operation.params[0]) / (math.pi / 2)
            if abs(k - round(k)) > 1e-9:
                raise ValueError("rz not a multiple of pi/2")
            for _ in range(int(round(k)) % 4):
                small.s(qs[0])
        elif nm == "sx":
            small.sx(qs[0])
        elif nm == "x":
            small.x(qs[0])
        elif nm == "cz":
            small.cz(*qs)
        else:
            raise ValueError(nm)
    st = StabilizerState(small)
    label_of = {p: int(l) for l, p in as_dict(run["mapping"]).items()}
    out = {}
    for p in used:
        lab = ["I"] * len(used)
        lab[len(used) - 1 - idx[p]] = "Z"
        out[str(label_of[p])] = float(st.expectation_value(Pauli("".join(lab))).real)
    return out


def compute(night, xx_dir, out_dir):
    man, items = read_job(night)
    by = {it["name"]: it for it in items}
    ans = C.load(os.path.join(night, "vt_answers.json"))
    tw = C.load(os.path.join(night, "vt_answers_twin.json"))
    out, L = {}, []
    # the circuits and the answers checked on 2026-12-22 (own free-fermion check) are the same bytes as tonight's?
    sha_night = {n: hashlib.sha256(open(os.path.join(night, "vt/runs", n + ".qpy"), "rb").read()).hexdigest() for n in by}
    sha_1222 = {n: hashlib.sha256(open(os.path.join(xx_dir, "vs_xx_check_in/runs", n + ".qpy"), "rb").read()).hexdigest()
                for n in by if os.path.exists(os.path.join(xx_dir, "vs_xx_check_in/runs", n + ".qpy"))}
    ans_same = (hashlib.sha256(open(os.path.join(night, "vt_answers.json"), "rb").read()).hexdigest()
                == hashlib.sha256(open(os.path.join(xx_dir, "vs_xx_check_in/vt_answers.json"), "rb").read()).hexdigest())
    xx = C.load(os.path.join(xx_dir, "vs_xx_check_out/out/compare.json"))
    out["same_as_2026_12_22_check"] = dict(circuits_same={n: sha_night[n] == sha_1222.get(n) for n in by},
                                           answers_same=ans_same,
                                           own_free_fermion_vs_answers={t: xx[t]["max_method1"] for t in TAGS})
    same_job, k_in_file = {}, {}
    from qiskit import qpy
    for it in items:
        with open(os.path.join(night, "vt/runs", it["name"] + ".qpy"), "rb") as f:
            q2 = qpy.load(f)
        k = k_in_file.get(it["name"], 0)          # a run file may hold several circuits (the sentinel holds 4)
        k_in_file[it["name"]] = k + 1
        same_job[f"{it['pub']} {it['name']}"] = [str(x) for x in q2[k].data] == [str(x) for x in it["qc"].data]
    out["runs_qpy_same_as_job"] = same_job
    L.append(f"circuits: {len(items)} x {man['shots']} shots ({len(by)} run files); vt/runs = the job's circuits, pub by pub: "
             f"{sum(same_job.values())} of {len(items)}")
    L.append(f"  the {len(by)} qpy files are the bytes checked on 2026-12-22: {sum(out['same_as_2026_12_22_check']['circuits_same'].values())} of {len(by)}; "
             f"vt_answers.json the same bytes: {ans_same}; own free fermions vs answers then (max |diff|): "
             + ", ".join(f"{t[-3:]} {xx[t]['max_method1']:.1e}" for t in TAGS))
    # twin answers by own stabilizer run
    twin_diff = {}
    for t in TAGS:
        n = f"p2d_{t}_twin"
        ex = twin_exact(by[n]["qc"], by[n]["run"])
        twin_diff[t] = max(abs(ex[k] - tw[t][k]) for k in tw[t])
    out["twin_answers_check"] = twin_diff
    L.append("  twin answers by own stabilizer run, max |diff| vs vt_answers_twin.json: " + ", ".join(f"{t[-3:]} {d:.1e}" for t, d in twin_diff.items()))
    L.append("")
    L.append("tag   MSE      ms/2     A             r_twin   twin verdict        s_mirror  mirror verdict      | B: M - M_exact (2 SE indep / per-shot)")
    res = {}
    for t in TAGS:
        z, se, n = per_label(by[f"p2d_{t}"])
        zf = per_label(by[f"p2d_{t}_floor"])[0]
        zm = per_label(by[f"p2d_{t}_mirror"])[0]
        zt = per_label(by[f"p2d_{t}_twin"])[0]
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
        se_shot = per_shot_mean_se(by[f"p2d_{t}"], len(labs))
        res[t] = dict(z=z, z_floor=zf, z_mirror=zm, z_twin=zt, mse=mse, mean_square=ms, A=A, r_twin=r, twin_verdict=v_twin,
                      s_mirror=s, mirror_verdict=v_mir, M=M, M_exact=Me, se_M_independent=se_ind, se_M_per_shot=se_shot,
                      B_independent=abs(M - Me) <= 2 * se_ind, B_per_shot=abs(M - Me) <= 2 * se_shot,
                      twin_hit=(v_twin == "SAYS READS") == (A == "READS"), mirror_hit=(v_mir == "SAYS READS") == (A == "READS"))
        L.append(f"{t[-3:]}   {mse:.4f}   {ms / 2:.4f}   {A:13s} {r:.4f}   {v_twin:19s} {s:.4f}    {v_mir:19s} | "
                 f"{M - Me:+.4f} ({2 * se_ind:.4f} / {2 * se_shot:.4f}) {res[t]['B_independent']}/{res[t]['B_per_shot']}")
    out["verdicts"] = res
    L.append(f"line 1 - 1/sqrt(2) = {LINE:.6f}")
    print(C.write_out(out_dir, ("vt_second_hand.json", "vt_second_hand_out.txt"), out, L))


def compare(night, xx_dir, out_dir):
    """Own numbers against the record's vt/verdict_scores.json (opened only here)."""
    m = C.load(os.path.join(out_dir, "vt_second_hand.json"))["verdicts"]
    rec = C.load(os.path.join(night, "vt/verdict_scores.json"))
    base, count, words = C.Compare(), {}, []

    def note(key, a, b):
        count[key] = count.get(key, 0) + 1
        base.note(key, a, b)
    note("line", LINE, rec["line"])
    for t in TAGS:
        v, r = m[t], rec["circuits"][t]
        note("A: mean square error", v["mse"], r["A"]["mse"])
        note("A: mean square of the answer", v["mean_square"], r["A"]["mean_square"])
        note("r_twin", v["r_twin"], r["r_twin"])
        note("mirror shrink s", v["s_mirror"], r["mirror_shrink"])
        # beside in the record's A: r = sum z e / sum e^2 on the user circuit itself (own, same formula)
        e = C.load(os.path.join(night, "vt_answers.json"))[t]
        r_user = sum(v["z"][k] * e[k] for k in e) / sum(e[k] ** 2 for k in e)
        note("beside: the record's A r (user circuit, sum z e / sum e^2)", r_user, r["A"]["r"])
        for item, mine, theirs in (("A", v["A"], r["A"]["reads"]), ("A (bool)", v["A"] == "READS", r["measure_A"]),
                                   ("twin verdict", v["twin_verdict"] == "SAYS READS", r["twin_says_reads"]),
                                   ("mirror verdict", v["mirror_verdict"] == "SAYS READS", r["mirror_says_reads"]),
                                   ("beside B close (SE of the mean, qubits independent)", v["B_independent"], r["beside_B_close"]),
                                   ("beside B close (SE of the mean, per shot)", v["B_per_shot"], r["beside_B_close"])):
            words.append([t, item, mine, theirs, mine == theirs])
    L = [f"{k}: {count[k]} values, largest difference {base.diff[k]:.1e}" for k in count]
    wd = [w for w in words if not w[4]]
    L.append(f"verdicts: {len(words) - len(wd)} of {len(words)} the same; different: {wd or 'none'}")
    L += [f"  {w[0]} {w[1]}: mine {w[2]}, record {w[3]}" for w in words]
    L.append("not compared: the record's A 'agrees' (its meaning is not in the declaration)")
    print(C.write_out(out_dir, ("compare.json", "compare_out.txt"), dict(diff=base.diff, count=count, words=words), L))


if __name__ == "__main__":
    {"compute": compute, "compare": compare}[sys.argv[1]](*sys.argv[2:5])
