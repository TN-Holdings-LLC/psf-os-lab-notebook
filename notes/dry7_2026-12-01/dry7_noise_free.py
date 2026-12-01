"""The seventh night's job without noise, 20 shot seeds: how often each ruler's word is DIFFERS, and how many (cell,
ruler) two such runs set beyond the shot error (workplace Claude, 2026-12-01; home's instruction A; author The
Architect). A beside record: no verdict, no change to any design.

Input: RUNS/s<seed>/ (build5 of the 11-30 ibm_kingston record, sampled by notes/ohm_ruler3_2026-11-25/dry3.py with
--seed <seed> and no noise, then score5 --tau 0.3). Every run's raw counts differ only by the shot seed.
  1. per ruler and t: the share of the cells (3 arms x 20 seeds) whose word is DIFFERS, by the t quantile and by 2 SE;
     NOT READ counted apart;
  2. the runs in disjoint pairs (s1 with s2, s3 with s4, ...): tools/ruler_nights_side.py's summary and counts_line
     (analysis D's chi2, the eight basic rulers only) per pair, as if each pair were two nights; and, beside, over all
     190 pairs of the 20 runs (not independent of each other).

  python notes/dry7_2026-12-01/dry7_noise_free.py RUNS NOTEBOOK_ROOT [--json OUT]   (RUNS: run20.sh's OUT/runs;
  NOTEBOOK_ROOT: a notebook whose tools/ruler_nights_side.py has COUNTED_RULERS, side-summary-2026-12-01 or later)
"""
import itertools
import json
import os
import statistics
import sys


def main():
    runs, root = sys.argv[1], sys.argv[2]
    sys.path.insert(0, os.path.join(root, "tools"))
    view = os.path.join(runs, "_view")          # the side tool reads NIGHT/<folder>/scores3.json, as a results/ record
    for d in os.listdir(runs):
        if d.startswith("s") and os.path.exists(os.path.join(runs, d, "done")):
            os.makedirs(os.path.join(view, d), exist_ok=True)
            link = os.path.join(view, d, "or7")
            if not os.path.lexists(link):
                os.symlink(os.path.join(os.path.abspath(runs), d), link)
    import ruler_nights_side as RNS
    seeds = sorted(int(d[1:]) for d in os.listdir(runs) if d.startswith("s") and os.path.exists(os.path.join(runs, d, "done")))
    words = {}
    for s in seeds:
        night = RNS.read_night(os.path.join(view, f"s{s}"))
        for r in night["rulers"]:
            k = (r["ruler"], r["t"])
            w = words.setdefault(k, dict(cells=0, differs_t=0, differs_2se=0, not_read=0))
            w["cells"] += 1
            if r["word_t"] == "NOT READ" or r["d"] is None:
                w["not_read"] += 1
            w["differs_t"] += r["word_t"] == "DIFFERS"
            w["differs_2se"] += r["word_2se"] == "DIFFERS"
    out = dict(seeds=seeds, words={f"{k[0]} t{k[1]}": v for k, v in sorted(words.items())})

    def pair(a, b):
        g = RNS.summary([RNS.read_night(os.path.join(view, f"s{a}")), RNS.read_night(os.path.join(view, f"s{b}"))])
        assert len(g) == 1, "the two runs did not pair"
        c = RNS.counts_line(g[0]["rows"])
        cells = {r["cell"] for r in g[0]["rows"] if r["ruler"] in RNS.COUNTED_RULERS and r["p"] is not None and r["p"] < RNS.LEVEL}
        c["cells_beyond"] = len(cells)      # distinct cells with any counted ruler beyond (rulers share W's shot noise)
        return c

    disjoint = [(seeds[i], seeds[i + 1]) for i in range(0, len(seeds) - 1, 2)]
    out["disjoint_pairs"] = [dict(pair=p, **pair(*p)) for p in disjoint]
    allp = [pair(a, b) for a, b in itertools.combinations(seeds, 2)]
    bs = [c["beyond"] for c in allp]
    out["all_pairs"] = dict(pairs=len(allp), rows=allp[0]["rows"] if allp else None, beyond_mean=statistics.mean(bs),
                            beyond_min=min(bs), beyond_max=max(bs),
                            beyond_hist={str(v): bs.count(v) for v in sorted(set(bs))},
                            cells_beyond_mean=statistics.mean(c["cells_beyond"] for c in allp),
                            cells_beyond_hist={str(v): [c["cells_beyond"] for c in allp].count(v)
                                               for v in sorted({c["cells_beyond"] for c in allp})},
                            median_ratio_median=statistics.median(c["median_ratio"] for c in allp))
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
    print(f"seeds: {len(seeds)}")
    print("ruler t: cells, DIFFERS (t quantile), DIFFERS (2 SE), NOT READ")
    for k, v in out["words"].items():
        print(f"  {k:10s} {v['cells']:3d}  {v['differs_t']:3d} ({100 * v['differs_t'] / v['cells']:.0f} %)  "
              f"{v['differs_2se']:3d} ({100 * v['differs_2se'] / v['cells']:.0f} %)  {v['not_read']}")
    print("disjoint pairs (as two nights): (cell, ruler) beyond the shot error at p < 0.05, of rows; median ratio")
    for p in out["disjoint_pairs"]:
        print(f"  s{p['pair'][0]} with s{p['pair'][1]}: {p['beyond']} of {p['rows']} (in {p['cells_beyond']} of 9 cells); "
              f"{p['median_ratio']:.2f}")
    a = out["all_pairs"]
    print(f"all {a['pairs']} pairs (not independent): beyond mean {a['beyond_mean']:.2f}, min {a['beyond_min']}, "
          f"max {a['beyond_max']}; histogram {a['beyond_hist']}; cells beyond: mean {a['cells_beyond_mean']:.2f}, "
          f"histogram {a['cells_beyond_hist']}; median of the median ratios {a['median_ratio_median']:.2f}")


if __name__ == "__main__":
    main()
