"""Per-device margins for the limit (formula + margin), from the records themselves (home's instruction of 2026-12-17,
item 1; the rule, H1, H2 and the update are in README section 6, committed before this was run).

    python proto/delays-time/margin_device.py [--out FILE] [--json FILE] [--write MARGINS.json]

--write: the margins as computed go to MARGINS.json; when that file exists and a device's margin would rise, the old
value is kept, the new one is written beside it ("proposed") and the tool says so (the owner decides).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compare_records as CR                                # noqa: E402  (jobs(), one(): the records read as in section 2)
import time_model as T                                      # noqa: E402

LIMITS = (60, 120, 160)


def device_rows():
    out = []
    for d, charged in CR.jobs():
        x = CR.one(d, charged)
        man = json.load(open(os.path.join(d, "manifest.json")))
        x["device"] = (man.get("device") or {}).get("name") or "unnamed"
        dl = (x["delay_dt_psfos"] * x["dt"]) if x["dt"] else 0.0
        x["formula_exact"] = T.seconds(x["circuits"], x["shots"], dl, "formula")
        x["model_exact"] = T.seconds(x["circuits"], x["shots"], dl, "model")
        x["group"] = "unpriced" if (not x["dt"] and x["delay_dt_psfos"]) else "priced"
        x["excess"] = x["charged"] - x["formula_exact"]
        out.append(x)
    return out


def margins_of(rows):
    by = {}
    for x in rows:
        if x["group"] == "priced":
            by.setdefault(x["device"], []).append(x["excess"])
    m = {k: max(1, math.ceil(max(v))) for k, v in by.items()}
    m["no record"] = max(m.values())
    return m, {k: max(v) for k, v in by.items()}


def margin_for(m, dev):
    return m.get(dev, m["no record"])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--json")
    ap.add_argument("--write")
    a = ap.parse_args(argv)
    rows = device_rows()
    m, largest = margins_of(rows)
    want = {"ibm_fez": 2, "ibm_kingston": 4, "ibm_marrakesh": 11, "no record": 11}
    h1 = all(m.get(k) == v for k, v in want.items())
    h2 = all(x["formula_exact"] + margin_for(m, x["device"]) >= x["charged"] for x in rows if x["group"] == "priced")
    lines = [f"{len(rows)} jobs read from the records; priced {sum(x['group'] == 'priced' for x in rows)}, unpriced "
             f"{sum(x['group'] == 'unpriced' for x in rows)}", ""]
    for k in sorted(largest):
        n = sum(1 for x in rows if x["device"] == k and x["group"] == "priced")
        lines.append(f"  {k}: {n} priced jobs, largest charged - formula {largest[k]:+.2f} s -> margin {m[k]} s")
    lines.append(f"  a device with no record: {m['no record']} s")
    lines.append(f"H1 (fez 2, kingston 4, marrakesh 11, no record 11): {'PASS' if h1 else 'FAIL'}; got {m}")
    lines.append(f"H2 every priced job: formula + its device's margin >= charged: {'PASS' if h2 else 'FAIL'}")
    lines.append("")
    for L in LIMITS:
        dm = lambda x: x["formula_exact"] + margin_for(m, x["device"]) <= L      # noqa: E731
        for tag, other in (("the model", lambda x: x["model_exact"] <= L), ("the formula alone", lambda x: x["formula_exact"] <= L),
                           ("formula + 11 s for every device", lambda x: x["formula_exact"] + 11 <= L)):
            diff = [x for x in rows if dm(x) != other(x)]
            lines.append(f"limit {L} s: formula + device margin differs from {tag} on {len(diff)}")
            for x in diff:
                lines.append(f"    {x['job']} ({x['device']}): formula + {margin_for(m, x['device'])} = "
                             f"{x['formula_exact'] + margin_for(m, x['device']):.2f}, model {x['model_exact']:.2f}, "
                             f"formula {x['formula_exact']:.2f}, charged {x['charged']} ({x['group']}); "
                             f"{'let through' if dm(x) else 'refused'} by the device margin")
    if a.write:
        old = json.load(open(a.write)) if os.path.exists(a.write) else None
        doc = dict(rule="per device: the largest (charged - formula) over its priced jobs, rounded up, at least 1 s; "
                        "a device with no record takes the largest", margins=m,
                   largest_excess={k: round(v, 4) for k, v in largest.items()},
                   jobs=sum(1 for x in rows if x["group"] == "priced"))
        if old:
            rise = {k: v for k, v in m.items() if v > old["margins"].get(k, 0)}
            if rise:
                doc["margins"] = dict(old["margins"])
                doc["proposed"] = rise
                lines.append(f"UPDATE: margins would rise {rise}; kept {old['margins']}, written beside as 'proposed'")
        json.dump(doc, open(a.write, "w"), indent=1)
        lines.append(f"written: {os.path.basename(a.write)}")
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w").write(text + "\n")
    if a.json:
        json.dump(dict(margins=m, rows=[{k: v for k, v in x.items()} for x in rows]), open(a.json, "w"), indent=1)
    return 0 if (h1 and h2) else 1


if __name__ == "__main__":
    sys.exit(main())
