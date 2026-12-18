"""Beside lines for a night's README, read from files the night already wrote; no word, no placement, nothing changed.
Author The Architect (workplace, 2026-12-18; home's instruction of 2026-12-18, item 1, "横だけの追加"). Undeclared.

  python tools/night_beside.py chains-low OUT/pre/readout.json OUT/<night>/job/manifest.json [--below 0.9]
      one line: per chain of the main job (the wall's chain, or avoid-pays' G0..W2), its qubits whose smaller readout
      share, min(P(0 | |0>), P(1 | |1>)) from the small readout job, is below the threshold (0.9, the readout rule's)
  python tools/night_beside.py wall-ratio OUT/wall/score.json
      one line: per step t, the device's d = M(XX) - M(XXZ) over the exact d (not defined where the exact d is 0)
"""
import argparse
import json
import sys


def chains_of(manifest):
    if "wall_night" in manifest:
        return {"chain": manifest["wall_night"]["chain"]}
    if "avoid_pays" in manifest:
        return {k: v["chain"] for k, v in manifest["avoid_pays"]["chains"].items()}
    raise SystemExit("STOP: the manifest holds neither wall_night nor avoid_pays")


def chains_low(readout, manifest, below):
    q = json.load(open(readout))["qubits"]
    parts = []
    for name, chain in chains_of(json.load(open(manifest))).items():
        low = []
        for x in chain:
            r = q.get(str(x))
            if r is None:
                low.append(f"{x} (not in the readout job)")
            elif min(r["p0_given_0"], r["p1_given_1"]) < below:
                low.append(f"{x} ({min(r['p0_given_0'], r['p1_given_1']):.3f})")
        parts.append(f"{name}: {', '.join(low) if low else 'none'}")
    return f"beside, no word: chain qubits below {below} in the small readout job: " + "; ".join(parts)


def wall_ratio(score):
    parts = []
    for r in json.load(open(score)):
        if abs(r["d_exact"]) < 1e-9:
            parts.append(f"t {r['steps']}: d {r['d']:+.3f}, exact 0 (ratio not defined)")
        else:
            parts.append(f"t {r['steps']}: d {r['d']:+.3f} / exact {r['d_exact']:+.3f} = {r['d'] / r['d_exact']:.2f}")
    return "beside, no word: the device's d over the exact d: " + "; ".join(parts)


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("chains-low")
    a.add_argument("readout")
    a.add_argument("manifest")
    a.add_argument("--below", type=float, default=0.9)
    b = sub.add_parser("wall-ratio")
    b.add_argument("score")
    x = ap.parse_args(argv)
    print(chains_low(x.readout, x.manifest, x.below) if x.cmd == "chains-low" else wall_ratio(x.score))
    return 0


if __name__ == "__main__":
    sys.exit(main())
