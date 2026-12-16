"""Delays inside control flow (prototype, not adopted; psf-os is not changed).

Workplace Claude, 2026-12-16; author The Architect. psf-os 0.4.1 looks at delays on the top level of a circuit only:
`psf_os.job.delays_to_dt`, `psf_os.job.delay_record` and `psf_os.cost._delay_dt` walk `circuit.data` and do not open
the blocks of an if_else (or any other control-flow operation). `psf_os.job.delay_grid_problems` opens if_else blocks
but checks delays already in dt only. So a delay inside a conditional block

  - is not rewritten in dt: qiskit's QPY keeps the number and drops the unit, so "1 us" reaches the job file as 1 dt;
  - is not held to the 100 us limit (DELAY_LIMIT_US) and is not priced in the time model.

This module does the same three things with every control-flow block opened, recursively:

  to_dt(circuits, dt)            every delay in a unit of time rewritten in dt, top level and inside every block
  delay_dt(circuit, branch=...)  the longest delay on one qubit, in dt, blocks included (rules below)
  grid_problems(circuits, timing) the device time-grid check, for delays inside every kind of block
  refusals(circuit)              what this module will not price: a while loop, a delay whose length is an expression

Rules for delay_dt (the owner's choice; both are given):
  branch="max"  a conditional block (if_else, switch) adds, per qubit, the longest of its branches: one branch runs
                per shot, so this is an upper bound of the time that qubit waits;
  branch="all"  every branch is added, the convention psf_os.cost uses for CZ inside conditional blocks.
  A for loop multiplies its body by the number of its indices. A box adds its body.
  A while loop has no known length: delay_dt refuses it (ValueError), as does a delay given by an expression.
"""
from __future__ import annotations

TIME_UNITS = {"s": 1.0, "ms": 1e-3, "us": 1e-6, "ns": 1e-9, "ps": 1e-12}   # as psf_os.job.TIME_UNITS
BRANCHING = ("if_else", "switch_case")


def _blocks(op):
    return [b for b in (getattr(op, "blocks", None) or ()) if b is not None]


def _is_number(d):
    import numbers
    return isinstance(d, numbers.Real)


def has_time_delay(c):
    """True when c holds a delay in a unit of time anywhere (top level or inside any block)."""
    for x in c.data:
        op = x.operation
        if op.name == "delay" and op.unit in TIME_UNITS:
            return True
        if any(has_time_delay(b) for b in _blocks(op)):
            return True
    return False


def _to_dt_one(c, dt, name):
    from qiskit.circuit import Delay
    n = c.copy_empty_like()
    for x in c.data:
        op = x.operation
        if op.name == "delay" and op.unit in TIME_UNITS:
            if not _is_number(op.duration):
                raise ValueError(f"{name}: a delay whose length is an expression ({op.duration}); write it in dt")
            k = float(op.duration) * TIME_UNITS[op.unit] / dt
            if abs(k - round(k)) > 1e-6:
                raise ValueError(f"{name}: a delay of {op.duration} {op.unit} is not a whole number of dt ({dt:g} s)")
            op = Delay(int(round(k)), unit="dt")
        elif _blocks(op):
            op = op.replace_blocks([None if b is None else _to_dt_one(b, dt, name) for b in op.blocks])
        n.append(op, x.qubits, x.clbits)
    return n


def to_dt(circuits, dt):
    """As psf_os.job.delays_to_dt, with every block opened. Circuits without a delay in a unit of time are returned as
    they are (the same objects); without a dt such a delay is refused."""
    out = []
    for c in circuits:
        if not has_time_delay(c):
            out.append(c)
            continue
        if not dt:
            raise ValueError(f"{c.name}: a delay in a unit of time but the device record has no dt")
        out.append(_to_dt_one(c, dt, c.name))
    return out


