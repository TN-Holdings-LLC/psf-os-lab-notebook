"""Check that every decimal number in notes/paper12/draft.md stands in notes/paper12/numbers.md (its value or literal
columns; DOIs aside), so the text uses only numbers whose source is recorded and checked (workplace Claude, 2026-11-30; author
The Architect). Integers (counts, dates, qubit indices) are not checked here.

  python notes/paper12/draft_check.py          (exit 1 if any decimal is missing; FAIL on 0 decimals found)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NUM = re.compile(r"(?<![\w.])[+\-−]?(\d+\.\d+(?:e-?\d+)?)")


def main():
    draft = re.sub(r"doi:\S+", "", open(os.path.join(HERE, "draft.md"), encoding="utf-8").read())   # DOIs are not numbers
    table = open(os.path.join(HERE, "numbers.md"), encoding="utf-8").read().replace("−", "-")
    found = sorted(set(NUM.findall(draft)))
    if not found:
        sys.exit("FAIL: 0 decimals found in draft.md")
    missing = [x for x in found if x not in table]
    for x in found:
        print(("ok       " if x not in missing else "MISSING  ") + x)
    print(f"draft_check: {len(found) - len(missing)} ok, {len(missing)} missing")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
