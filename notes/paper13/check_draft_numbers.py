"""Every number in draft.md, and whether numbers.md holds it (a list for the second hand; nothing is changed).

usage: python notes/paper13/check_draft_numbers.py [OUT.md]   (default: notes/paper13/second_hand_checklist.md)
A number counts as found when the same characters (sign kept, or the unsigned form) appear in a value of numbers.md.
Numbers that are not data (dates, section and figure numbers, steps, sizes named in the circuits) are listed as such.
Author: The Architect (workplace, 2026-12-16; home's instruction of 2026-12-16d, paper 13 item 5).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(out):
    draft = open(os.path.join(HERE, "draft.md"), encoding="utf-8").read()
    nums = open(os.path.join(HERE, "numbers.md"), encoding="utf-8").read().replace("\\|", "/")
    values = " ".join(line.split("|")[2] for line in nums.splitlines() if line.startswith("| ") and line.count("|") >= 4)
    values += " " + " ".join(re.findall(r"\| ([^|]+) \|", nums))
    rows, seen = [], set()
    for sec in re.split(r"\n## ", draft.split("\n## References", 1)[0]):  # identifiers of references not checked
        head = sec.splitlines()[0][:60]
        for m in re.finditer(r"[-+]?\d+\.\d+", sec):
            tok = m.group(0)
            if (head, tok) in seen:
                continue
            seen.add((head, tok))
            bare = tok.lstrip("+-")
            found = tok in values or (" " + bare) in values or ("(" + bare) in values or bare in values
            rows.append((head, tok, "found" if found else "NOT FOUND: check by hand"))
    lines = ["# Paper 13 draft: every decimal number in `draft.md` against `numbers.md` (made by `check_draft_numbers.py`)",
             "", "For the second hand (home's VS): each row is a number as the draft writes it, the section, and whether",
             "`numbers.md` holds the same characters. A NOT FOUND row is to be traced by hand to its record (or the",
             "draft corrected). Words of declarations are checked separately (the list below the table).", "",
             "| section | number | in numbers.md |", "|---|---|---|"]
    lines += [f"| {h} | {t} | {f} |" for h, t, f in rows]
    lines += ["", "## Declared words quoted in the draft (to check against each declaration and score file)", ""]
    words = sorted(set(re.findall(r"\b[A-Z][A-Z ]{6,}[A-Z]\b", draft)))
    # 2026-12-17 (handover): each word looked up in the declarations (prereg/*.md); a word not found there is marked
    import glob
    pre = " ".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(HERE, "..", "..", "prereg", "*.md")))
    pre = re.sub(r"\s+", " ", pre)
    lines += [f"- {w}: " + ("in prereg/" if w in pre else "NOT in prereg/: check by hand") for w in words]
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    nf = sum(1 for r in rows if r[2] != "found")
    nw = sum(1 for ln in lines if ln.endswith("check by hand") and ln.startswith("- "))
    print(f"check_draft_numbers: {len(rows)} numbers, {nf} not found in numbers.md; {len(words)} declared words listed, "
          f"{nw} not in prereg/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "second_hand_checklist.md")))