def refusals(c):
    """The reasons delay_dt cannot price c (empty list: it can)."""
    out = []

    def rec(cc):
        for x in cc.data:
            op = x.operation
            if op.name == "while_loop" and has_delay(op.blocks[0]):
                out.append("a while loop holding a delay (its number of turns is not known before the run)")
            if op.name == "delay" and not _is_number(op.duration):
                out.append(f"a delay whose length is an expression ({op.duration})")
            for b in _blocks(op):
                rec(b)
    rec(c)
    return out


def has_delay(c):
    return any(x.operation.name == "delay" or any(has_delay(b) for b in _blocks(x.operation)) for x in c.data)


def per_qubit_dt(c, branch="max"):
    """{qubit index of c: the delay that qubit holds, in dt}, every block opened by the rules of the module doc."""
    if branch not in ("max", "all"):
        raise ValueError("branch is 'max' or 'all'")
    tot = {}
    for x in c.data:
        op = x.operation
        qs = [c.find_bit(q).index for q in x.qubits]
        if op.name == "delay":
            if op.unit != "dt":
                raise ValueError(f"{c.name}: a delay in {op.unit}, not in dt (to_dt first)")
            if not _is_number(op.duration):
                raise ValueError(f"{c.name}: a delay whose length is an expression ({op.duration})")
            tot[qs[0]] = tot.get(qs[0], 0) + int(op.duration)
            continue
        bl = _blocks(op)
        if not bl:
            continue
        if op.name == "while_loop":
            if has_delay(op.blocks[0]):
                raise ValueError(f"{c.name}: a while loop holding a delay (its number of turns is not known)")
            continue
        subs = [{qs[j]: v for j, v in per_qubit_dt(b, branch).items()} for b in bl]
        if op.name == "for_loop":
            turns = len(op.params[0])
            add = {q: v * turns for q, v in subs[0].items()}
        elif op.name in BRANCHING and branch == "max":
            add = {}
            for s in subs:
                for q, v in s.items():
                    add[q] = max(add.get(q, 0), v)
        else:                                   # branch == "all", or a box (one body)
            add = {}
            for s in subs:
                for q, v in s.items():
                    add[q] = add.get(q, 0) + v
        for q, v in add.items():
            tot[q] = tot.get(q, 0) + v
    return tot


def delay_dt(c, branch="max"):
    """The circuit's delay in dt: the longest sum over one qubit, blocks included (0 without a delay)."""
    return max(per_qubit_dt(c, branch).values(), default=0)


def delay_record(circuits, dt, branch="max"):
    """As psf_os.job.delay_record (per circuit holding a delay: dt and microseconds; None when no circuit holds one),
    with blocks opened. A circuit whose delays are all on the top level gets the same entry as psf-os gives it."""
    per = []
    for k, c in enumerate(circuits):
        if not has_delay(c):
            continue
        m = delay_dt(c, branch)
        per.append(dict(pub=k, dt=m, us=round(m * dt * 1e6, 6) if dt else None))
    return per or None


def grid_problems(circuits, timing):
    """As psf_os.job.delay_grid_problems, opening every kind of block (psf-os opens if_else only)."""
    con = (timing or {}).get("constraints") or {}
    if not con:
        return []
    g = int(con.get("granularity") or 1)
    a = int(con.get("pulse_alignment") or 1)
    m = int(con.get("min_length") or 0)
    bad = []

    def rec(c, k):
        for x in c.data:
            op = x.operation
            for b in _blocks(op):
                rec(b, k)
            if op.name == "delay" and op.unit == "dt" and _is_number(op.duration):
                d = int(op.duration)
                if d % g or d % a or (0 < d < m):
                    bad.append(dict(pub=k, dt=d))
    for k, c in enumerate(circuits):
        rec(c, k)
    return bad


def limit_problems(circuits, dt, limit_us=100.0, branch="max"):
    """The circuits whose delay (blocks included) is over limit_us, as psf_os.job.assemble's refusal reads them."""
    rec = delay_record(circuits, dt, branch) or []
    return [d for d in rec if d["us"] is not None and d["us"] > limit_us]
