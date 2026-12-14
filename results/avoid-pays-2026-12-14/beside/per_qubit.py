"""Beside, not declared (home, 2026-12-14): per-qubit P(reads 0) on each chain's mirror / on its readout0, avoid-pays 2026-12-14.
usage, from the notebook root with psf-os 0.3.3 on the path: python results/avoid-pays-2026-12-14/beside/per_qubit.py results/avoid-pays-2026-12-14/pays
"""
import json, os, sys
sys.path.insert(0, "gpu")
import avoid_pays as A
S = A.S if hasattr(A, "S") else None
out = sys.argv[1]
cnt = S._counts_by_name(out)
for name in sorted(cnt):
    if not name.endswith("_mirror"):
        continue
    run = json.load(open(os.path.join(out, "runs", name + ".json")))
    ch = run["measured"]
    ro0 = cnt[name.replace("_mirror", "_ro0")]
    row = []
    for k, q in enumerate(ch):
        row.append(f"{q}:{A._p_bit(cnt[name], k)[0]:.3f}/{A._p_bit(ro0, k)[0]:.3f}")
    print(name, " ".join(row))
