"""Verdict accuracy on a coming night (DRAFT, not declared; prereg/drafts-2026-12-22l/verdict_accuracy.md).

Workplace Claude, 2026-12-22n; author The Architect. Scores a psf-os user2d batch built with --twin (gpu/ffxx91.py
--twin): per user circuit, the measure A (psf-verify 0.1.1's READS of the user circuit against its answer: MSE <=
mean square / 2), beside B (|M - M_exact| <= 2 SE of M), and the two verdicts made from the checks alone:
  - twin:   r_twin = sum z e / sum e^2 over the twin's qubits; SAYS READS when r_twin >= 1 - 1/sqrt(2);
  - mirror: the mean over the user circuit's qubits of sqrt(max(0, floor) x max(0, mirror)); SAYS READS when >= the
            same line.
gpu/twin_score.py's verdict() is imported read only (its READS and r are the same as psf-verify 0.1.1's verdict()).

  score  OUT USER_ANSWERS.json TWIN_ANSWERS.json     writes OUT/verdict_scores.json and prints one line per circuit
  fake   OUT USER_ANSWERS.json TWIN_ANSWERS.json [--seed N]
                                                      made-up counts from the noise-free <Z> of each circuit (never a
                                                      result), so that score can be tried
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import twin_score as TS  # noqa: E402  (read only: verdict, LINE)

LINE = 1 - 1 / math.sqrt(2)


def mirror_shrink(z_floor, z_mirror):
    return float(np.mean([math.sqrt(max(0.0, f) * max(0.0, m)) for f, m in zip(z_floor, z_mirror)]))


def verdicts_of(card, labels, z_twin, twin_answer):
    """One user circuit: card (psf-os user2d card with exact answers), the twin's labels, z and exact answer."""
    q = {x["q"]: x for x in card["qubits"]}
    zu = np.array([q[lab]["z"] for lab in labels])
    eu = np.array([q[lab]["exact"] for lab in labels])
    et = np.array([twin_answer[str(lab)] for lab in labels])
    a = TS.verdict(zu, eu)
    t = TS.verdict(np.asarray(z_twin, float), et)
    s = mirror_shrink([q[lab]["floor"] for lab in labels], [q[lab]["mirror"] for lab in labels])
    ans = card.get("answered") or {}
    b = (abs(ans["difference"]) <= ans["two_se"]) if ans.get("two_se") is not None else None
    return dict(measure_A=a["reads"] == "READS", A=a, beside_B_close=b, r_twin=t["r"],
                twin_says_reads=bool(t["r"] >= LINE), mirror_shrink=s, mirror_says_reads=bool(s >= LINE))


def cmd_score(a):
    from psf_os import job as J, user2d as U
    from psf_os.kim import z_values
    ua, ta = json.load(open(a.user_answers)), json.load(open(a.twin_answers))
    read = J.read(os.path.join(a.out, "job"), os.path.join(a.out, "runs"))
    cards = U.cards(os.path.join(a.out, "job"), os.path.join(a.out, "runs"), ua)
    rows = {}
    for tag in sorted(ta):
        labels = zt = None
        for name, (rec, cc) in read.items():
            if rec.get("psfos_job", {}).get("kind") == "user2d_twin" and U._tag_of(name, rec) == tag:
                labels = rec["labels"]
                zt, _ = z_values(cc[(rec["points"][0]["input"], "z")], len(labels))
        v = verdicts_of(cards[tag], labels, zt, ta[tag])
        rows[tag] = v
        print(f"{tag}: A {'READS' if v['measure_A'] else 'DOES NOT READ'} | twin r {v['r_twin']:.3f} says "
              f"{'READS' if v['twin_says_reads'] else 'DOES NOT READ'} | mirror {v['mirror_shrink']:.3f} says "
              f"{'READS' if v['mirror_says_reads'] else 'DOES NOT READ'} | B close {v['beside_B_close']}")
    json.dump(dict(draft="prereg/drafts-2026-12-22l/verdict_accuracy.md", line=LINE, circuits=rows),
              open(os.path.join(a.out, "verdict_scores.json"), "w"), indent=1)
    return 0


def cmd_fake(a):
    """Made-up counts (never a result): every measured qubit an independent bit with the <Z> the circuit should give
    without noise: the user circuit its answer, the twin its twin answer, floor, mirror and sentinel 1 (all zeros).
    (A noise-free MPS simulation of the job's own circuits was tried first, 2026-12-22n, and did not end in 10 min.)"""
    import random
    from qiskit import qpy
    from psf_os import user2d as U
    ua, ta = json.load(open(a.user_answers)), json.load(open(a.twin_answers))
    rng = random.Random(a.seed)
    man = json.load(open(os.path.join(a.out, "job", "manifest.json")))
    rows = []
    for i, p in enumerate(man["pubs"]):
        name = man["cells"][p["cell"]]["name"]
        rec = json.load(open(os.path.join(a.out, "runs", name + ".json")))
        kind = rec.get("psfos_job", {}).get("kind")
        with open(os.path.join(a.out, "runs", name + ".qpy"), "rb") as fh:
            nclb = qpy.load(fh)[p.get("point", 0)].num_clbits
        labels = rec.get("labels") or []
        if kind == "user2d":
            z = [ua[U._tag_of(name, rec)][str(lab)] for lab in labels]
        elif kind == "user2d_twin":
            z = [ta[U._tag_of(name, rec)][str(lab)] for lab in labels]
        else:
            z = [1.0] * nclb
        z = (list(z) + [1.0] * nclb)[:nclb]
        counts = {}
        for _ in range(man["shots"]):
            bits = ["1" if rng.random() < (1 - zk) / 2 else "0" for zk in z]
            key = "".join(reversed(bits))
            counts[key] = counts.get(key, 0) + 1
        rows.append(dict(pub=i, counts=counts))
    json.dump(dict(fetched="FAKE (made-up counts from the noise-free <Z>; never a result)", job_id="FAKE",
                   status="FAKE", rows=rows), open(os.path.join(a.out, "job", "raw_counts.json"), "w"))
    print(f"verdict_night fake: {len(rows)} pubs of made-up counts written")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score")
    s.add_argument("out")
    s.add_argument("user_answers")
    s.add_argument("twin_answers")
    f = sub.add_parser("fake")
    f.add_argument("out")
    f.add_argument("user_answers")
    f.add_argument("twin_answers")
    f.add_argument("--seed", type=int, default=20261222)
    a = ap.parse_args()
    return {"score": cmd_score, "fake": cmd_fake}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
