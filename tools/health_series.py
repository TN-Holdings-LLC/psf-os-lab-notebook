"""Health series of ibm_fez's qubits over the declared nights (workplace Claude, 2026-12-04; author The Architect).

Home's instruction 2026-12-04i, E-1 of the plan's "Hints from history". Read only: it reads the nights' records and
writes a table; it is no part of any verdict and it reads no calibration number (only values from the project's own
circuits: the |0> mirror and, where readout circuits were sent, the readout ruler e_q).

Per night the per-qubit rows come from tools/qubits_across.py (read only): the night's qubits.csv as written (the
fourth night on), or the same columns rebuilt from its raw counts (2026-11-24, 2026-11-25). For the DD night
(results/dd-night-2026-12-03b) the no-DD arm's qubits.csv is used (dd/arms/nodd).

For every physical qubit seen at t = 4 (the |0> mirror of each of the arms A0, A1, A2):
  - per night: the lowest and the mean |0> mirror over the arms, how many arms are below tau (0.3, the declared
    nights' tau), and the lowest e_q where one was measured;
  - over the nights: in how many nights it was seen and low (any arm below tau), the longest run of consecutive low
    nights (consecutive among the nights it was seen), how many low runs ended with a night at or above tau (came
    back), and for each low run whether it came back within 7 days of its first low night.

psf-os's rule "a dead path expires after 7 days" is about paths of the scan, not single qubits; the 7-day column is
the closest reading of that rule on these records, not the rule itself.

  python tools/health_series.py OUT_DIR [--tau 0.3]
"""
import argparse
import csv
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qubits_across as QA  # noqa: E402  (read only)

NB = os.path.abspath(os.path.join(HERE, ".."))
# (label, folder handed to qubits_across, date)
NIGHTS = [
    ("ohm-ruler-night-2026-11-24", "results/ohm-ruler-night-2026-11-24", "2026-11-24"),
    ("ohm-ruler3-night-2026-11-25", "results/ohm-ruler3-night-2026-11-25", "2026-11-25"),
    ("ohm-ruler4-night-2026-11-26", "results/ohm-ruler4-night-2026-11-26", "2026-11-26"),
    ("ohm-ruler6-night-2026-12-01", "results/ohm-ruler6-night-2026-12-01", "2026-12-01"),
    ("dd-night-2026-12-03b (no-DD arm)", "results/dd-night-2026-12-03b/dd/arms/nodd", "2026-12-03"),
]


def r3(x):
    return "" if x is None else f"{x:.3f}"


def rows_of(folder):
    path = os.path.join(NB, folder)
    return QA.from_csv(path) if os.path.exists(os.path.join(path, "qubits.csv")) else QA.from_record(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--tau", type=float, default=0.3)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    per_night = {}           # (night, physical) -> dict
    sources, drows = {}, {}
    for label, folder, date in NIGHTS:
        rows = rows_of(folder)
        if not rows:
            raise SystemExit(f"STOP: no per-qubit rows for {label} ({folder})")
        devs = {r["device"] for r in rows if r.get("device")}
        if devs and devs != {"ibm_fez"}:
            raise SystemExit(f"STOP: {label} is not an ibm_fez night ({devs})")
        sources[label] = sorted({r["source"] for r in rows})
        drows[label] = sorted({str(r.get("copy_drow", "")) for r in rows})
        for r in rows:
            if r["t"] != 4 or r["mirror_z"] is None:
                continue
            d = per_night.setdefault((label, r["physical"]), dict(date=date, mirrors=[], e=[]))
            d["mirrors"].append(r["mirror_z"])
            if r["e_q"] is not None:
                d["e"].append(r["e_q"])
    labels = [n[0] for n in NIGHTS]
    phys = sorted({p for _, p in per_night})
    with open(os.path.join(a.out, "series.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["physical", "night", "date", "arms", "lowest_mirror", "mean_mirror", "arms_below_tau", "lowest_e_q"])
        for p in phys:
            for lb in labels:
                d = per_night.get((lb, p))
                if not d:
                    continue
                m = d["mirrors"]
                w.writerow([p, lb, d["date"], len(m), r3(min(m)), r3(sum(m) / len(m)),
                            sum(1 for x in m if x < a.tau), r3(min(d["e"])) if d["e"] else ""])
    summary = []
    for p in phys:
        seen = [(lb, per_night[(lb, p)]) for lb in labels if (lb, p) in per_night]
        low = [min(d["mirrors"]) < a.tau for _, d in seen]
        runs, cur = [], None
        for k, ((lb, d), lo) in enumerate(zip(seen, low)):
            if lo and cur is None:
                cur = dict(start=k)
            if not lo and cur is not None:
                cur["end"] = k
                runs.append(cur)
                cur = None
        if cur is not None:
            cur["end"] = None
            runs.append(cur)
        came_back = [r for r in runs if r["end"] is not None]
        within7 = 0
        for r in came_back:
            d0 = dt.date.fromisoformat(seen[r["start"]][1]["date"])
            d1 = dt.date.fromisoformat(seen[r["end"]][1]["date"])
            within7 += (d1 - d0).days <= 7
        longest = max(((r["end"] if r["end"] is not None else len(seen)) - r["start"] for r in runs), default=0)
        summary.append(dict(physical=p, nights_seen=len(seen), nights_low=sum(low), longest_low_run=longest,
                            low_runs=len(runs), came_back=len(came_back), came_back_within_7_days=within7,
                            still_low_at_last_night=bool(low and low[-1]),
                            lowest_by_night=" ".join(r3(min(d["mirrors"])) for _, d in seen)))
    cols = list(summary[0])
    with open(os.path.join(a.out, "runs.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for s in summary:
            w.writerow(s)
    with open(os.path.join(a.out, "inputs.txt"), "w", encoding="utf-8", newline="\n") as f:
        for lb, folder, date in NIGHTS:
            f.write(f"{lb}\t{folder}\t{date}\tcopy_drow {','.join(drows[lb])}\t{'; '.join(sources[lb])}\n")
    always = [s["physical"] for s in summary if s["nights_low"] == s["nights_seen"]]
    once = [s["physical"] for s in summary if s["nights_low"] == 1]
    never = [s["physical"] for s in summary if s["nights_low"] == 0]
    print(f"health_series: {len(phys)} physical qubits at t = 4 over {len(labels)} nights; low on every night seen: "
          f"{always}; low on one night only: {once}; never low: {len(never)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
