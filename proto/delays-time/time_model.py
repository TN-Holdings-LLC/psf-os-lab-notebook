"""One time model in one place (prototype, not adopted; psf-os is not changed).

Workplace Claude, 2026-12-16; author The Architect. psf-os 0.4.1 holds two formulas for the seconds a job takes:

  "model"    psf_os.job.qpu_seconds       3 + 0.036 x circuits + 0.00027 x circuits x shots  (+ shots x delays)
             used by assemble (the refusal of an over-long job) and recorded as qpu_seconds_model
  "formula"  psf_os.cost.seconds_formula  2.6 + 2.69e-4 x circuits x shots                  (+ shots x delays)
             used by `psf-os cost` only

For the same job they differ (the 12-16 wall drafts: 9.1 s and 9.7 s). This module holds both rows in one table and
one function, so that a later psf-os keeps one source and the owner chooses which row is the rule (DEFAULT below is a
placeholder, not a choice). `delay_seconds` is the sum over the job's circuits of each circuit's delay in seconds, as in
both psf-os functions; delays_cf.delay_record gives it with control-flow blocks opened.
"""
from __future__ import annotations

TABLE = {
    #           per job  per circuit  per circuit x shot   (seconds)
    "model":   (3.0,     0.036,       0.00027),
    "formula": (2.6,     0.0,         2.69e-4),
}
DEFAULT = None   # [OWNER] "model" or "formula"; None makes every call name its row


def seconds(n_circuits, shots, delay_seconds=0.0, row=None):
    """The seconds of one job by one row of TABLE, plus shots x delay_seconds."""
    row = row or DEFAULT
    if row not in TABLE:
        raise ValueError(f"row is one of {sorted(TABLE)} (DEFAULT is not chosen yet)")
    job, circ, shot = TABLE[row]
    return job + circ * n_circuits + shot * n_circuits * shots + shots * delay_seconds


def both(n_circuits, shots, delay_seconds=0.0):
    """Both rows side by side, as one would print them while the choice is open."""
    return {r: seconds(n_circuits, shots, delay_seconds, r) for r in TABLE}
