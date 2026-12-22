"""Skeleton for prereg/drafts-2026-12-22l/verdict_accuracy.md (workplace Claude, 2026-12-22, changed 2026-12-22m;
author The Architect).

Input: rows {"night", "device", "circuit", "r_twin", "z_floor": [...], "z_mirror": [...], "reads": bool}, one per user
circuit (reads: psf-verify 0.1.1's READS of the user circuit against its answer, measure A). Output, for the twin
verdict (r_twin >= READ_LINE) and the mirror verdict (mean of sqrt(max(0, floor) x max(0, mirror)) >= READ_LINE):
the four cells, the hit rate, the two miss rates and their SEs (circuits as the unit, p = (x + 0.5) / (n + 1),
SE = sqrt(p (1 - p) / n)); the doing-nothing reference; the two verdicts' agreement.
Tried on made-up rows only (`fake`); never run on a record before the draft is declared.

  python notes/drafts_2026-12-22l/verdict_accuracy_skel.py fake
  python notes/drafts_2026-12-22l/verdict_accuracy_skel.py ROWS.json
"""
import json
import math
import random
import sys

READ_LINE = 1 - 1 / math.sqrt(2)     # psf_verify.words.READ_LINE


def rate(x, n):
    if n == 0:
        return dict(x=x, n=n, rate=None, se=None)
    p = (x + 0.5) / (n + 1)
    return dict(x=x, n=n, rate=x / n, se=math.sqrt(p * (1 - p) / n))


def mirror_shrink(z_floor, z_mirror):
    return sum(math.sqrt(max(0.0, f) * max(0.0, m)) for f, m in zip(z_floor, z_mirror)) / len(z_floor)


def says(row):
    return dict(twin=row["r_twin"] >= READ_LINE, mirror=mirror_shrink(row["z_floor"], row["z_mirror"]) >= READ_LINE)


def cells(pairs):
    c = {"says_reads_reads": 0, "says_reads_not": 0, "says_not_not": 0, "says_not_reads": 0}
    for s, r in pairs:
        c[("says_reads_" if s else "says_not_") + ("reads" if r else "not")] += 1
    n = len(pairs)
    sr = c["says_reads_reads"] + c["says_reads_not"]
    sn = c["says_not_not"] + c["says_not_reads"]
    return dict(cells=c, n=n, hit=rate(c["says_reads_reads"] + c["says_not_not"], n),
                trusted_wrongly=rate(c["says_reads_not"], sr), thrown_away_wrongly=rate(c["says_not_reads"], sn))


def count(rows):
    v = [says(r) for r in rows]
    out = {k: cells([(s[k], r["reads"]) for s, r in zip(v, rows)]) for k in ("twin", "mirror")}
    out["doing_nothing_reads"] = rate(sum(1 for r in rows if r["reads"]), len(rows))
    out["beside_verdicts_agree"] = rate(sum(1 for s in v if s["twin"] == s["mirror"]), len(rows))
    out["per_circuit"] = [dict(circuit=r["circuit"], r_twin=r["r_twin"],
                               mirror_shrink=mirror_shrink(r["z_floor"], r["z_mirror"]), says=s, reads=r["reads"])
                          for r, s in zip(rows, v)]
    return out


def fake(seed=20261222):
    rng = random.Random(seed)
    rows = []
    for i in range(6):
        nq = 4
        rows.append(dict(night="FAKE", device="fake_dev", circuit=f"c{i}", r_twin=round(rng.uniform(0.1, 0.6), 3),
                         z_floor=[round(rng.uniform(0.85, 0.98), 3) for _ in range(nq)],
                         z_mirror=[round(rng.uniform(-0.05, 0.4), 3) for _ in range(nq)],
                         reads=rng.random() < 0.5))
    return rows


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    rows = fake() if sys.argv[1] == "fake" else json.load(open(sys.argv[1]))
    if sys.argv[1] == "fake":
        print("MADE-UP ROWS (never a result):")
        for r in rows:
            print(f"  {r['circuit']}: r_twin {r['r_twin']}, floor {r['z_floor']}, mirror {r['z_mirror']}, reads {r['reads']}")
    print(json.dumps(count(rows), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
