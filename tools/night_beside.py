"""Beside lines for a night's README, read from files the night already wrote; no word, no placement, nothing changed.
Author The Architect (workplace, 2026-12-18; home's instruction of 2026-12-18, item 1, "横だけの追加"). Undeclared.

  python tools/night_beside.py chains-low OUT/pre/readout.json OUT/<night>/job/manifest.json [--below 0.9]
      one line: per chain of the main job (the wall's chain, or avoid-pays' G0..W2), its qubits whose smaller readout
      share, min(P(0 | |0>), P(1 | |1>)) from the small readout job, is below the threshold (0.9, the readout rule's)
  python tools/night_beside.py wall-ratio OUT/wall/score.json
      one line: per step t, the device's d = M(XX) - M(XXZ) over the exact d (not defined where the exact d is 0)
  python tools/night_beside.py wall-t0 OUT/wall/score.json OUT/pre/readout.json OUT/wall/job/manifest.json
      one line (a wall built with t = 0, the deep wall draft of 2026-12-18): M at t = 0 per chain, beside the sum over
      the chain's left half (prepared |0>) of 1 - P(0 | |0>) from the small readout job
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


def wall_t0(score, readout, manifest):
    rows = {r["steps"]: r for r in json.load(open(score))}
    if 0 not in rows:
        raise SystemExit("STOP: the score has no t = 0")
    chain = json.load(open(manifest))["wall_night"]["chain"]
    q = json.load(open(readout))["qubits"]
    left = chain[: len(chain) // 2]
    err = sum(1 - q[str(x)]["p0_given_0"] for x in left)
    c = rows[0]["chains"]
    return (f"beside, no word: t = 0, M (XX) {c['xx']['M']:.3f} (SE {c['xx']['se']:.3f}), M (XXZ) {c['xxz']['M']:.3f} "
            f"(SE {c['xxz']['se']:.3f}); the readout job's sum over the left half {left[0]}..{left[-1]} of "
            f"1 - P(0 | |0>): {err:.3f}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("chains-low")
    a.add_argument("readout")
    a.add_argument("manifest")
    a.add_argument("--below", type=float, default=0.9)
    b = sub.add_parser("wall-ratio")
    b.add_argument("score")
    c = sub.add_parser("wall-t0")
    c.add_argument("score")
    c.add_argument("readout")
    c.add_argument("manifest")
    x = ap.parse_args(argv)
    if x.cmd == "chains-low":
        print(chains_low(x.readout, x.manifest, x.below))
    elif x.cmd == "wall-ratio":
        print(wall_ratio(x.score))
    else:
        print(wall_t0(x.score, x.readout, x.manifest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
