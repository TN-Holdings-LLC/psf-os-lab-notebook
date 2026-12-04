"""Write fake raw_counts.json for a split1014 build (home, 2026-12-04, before the data): ideal outcomes, or planted effects."""
import json, os, sys, random
out, mode = sys.argv[1], sys.argv[2]
man = json.load(open(os.path.join(out, "job", "manifest.json")))
names = {c["cell"]: c["name"] for c in man["cells"]}
rng = random.Random(7)
rows = []
for i, p in enumerate(man["pubs"]):
    n = names[p["cell"]]
    r = json.load(open(os.path.join(out, "runs", n + ".json")))
    meas, ideal = r["measured"], {int(k): v for k, v in r["ideal"].items()}
    counts = {}
    for _ in range(4000):
        bits = []
        for q in meas:
            b = ideal[q]
            flip = 0.0
            if mode == "planted":
                if n == "a_wait_s1_tau3" and q == 102: flip = 0.30      # relaxation on 102
                if n.startswith("b_cz_101_102_k16"): flip = 0.20        # CZ errors on 101-102
                if n == "a2_plus_nodd": flip = 0.25                      # dephasing that DD removes
            if rng.random() < flip: b ^= 1
            bits.append(str(b))
        key = "".join(reversed(bits))   # rightmost = clbit 0
        counts[key] = counts.get(key, 0) + 1
    rows.append({"pub": str(i), "counts": str(counts)})
json.dump({"fetched": "fake", "job_id": "fake", "status": "DONE", "rows": rows},
          open(os.path.join(out, "job", "raw_counts.json"), "w"))
