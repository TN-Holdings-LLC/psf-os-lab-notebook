"""Skeleton for prereg/drafts-2026-12-22l/check_cost.md (workplace Claude, 2026-12-22, changed 2026-12-22m; author
The Architect).

For one job: each circuit is classed by its run record (psfos_role | psfos_job.kind | kind) through the role table
(notes/drafts_2026-12-22m/role_table.json); then the check circuits' share of circuits and of the charged usage
(allocated by circuits), and the seconds checking adds by the notebook's job formula (2.6 s + 0.000269 s x circuits x
shots: only the per-circuit-shot part); a separate readout job counted whole. Usage is read from the current field
(usage.value, resource units) and the old one (usage.qpu_charge_time_seconds, which IBM's migration guide says to
disregard), both written. Money: seconds x a list price per second, given as an argument (no price is stored here).
Tried on made-up files only (`fake`); never run on a record before the draft is declared.

  python notes/drafts_2026-12-22l/check_cost_skel.py fake
  python notes/drafts_2026-12-22l/check_cost_skel.py OUT_DIR [--readout PRE_OUT_DIR] [--price-per-second P]
     (OUT_DIR holds runs/ and job/)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "..", "drafts_2026-12-22m", "role_table.json")
PER_CIRCUIT_SHOT = 0.000269
FIXED = 2.6


def key_of(rec):
    return f"{rec.get('psfos_role')}|{(rec.get('psfos_job') or {}).get('kind')}|{rec.get('kind')}"


def usage(raw):
    u = ((raw or {}).get("metrics") or {}).get("usage") or {}
    return dict(resource_units=u.get("value"), unit=u.get("unit"), seconds_old_field=u.get("qpu_charge_time_seconds"))


def job_cost(man, recs, raw, table, readout_raw=None, price=None):
    names = [man["cells"][p["cell"]]["name"] for p in man["pubs"]]
    cls = {}
    for n in names:
        k = key_of(recs[n])
        if k not in table:
            raise ValueError(f"{n}: {k} is not in the role table (an owner's case)")
        cls[n] = table[k]
    n_total = len(names)
    n_user = sum(1 for n in names if cls[n] == "user circuit")
    n_check = sum(1 for n in names if cls[n] == "check")
    n_os = sum(1 for n in names if cls[n].startswith("OS work"))
    if n_user + n_check + n_os != n_total:
        raise ValueError("a job with user circuits holds circuits that are neither user, check nor OS work")
    shots = man["shots"]
    u = usage(raw)
    S = u["seconds_old_field"]
    added = PER_CIRCUIT_SHOT * n_check * shots
    ro = usage(readout_raw) if readout_raw else None
    per_job = added + ((ro or {}).get("seconds_old_field") or 0)
    return dict(n_total=n_total, n_user=n_user, n_check=n_check, n_os_work=n_os, shots=shots,
                os_work_seconds_formula=PER_CIRCUIT_SHOT * n_os * shots,
                check_per_user=(n_check / n_user) if n_user else None, check_of_total=n_check / n_total,
                usage=u, check_seconds_allocated=(S * n_check / n_total) if S is not None else None,
                check_ru_allocated=(u["resource_units"] * n_check / n_total) if u["resource_units"] is not None else None,
                formula_seconds=FIXED + PER_CIRCUIT_SHOT * n_total * shots, added_seconds_formula=added,
                readout_job_usage=ro, added_seconds_per_job=per_job,
                money_per_job=(per_job * price) if price is not None else "added_seconds_per_job x [price per second]")


def fake():
    """A made-up job: 3 user circuits, each with floor and mirror, one sentinel, one repair circuit; 4000 shots; 9 s and 0.15 RU charged;
    a readout job of 5 s and 0.08 RU. Never a result."""
    recs = {"sent": dict(psfos_role="sentinel", psfos_job=dict(kind="echo"), kind="psfos"),
            "rep": dict(psfos_role="user", psfos_job=dict(kind="repair2d"), kind="psfos")}
    for i in range(3):
        recs[f"u{i}"] = dict(psfos_role="user", psfos_job=dict(kind="user2d"), kind="psfos")
        recs[f"u{i}_floor"] = dict(psfos_role="floor", psfos_job=dict(kind="user2d_floor"), kind="psfos")
        recs[f"u{i}_mirror"] = dict(psfos_role="mirror", psfos_job=dict(kind="user2d_mirror"), kind="psfos")
    cells = [dict(cell=i, name=n) for i, n in enumerate(recs)]
    man = dict(cells=cells, pubs=[dict(cell=c["cell"], point=0) for c in cells], shots=4000)
    raw = dict(metrics=dict(usage=dict(qpu_charge_time_seconds=9, value=0.15, unit="resource_units")))
    pre = dict(metrics=dict(usage=dict(qpu_charge_time_seconds=5, value=0.08, unit="resource_units")))
    return man, recs, raw, pre


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    table = json.load(open(TABLE))["classes"]
    price = float(a[a.index("--price-per-second") + 1]) if "--price-per-second" in a else None
    if a[0] == "fake":
        man, recs, raw, pre = fake()
        print("MADE-UP JOB (never a result): 11 circuits (3 user, 3 floor, 3 mirror, 1 sentinel, 1 repair), 4000 shots, 9 s / "
              "0.15 RU charged; readout job 5 s / 0.08 RU; price USD 1.60 per second (IBM Pay-As-You-Go list, 2026-12-22)")
        print(json.dumps(job_cost(man, recs, raw, table, readout_raw=pre, price=1.60), indent=1))
        return 0
    out = a[0]
    man = json.load(open(os.path.join(out, "job", "manifest.json")))
    raw = json.load(open(os.path.join(out, "job", "raw_counts.json")))
    recs = {}
    for c in man["cells"]:
        recs[c["name"]] = json.load(open(os.path.join(out, "runs", c["name"] + ".json")))
    pre = json.load(open(os.path.join(a[a.index("--readout") + 1], "job", "raw_counts.json"))) if "--readout" in a else None
    print(json.dumps(job_cost(man, recs, raw, table, pre, price), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
