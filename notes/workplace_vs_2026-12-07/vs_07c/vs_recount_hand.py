"""VS 12-07c item 1: a second hand on the rebuilt sample report.json (no psf-verify code used for parts 2 and 4).
  python vs_recount_hand.py REPORT.json CHECK_REPORT.py
1. runs check_report.py on the report (expects exit 0, RECOUNT MATCHES);
2. recomputes <Z> per qubit for the user circuit, its floor and its mirror straight from counts (clbit i = i-th char
   from the right of the key), and the floor / mirror means, against the card (3 decimals);
3. changes one count by moving one shot between two keys, runs check_report.py again (expects exit 1);
4. the cost_of_checking row by hand: 2.6 + 2.69e-4 x circuits x shots, rounded to 1 decimal."""
import json, subprocess, sys, tempfile, os
rep_path, check = sys.argv[1], sys.argv[2]
rep = json.load(open(rep_path, encoding="utf-8"))

def run_check(path):
    p = subprocess.run([sys.executable, check, path], capture_output=True, text=True)
    word = next((l.strip("* ") for l in p.stdout.splitlines() if l.startswith("**RECOUNT")), "(no verdict line)")
    return p.returncode, word

code, word = run_check(rep_path)
print(f"1. check_report.py: exit {code}, {word}")

man = {e["label"]: e for e in rep["manifest"]}
def zs(label, qubits):
    cnt = rep["counts"][label]; tot = sum(cnt.values()); out = []
    for i, _ in enumerate(qubits):
        n1 = sum(v for k, v in cnt.items() if k.replace(" ", "")[-1 - i] == "1")
        out.append((tot - 2 * n1) / tot)
    return out, tot
bad = 0
for lab, card in rep["cards"].items():
    meas = man[lab]["measured"]
    z, tot = zs(lab, meas)
    kinds = {e["kind"]: l for l, e in man.items() if e.get("of") == lab}
    fz, _ = zs(kinds["floor"], meas) if "floor" in kinds else (None, 0)
    mz, _ = zs(kinds["zero_mirror"], meas) if "zero_mirror" in kinds else (None, 0)
    for i, row in enumerate(card["qubits"]):
        for name, mine in (("z", z), ("floor", fz), ("mirror", mz)):
            if mine is None or name not in row: continue
            if abs(round(mine[i], 3) - round(row[name], 3)) > 1e-9:
                bad += 1; print(f"   differs: {lab} q{row['q']} {name} hand {mine[i]:.3f} card {row[name]:.3f}")
    means = {"floor_mean": fz, "mirror_mean": mz}
    for k, v in means.items():
        if v is not None and k in card:
            h = sum(v) / len(v)
            ok = abs(round(h, 3) - round(card[k], 3)) < 1e-9
            bad += 0 if ok else 1
            print(f"   {lab} {k}: hand {h:.3f}, card {card[k]:.3f}, {'same' if ok else 'differs'}")
    print(f"2. hand <Z> of {lab}: {len(card['qubits'])} qubits x (z, floor, mirror), shots {tot}, differing {bad}")

cnt = rep["counts"][next(iter(rep["cards"]))]
keys = sorted(cnt, key=lambda k: -cnt[k]); a, b = keys[0], keys[1]
bent = json.loads(json.dumps(rep)); c2 = bent["counts"][next(iter(rep["cards"]))]
c2[a] -= 1; c2[b] += 1
with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
    json.dump(bent, f); tmp = f.name
code3, word3 = run_check(tmp); os.unlink(tmp)
print(f"3. one shot moved between two keys of the user circuit: exit {code3}, {word3}")

cc = rep.get("cost_of_checking")
if cc is None:
    print("4. cost_of_checking: not in the report")
else:
    n_all, shots = len(rep["manifest"]), rep["shots"]
    n_user = sum(1 for e in rep["manifest"] if e["kind"] == "user")
    hand = {"with": round(2.6 + 2.69e-4 * n_all * shots, 1), "without": round(2.6 + 2.69e-4 * n_user * shots, 1),
            "added_circuits": n_all - n_user, "added_shots": (n_all - n_user) * shots}
    print(f"4. cost_of_checking in the report: {json.dumps(cc, ensure_ascii=False)}")
    print(f"   by hand: {hand}")
