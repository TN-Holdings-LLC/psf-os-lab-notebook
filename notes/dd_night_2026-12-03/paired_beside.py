#!/usr/bin/env python3
"""Paired reading of the DD night (beside values only; the declared reading stays the quadrature one).

Author: The Architect. Home Claude, 2026-12-03 (the owner's "進めて" on the home VS's point 1).

The two arms of results/dd-night-2026-12-03b run the same circuits, interleaved in one job, so a ruler's per-pair
values w_k - W_exact,k can be differenced pair by pair: diff_k = d_dd,k - d_nodd,k. The paired SE is the scatter of
diff_k over the K pairs, with each arm's extra shot-noise term (the mirrors' and readout's) added in quadrature. The
tools are not changed: score5 of each arm is run again in this process on a temporary copy, with
ohm_ruler_night3.mirror_ruler and ohm_ruler_night5._ruler wrapped so that each call's per-pair array is kept.

  PYTHONPATH=<psf-os 0.3.3>:<notebook> python notes/dd_night_2026-12-03/paired_beside.py RECORD OUT.json
"""
import argparse
import inspect
import json
import math
import os
import shutil
import sys
import tempfile

import numpy as np

NB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(NB, "gpu"))
import ohm_ruler_night2 as ORN2  # noqa: E402
import ohm_ruler_night3 as ORN3  # noqa: E402
import ohm_ruler_night5 as ORN5  # noqa: E402

KEEP = {}          # (cell, ruler) -> (per-pair d array, extra variance)
_orig_mirror = ORN3.mirror_ruler
_orig_ruler = ORN5._ruler


def _cell_of(f):
    loc = f.f_locals
    return f"{loc['arm']}_t{loc['t']}_L"


def mirror_ruler(Od_w, const, w_ex, m, m_se, K):
    out = _orig_mirror(Od_w, const, w_ex, m, m_se, K)
    f = inspect.currentframe().f_back
    if f.f_code.co_name != "cmd_score3":          # score5's own (b') call is not one of score3's rulers
        return out
    cell = _cell_of(f)
    key = f.f_locals.get("key")
    if m > 0:
        d = (-(Od_w / math.sqrt(m)) / 2 + const) - w_ex
        dwdm = float(np.mean(Od_w) / (4 * m ** 1.5))
        KEEP[(cell, key)] = (np.array(d, dtype=float), (dwdm * m_se) ** 2)
    KEEP[(cell, "raw_W_excess")] = (np.array(f.f_locals["d_raw"], dtype=float), 0.0)
    return out


def _ruler(w_k, w_ex, K, extra_var=0.0):
    out = _orig_ruler(w_k, w_ex, K, extra_var)
    f = inspect.currentframe().f_back
    src = inspect.getframeinfo(f).code_context[0]
    name = "de" if 'cell["de"]' in src else "e" if 'cell["e"]' in src else None
    if name:
        KEEP[(_cell_of(f), name)] = (np.array(w_k - w_ex, dtype=float), float(extra_var))
    return out


def run_arm(arm_dir, answers, tau):
    KEEP.clear()
    tmp = tempfile.mkdtemp(prefix="paired_")
    dst = os.path.join(tmp, "arm")
    shutil.copytree(arm_dir, dst)
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        ORN5.cmd_score5(argparse.Namespace(out=dst, answers=answers, tau=tau))
    got = dict(KEEP)
    s3 = json.load(open(os.path.join(dst, "scores3.json")))
    s5 = json.load(open(os.path.join(dst, "scores5.json")))
    shutil.rmtree(tmp)
    return got, s3, s5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("record")
    ap.add_argument("out")
    ap.add_argument("--tau", type=float, default=0.3)
    a = ap.parse_args()
    ORN3.mirror_ruler = mirror_ruler
    ORN5._ruler = _ruler
    answers = os.path.join(a.record, "base_answers")
    arms = {}
    for arm in ("nodd", "dd"):
        got, s3, s5 = run_arm(os.path.join(a.record, "dd", "arms", arm), answers, a.tau)
        # the kept arrays must give the recorded means
        rec3 = json.load(open(os.path.join(a.record, "dd", "arms", arm, "scores3.json")))
        rec5 = json.load(open(os.path.join(a.record, "dd", "arms", arm, "scores5.json")))
        for (cell, r), (d, _) in got.items():
            ref = (rec3["cells"][cell]["W_excess"] if r == "raw_W_excess" else
                   rec5["cells"][cell][r]["d"] if r in ("de", "e") else rec3["cells"][cell]["rulers"][r]["d"])
            assert abs(float(d.mean()) - ref) < 1e-12, (arm, cell, r, float(d.mean()), ref)
        arms[arm] = got
    rows = []
    for key in sorted(set(arms["nodd"]) & set(arms["dd"])):
        (d0, v0), (d1, v1) = arms["nodd"][key], arms["dd"][key]
        if len(d0) != len(d1):
            continue
        K = len(d0)
        diff = d1 - d0
        se_p = math.sqrt(float(np.var(diff, ddof=1)) / K + v0 + v1)
        se_q = math.sqrt(float(np.var(d0, ddof=1)) / K + v0 + float(np.var(d1, ddof=1)) / K + v1)
        corr = float(np.corrcoef(d0, d1)[0, 1]) if np.std(d0) > 0 and np.std(d1) > 0 else None
        rows.append(dict(cell=key[0], ruler=key[1], K=K, diff=float(diff.mean()), se_paired=se_p, se_quadrature=se_q,
                         ratio=se_p / se_q if se_q > 0 else None, pair_corr=corr,
                         diff_over_se_paired=float(diff.mean()) / se_p if se_p > 0 else None))
    pooled = {}
    for r in ("d", "de", "raw_W_excess"):
        sel = [x for x in rows if x["ruler"] == r and "_t3_" in x["cell"]]
        if len(sel) == 3:
            m = sum(x["diff"] for x in sel) / 3
            se = math.sqrt(sum(x["se_paired"] ** 2 for x in sel)) / 3
            seq = math.sqrt(sum(x["se_quadrature"] ** 2 for x in sel)) / 3
            pooled[r] = dict(diff=m, se_paired=se, se_quadrature=seq, diff_over_se_paired=m / se)
    json.dump(dict(note="beside values, never a word: the declared reading of the DD night is the quadrature one",
                   rows=rows, dq1_pooled_t3=pooled), open(a.out, "w"), indent=1)
    print("DQ1 at t = 3, pooled over A0, A1, A2 (paired beside quadrature):")
    for r, p in pooled.items():
        print(f"  {r:13s} diff {p['diff']:+.4f}  SE paired {p['se_paired']:.4f}  quadrature {p['se_quadrature']:.4f}"
              f"  diff/SE paired {p['diff_over_se_paired']:+.2f}")
    big = [x for x in rows if x["diff_over_se_paired"] is not None and abs(x["diff_over_se_paired"]) > 2]
    print(f"rows {len(rows)}; |diff / paired SE| above 2: {len(big)}")
    for x in big:
        print(f"  {x['cell']} {x['ruler']}: {x['diff']:+.4f} (paired {x['se_paired']:.4f}, quadrature "
              f"{x['se_quadrature']:.4f}) {x['diff_over_se_paired']:+.2f}")
    rat = [x["ratio"] for x in rows if x["ratio"]]
    print(f"paired SE / quadrature SE: median {np.median(rat):.2f}, range {min(rat):.2f} to {max(rat):.2f}")


if __name__ == "__main__":
    main()
