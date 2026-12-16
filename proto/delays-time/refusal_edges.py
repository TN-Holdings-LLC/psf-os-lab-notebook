"""The charge formula as the rule: where the refusal of an over-long job would change (home's instruction of
2026-12-16c, item 2; conditions E1 and E2 in README section 4, committed before this was run).

Reads compare_records_2026-12-16.json (126 recorded jobs: circuits, shots, charged seconds, psf-os's delays in dt, dt)
and recomputes both rows of time_model unrounded.

    python proto/delays-time/refusal_edges.py [--out FILE]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import time_model as T                                      # noqa: E402

LIMITS = (60, 120, 160)


def rows():
    out = []
    for x in json.load(open(os.path.join(HERE, "compare_records_2026-12-16.json"))):
        d = (x["delay_dt_psfos"] * x["dt"]) if x["dt"] else 0.0
        m = T.seconds(x["circuits"], x["shots"], d, "model")
        f = T.seconds(x["circuits"], x["shots"], d, "formula")
        out.append(dict(job=x["job"], n=x["circuits"], shots=x["shots"], charged=x["charged"], model=m, formula=f))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    rs = rows()
    e1 = [x for x in rs if abs((x["model"] - x["formula"]) - (0.4 + 0.036 * x["n"] + 1e-6 * x["n"] * x["shots"])) > 1e-9]
    e2 = [x for x in rs if x["formula"] > x["model"]]
    lines = [f"{len(rs)} recorded jobs", f"E1 (model - formula = 0.4 + 0.036 n + 1e-6 n shots): "
             f"{'PASS' if not e1 else 'FAIL ' + str(len(e1))}", f"E2 (no job with formula > model): "
             f"{'PASS' if not e2 else 'FAIL ' + str(len(e2))}", ""]
    gap = sorted(x["model"] - x["formula"] for x in rs)
    lines.append(f"model - formula over the jobs: {gap[0]:.2f} .. {gap[-1]:.2f} s")
    lines.append("")
    for L in LIMITS:
        lt = [x for x in rs if x["formula"] <= L < x["model"]]
        lc = [x for x in rs if x["formula"] <= L < x["charged"]]
        over_model = [x for x in rs if x["model"] > L]
        lines.append(f"limit {L} s: jobs over the limit by the model {len(over_model)}, by the formula "
                     f"{sum(1 for x in rs if x['formula'] > L)}, by the charged seconds {sum(1 for x in rs if x['charged'] > L)}")
        lines.append(f"  let through only under the formula (formula <= {L} < model): {len(lt)}")
        for x in lt:
            lines.append(f"    {x['job']}: {x['n']} x {x['shots']}, formula {x['formula']:.2f}, model {x['model']:.2f}, "
                         f"charged {x['charged']}")
        lines.append(f"  let through by the formula although charged over {L} s (formula <= {L} < charged): {len(lc)}")
        for x in lc:
            lines.append(f"    {x['job']}: {x['n']} x {x['shots']}, formula {x['formula']:.2f}, model {x['model']:.2f}, "
                         f"charged {x['charged']}")
        lines.append("")
    under = sorted((x for x in rs if x["charged"] > x["formula"]), key=lambda x: x["formula"] - x["charged"])
    lines.append(f"jobs charged more than the formula: {len(under)} (the five largest)")
    for x in under[:5]:
        lines.append(f"  {x['job']}: {x['n']} x {x['shots']}, formula {x['formula']:.2f}, model {x['model']:.2f}, "
                     f"charged {x['charged']}")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    return 0 if not (e1 or e2) else 1


if __name__ == "__main__":
    sys.exit(main())
