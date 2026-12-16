"""The limit's margin over the charge formula (home's instruction of 2026-12-16e, item 1; the groups, the rule and
check F1 are in README section 5, committed before this was run).

    python proto/delays-time/margin.py [--out FILE] [--json FILE]
"""
from __future__ import annotations

import argparse
import json
import math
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
        f = T.seconds(x["circuits"], x["shots"], d, "formula")
        m = T.seconds(x["circuits"], x["shots"], d, "model")
        group = "unpriced" if (not x["dt"] and x["delay_dt_psfos"]) else "priced"
        out.append(dict(job=x["job"], n=x["circuits"], shots=x["shots"], charged=x["charged"], formula=f, model=m,
                        excess=x["charged"] - f, group=group, delay_dt=x["delay_dt_psfos"], dt=x["dt"]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    rs = rows()
    pr = [x for x in rs if x["group"] == "priced"]
    un = [x for x in rs if x["group"] == "unpriced"]
    mx = max(x["excess"] for x in pr)
    margin = math.ceil(mx)
    f1 = all(x["formula"] + margin >= x["charged"] for x in pr)
    lines = [f"{len(rs)} jobs: priced {len(pr)}, unpriced {len(un)} (no dt in the record, delays held)", "",
             f"largest charged - formula over the priced jobs: {mx:+.2f} s; margin proposed (rounded up): {margin} s",
             f"F1 every priced job has formula + margin >= charged: {'PASS' if f1 else 'FAIL'}", ""]
    for g, xs in (("priced", pr), ("unpriced", un)):
        lines.append(f"{g}: the five largest charged - formula")
        for x in sorted(xs, key=lambda x: -x["excess"])[:5]:
            lines.append(f"  {x['job']}: {x['n']} x {x['shots']}, charged {x['charged']} s, formula {x['formula']:.2f} s, "
                         f"excess {x['excess']:+.2f} s" + (f", delays {x['delay_dt']} dt not priced" if g == "unpriced" else ""))
        lines.append("")
    for L in LIMITS:
        vs_model = [x for x in rs if (x["formula"] + margin <= L) != (x["model"] <= L)]
        vs_formula = [x for x in rs if (x["formula"] + margin <= L) != (x["formula"] <= L)]
        lines.append(f"limit {L} s: formula + {margin} differs from the model on {len(vs_model)}, from the formula alone on "
                     f"{len(vs_formula)}")
        for tag, xs in (("against the model", vs_model), ("against the formula alone", vs_formula)):
            for x in xs:
                lines.append(f"  {tag}: {x['job']}: formula + margin {x['formula'] + margin:.2f}, model {x['model']:.2f}, "
                             f"formula {x['formula']:.2f}, charged {x['charged']} ({x['group']})")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    if a.json:
        json.dump(dict(margin=margin, largest_excess=mx, priced=len(pr), unpriced=len(un), rows=rs), open(a.json, "w"), indent=1)
    return 0 if f1 else 1


if __name__ == "__main__":
    sys.exit(main())
