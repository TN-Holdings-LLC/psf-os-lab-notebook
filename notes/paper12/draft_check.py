"""Check that every decimal number in notes/paper12/draft.md stands in notes/paper12/numbers.md, in a row whose
"used in" column names the draft's section where the number is used (workplace Claude, 2026-11-30; sections
2026-12-01, home's instruction C-2; author The Architect). Integers (counts, dates, qubit indices) are not checked.

  - A number is a decimal token (0.33, +0.022, -0.004, 3.6e-15); DOIs and references such as "section 3.4" are not
    numbers. Rows are matched on whole tokens of their value or literal column (0.3 does not match 0.332).
  - The draft's section is its last heading "## N." or "### N.M" above the number ("# " title lines aside).
  - A row's "used in" is a comma-separated list of sections; "3.1-3.6" is a range; a top-level "3" covers 3.x.
  - Without --sections the old check (the number anywhere in numbers.md) is printed beside, for comparison.

  python notes/paper12/draft_check.py          (exit 1 if any decimal is missing; FAIL on 0 decimals found)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NUM = re.compile(r"(?<![\w.])[+\-−]?(\d+\.\d+(?:e-?\d+)?)(?!\.\d)")   # not a version such as 0.3.3
REF = re.compile(r"\b(?:section|sections|analysis|paper)\s+\d+(?:\.\d+)?(?:\s*(?:and|to|,)\s*\d+(?:\.\d+)?)*", re.I)


def draft_uses(text):
    """[(section, token)] for every decimal in the draft."""
    text = REF.sub("", re.sub(r"doi:\S+", "", text))
    sec, out = "0", []
    for line in text.splitlines():
        m = re.match(r"^#{2,3}\s+(\d+(?:\.\d+)?)\.?\s", line)
        if m:
            sec = m.group(1)
            continue
        if line.startswith("# "):
            continue
        out += [(sec, x) for x in NUM.findall(line)]
    return out


def table_rows(text):
    """[(id, used-in sections, tokens of value and literal)]."""
    rows = []
    for ln in text.replace("−", "-").splitlines():
        if not ln.startswith("| ") or ln.startswith("| id ") or ln.startswith("|---"):
            continue
        c = [x.strip() for x in re.split(r"(?<!\\)\|", ln)[1:-1]]
        if len(c) < 6:
            continue
        rows.append((c[0], sections(c[2]), set(NUM.findall(c[1])) | set(NUM.findall(c[5]))))
    return rows


def sections(used):
    out = set()
    for part in re.split(r",\s*", used):
        m = re.match(r"(\d+)\.(\d+)\s*-\s*(\d+)\.(\d+)$", part)
        if m and m.group(1) == m.group(3):
            out |= {f"{m.group(1)}.{i}" for i in range(int(m.group(2)), int(m.group(4)) + 1)}
        elif part:
            out.add(part)
    return out


def covers(secs, s):
    return s in secs or s.split(".")[0] in secs


def main():
    uses = draft_uses(open(os.path.join(HERE, "draft.md"), encoding="utf-8").read())
    rows = table_rows(open(os.path.join(HERE, "numbers.md"), encoding="utf-8").read())
    if not uses:
        sys.exit("FAIL: 0 decimals found in draft.md")
    missing = []
    for s, x in sorted(set(uses), key=lambda u: (u[0], u[1])):
        hit = [r[0] for r in rows if x in r[2] and covers(r[1], s)]
        if hit:
            print(f"ok       {s:4s} {x:10s} {', '.join(hit)}")
        else:
            other = [f"{r[0]} ({', '.join(sorted(r[1]))})" for r in rows if x in r[2]]
            missing.append((s, x))
            print(f"MISSING  {s:4s} {x:10s} " + (f"stands only in rows for other sections: {'; '.join(other)}"
                                                  if other else "in no row"))
    n = len(set(uses))
    print(f"draft_check: {n - len(missing)} ok, {len(missing)} missing (number and section)")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
