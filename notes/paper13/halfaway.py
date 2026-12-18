"""The paper's rounding (numbers.md, 2026-12-17): an exact decimal half is rounded away from zero.

A float read from a record is wrapped in HalfAway, whose fixed-point format ('.Nf', '+.Nf') first takes the float
to 12 significant digits (so -0.034749999999999996, the binary form of -0.03475, is read as -0.03475) and then
rounds that decimal half away from zero, instead of Python's rounding of the binary value. Other formats
fall back to float's own. Added 2026-12-18 at home after the second hand found 15 cells written by Python's rounding.
"""
import re
from decimal import Decimal, ROUND_HALF_UP

_FIXED = re.compile(r"^(\+?)\.(\d+)f$")


class HalfAway(float):
    def __format__(self, spec):
        m = _FIXED.match(spec)
        if not m:
            return float.__format__(self, spec)
        q = Decimal(f"{float(self):.12g}").quantize(Decimal(1).scaleb(-int(m.group(2))), rounding=ROUND_HALF_UP)
        if q == 0:
            return float.__format__(self, spec)
        s = f"{q:f}"
        if m.group(1) and not s.startswith("-"):
            s = "+" + s
        return s


def parse_float(s):
    return HalfAway(s)
