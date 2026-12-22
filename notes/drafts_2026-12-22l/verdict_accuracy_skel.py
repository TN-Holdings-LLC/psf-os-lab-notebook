"""Skeleton for prereg/drafts-2026-12-22l/verdict_accuracy.md (workplace Claude, 2026-12-22; author The Architect).

Input: rows {"night", "device", "circuit", "says_reads": bool, "close": bool} (one per user circuit; says_reads from
the twin line, close from the measure the owner picks). Output: the four cells, the hit rate, the two miss rates and
their SEs (circuits as the unit, p = (x + 0.5) / (n + 1), SE = sqrt(p (1 - p) / n)), and the per-night table.
Tried on made-up rows only (`fake`); never run on a record before the draft is declared.

  python notes/drafts_2026-12-22l/verdict_accuracy_skel.py fake      # made-up rows, printed with the counts
  python notes/drafts_2026-12-22l/verdict_accuracy_skel.py ROWS.json
"""
import json
import math
import random
import sys


def rate(x, n):
    if n == 0:
        return dict(x=x, n=n, rate=None, se=None)
    p = (x + 0.5) / (n + 1)
    return dict(x=x, n=n, rate=x / n, se=math.sqrt(p * (1 - p) / n))


def count(rows):
    cells = {"reads_close": 0, "reads_not_close": 0, "not_reads_not_close": 0, "not_reads_close": 0}
    for r in rows:
        key = ("reads_" if r["says_reads"] else "not_reads_") + ("close" if r["close"] else "not_close")
        cells[key] += 1
    n = len(rows)
    says = cells["reads_close"] + cells["reads_not_close"]
    says_not = cells["not_reads_not_close"] + cells["not_reads_close"]
    out = dict(cells=cells, n=n,
               hit=rate(cells["reads_close"] + cells["not_reads_not_close"], n),
               trusted_wrongly=rate(cells["reads_not_close"], says),
               thrown_away_wrongly=rate(cells["not_reads_close"], says_not),
               doing_nothing_close=rate(cells["reads_close"] + cells["not_reads_close"], n))
    by = {}
    for r in rows:
        by.setdefault((r["night"], r["device"]), []).append(r)
    out["beside_per_night"] = {f"{k[0]} {k[1]}": count_cells(v) for k, v in sorted(by.items())}
    return out


def count_cells(rows):
    c = {"reads_close": 0, "reads_not_close": 0, "not_reads_not_close": 0, "not_reads_close": 0}
    for r in rows:
        c[("reads_" if r["says_reads"] else "not_reads_") + ("close" if r["close"] else "not_close")] += 1
    return c


def fake(seed=20261222):
    rng = random.Random(seed)
    rows = []
    for i in range(10):
        rows.append(dict(night="FAKE-1" if i < 6 else "FAKE-2", device="fake_dev", circuit=f"c{i}",
                         says_reads=rng.random() < 0.6, close=rng.random() < 0.5))
    return rows


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    rows = fake() if sys.argv[1] == "fake" else json.load(open(sys.argv[1]))
    if sys.argv[1] == "fake":
        print("MADE-UP ROWS (never a result):")
        for r in rows:
            print(f"  {r['night']} {r['circuit']}: says_reads {r['says_reads']}, close {r['close']}")
    print(json.dumps(count(rows), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
