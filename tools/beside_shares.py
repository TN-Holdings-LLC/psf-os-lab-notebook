"""Beside line for a night's README: the readout shares, from the small readout job, of the qubits the night's main job
uses; no word, no placement, nothing changed. Author The Architect (workplace, 2026-12-21; home's instruction of
2026-12-21c, items 1 and 2: the owner's decision 12 of 2026-12-21). Undeclared. tools/night_beside.py is not changed
(on 2026-12-20 it could not read the G and Q night's manifest; this tool names the manifests it reads and stops on
any other).

  python tools/beside_shares.py OUT/pre/readout.json OUT/<night>/job/manifest.json [--below 0.9]

Reads the manifest's own block:
  - echo_night: the chain; per chain qubit P(0 | |0>) and P(1 | |1>), and the qubits whose smaller share is below the
    threshold (0.9, the readout rule's);
  - q90_rz (2026-12-22e): the chain, as echo_night;
  - demon_night (2026-12-22e): the three qubits B, A, C, the same way;
  - detect_night: the plan's planted sites (the coupler edges' qubits, the rotation qubits, the delay qubits); per
    group the same, and the shares that group's plant acts on (rotation: P(0 | |0>); delay: P(1 | |1>));
  - detect_night2 (2026-12-25b): the coupler edges' qubits, and the rotation and delay qubits per strength.
"""
import argparse
import json
import sys


def groups_of(manifest):
    if "echo_night" in manifest:
        return {"chain": manifest["echo_night"]["chain"]}
    if "q90_rz" in manifest:                      # 2026-12-22e: the qubit-90 drafts
        return {"chain": manifest["q90_rz"]["chain"]}
    if "demon_night" in manifest:                 # 2026-12-22e: the demon draft (B, A, C)
        return {"demon qubits": manifest["demon_night"]["chain"]}
    if "detect_night" in manifest:
        p = manifest["detect_night"]
        return {"coupler qubits": sorted({q for e in p["edges"] for q in e}), "rotation qubits": p["rotation"],
                "delay qubits": p["delay"]}
    if "detect_night2" in manifest:               # 2026-12-25b: the second detection night (sites by strength)
        p = manifest["detect_night2"]
        g = {"coupler qubits": sorted({q for e in p["edges"] for q in e})}
        for t, qs in p["rotation_by_strength"].items():
            g[f"rotation rx({t}) qubits"] = qs
        for d, qs in p["delay_by_strength"].items():
            g[f"delay {d} dt qubits"] = qs
        return g
    raise SystemExit("STOP: the manifest holds none of echo_night, q90_rz, demon_night, detect_night, detect_night2 (keys: "
                     + ", ".join(sorted(manifest)) + ")")


def line(readout, manifest, below):
    q = json.load(open(readout))["qubits"]
    parts = []
    for name, qs in groups_of(json.load(open(manifest))).items():
        cells, low = [], []
        for x in qs:
            r = q.get(str(x))
            if r is None:
                cells.append(f"{x} (not in the readout job)")
                low.append(f"{x} (not in the readout job)")
                continue
            p0, p1 = r["p0_given_0"], r["p1_given_1"]
            cells.append(f"{x} {p0:.3f}/{p1:.3f}")
            if min(p0, p1) < below:
                low.append(str(x))
        parts.append(f"{name} [P(0 | |0>)/P(1 | |1>)]: " + ", ".join(cells)
                     + f"; below {below}: " + (", ".join(low) if low else "none"))
    return "beside, no word (the small readout job): " + " | ".join(parts)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("readout")
    ap.add_argument("manifest")
    ap.add_argument("--below", type=float, default=0.9)
    a = ap.parse_args(argv)
    print(line(a.readout, a.manifest, a.below))
    return 0


if __name__ == "__main__":
    sys.exit(main())
