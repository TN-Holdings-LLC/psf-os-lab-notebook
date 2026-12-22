"""Skeleton for prereg/drafts-2026-12-22l/check_cost.md (workplace Claude, 2026-12-22; author The Architect).

For one job: the check circuits' share of circuits and of charged seconds (allocated by circuits), and the seconds
checking adds by the notebook's job formula (2.6 s + 0.000269 s x circuits x shots: only the per-circuit-shot part);
a separate readout job counted whole. Roles come from the manifest's "roles" or from a given table. Tried on made-up
files only (`fake`); never run on a record before the draft is declared.

  python notes/drafts_2026-12-22l/check_cost_skel.py fake
  python notes/drafts_2026-12-22l/check_cost_skel.py JOB_DIR [--readout PRE_JOB_DIR] [--roles ROLES.json]
"""
import json
import os
import sys

PER_CIRCUIT_SHOT = 0.000269
FIXED = 2.6


def charged(raw):
    return ((raw.get("metrics") or {}).get("usage") or {}).get("qpu_charge_time_seconds")


def job_cost(man, raw, roles=None, readout_raw=None):
    roles = roles or man.get("roles") or {}
    names = [man["cells"][p["cell"]]["name"] for p in man["pubs"]]
    unknown = sorted({n for n in names if n not in roles})
    if unknown:
        raise ValueError(f"no role for {unknown[:4]}: write them in the role table first")
    n_total = len(names)
    n_user = sum(1 for n in names if roles[n] == "user")
    n_check = n_total - n_user
    shots = man["shots"]
    S = charged(raw)
    out = dict(n_total=n_total, n_user=n_user, n_check=n_check, shots=shots,
               check_per_user=(n_check / n_user) if n_user else None, check_of_total=n_check / n_total,
               charged_seconds=S,
               check_seconds_allocated=(S * n_check / n_total) if S is not None else None,
               formula_seconds=FIXED + PER_CIRCUIT_SHOT * n_total * shots,
               added_seconds_formula=PER_CIRCUIT_SHOT * n_check * shots)
    ro = charged(readout_raw) if readout_raw else None
    out["readout_job_seconds"] = ro
    out["added_seconds_per_job"] = out["added_seconds_formula"] + (ro or 0)
    out["money"] = "added_seconds_per_job x [UNIT PRICE, blank]"
    return out


def fake():
    """A made-up job: 3 user circuits, each with floor and mirror, one sentinel; 4000 shots; 9 s charged; a readout
    job of 5 s. Never a result."""
    roles = {"sent": "sentinel"}
    cells = [dict(cell=0, name="sent")]
    for i in range(3):
        for suf, role in (("", "user"), ("_floor", "floor"), ("_mirror", "mirror")):
            roles[f"u{i}{suf}"] = role
            cells.append(dict(cell=len(cells), name=f"u{i}{suf}"))
    man = dict(cells=cells, pubs=[dict(cell=c["cell"], point=0) for c in cells], shots=4000, roles=roles)
    raw = dict(metrics=dict(usage=dict(qpu_charge_time_seconds=9)))
    pre = dict(metrics=dict(usage=dict(qpu_charge_time_seconds=5)))
    return man, raw, pre


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    if a[0] == "fake":
        man, raw, pre = fake()
        print("MADE-UP JOB (never a result): 10 circuits (3 user, 3 floor, 3 mirror, 1 sentinel), 4000 shots, 9 s "
              "charged; readout job 5 s")
        print(json.dumps(job_cost(man, raw, readout_raw=pre), indent=1))
        return 0
    job = a[0]
    man = json.load(open(os.path.join(job, "manifest.json")))
    raw = json.load(open(os.path.join(job, "raw_counts.json")))
    roles = json.load(open(a[a.index("--roles") + 1])) if "--roles" in a else None
    pre = json.load(open(os.path.join(a[a.index("--readout") + 1], "raw_counts.json"))) if "--readout" in a else None
    print(json.dumps(job_cost(man, raw, roles, pre), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
