r"""Check that every decimal number in notes/paper12/draft.md stands in notes/paper12/numbers.md, in a row whose
"used in" column names the draft's section where the number is used (workplace Claude, 2026-11-30; sections
2026-12-01, home's instruction C-2; author The Architect). Integers (counts, dates, qubit indices) are not checked.

  - A number is a decimal token (0.33, +0.022, -0.004, 3.6e-15); DOIs and references such as "section 3.4" are not
    numbers. Rows are matched on whole tokens of their value or literal column (0.3 does not match 0.332).
  - The draft's section is its last heading "## N." or "### N.M" above the number ("# " title lines aside).
  - A row's "used in" is a comma-separated list of sections; "3.1-3.6" is a range; a top-level "3" covers 3.x.
  - Without --sections the old check (the number anywhere in numbers.md) is printed beside, for comparison.

  python notes/paper12/draft_check.py          (exit 1 if any decimal is missing; FAIL on 0 decimals found)
  python notes/paper12/draft_check.py --file notes/paper12/paper12.tex
                                               (2026-12-02: the LaTeX text; sections from \section / \subsection in
                                               order; the abstract's numbers must stand in rows used in 3.1 to 3.4;
                                               comments, \cite, \label, \input, \includegraphics, URLs, DOIs and
                                               arXiv numbers are not numbers; the tables brought in by \input come from
                                               the records through figs/make_figs.py, with their sources in
                                               fig_data.csv, and are not read here)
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


def tex_uses(text):
    """[(section, token)] for every decimal in a LaTeX text (see the module docstring)."""
    text = re.sub(r"(?<!\\)%.*", "", text)   # a comment; an escaped \% is text
    text = re.sub(r"\\(cite|label|ref|input|includegraphics)(\[[^]]*\])?\{[^}]*\}", "", text)
    text = re.sub(r"doi:\S+|arXiv:\S+|https?://\S+|10\.5281/zenodo\.\d+", "", text)
    text = REF.sub("", text)
    if "\\begin{thebibliography}" in text:
        text = text.split("\\begin{thebibliography}")[0]
    out, sec, n, m = [], "0", 0, 0
    abstract = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.S)
    if abstract:
        out += [("abstract", x) for x in NUM.findall(abstract.group(1))]
        text = text.replace(abstract.group(0), "")
    text = text.split("\\begin{document}", 1)[-1]
    for line in text.splitlines():
        if re.match(r"\s*\\section\*", line):
            sec = "post"
        elif re.match(r"\s*\\section\{", line):
            n, m = n + 1, 0
            sec = str(n)
        elif re.match(r"\s*\\subsection\{", line):
            m += 1
            sec = f"{n}.{m}"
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
    if s == "abstract":                         # the abstract quotes only the numbers of 3.1 to 3.4
        return bool(secs & {"3.1", "3.2", "3.3", "3.4", "3.1-3.4"})
    return s in secs or s.split(".")[0] in secs


def main():
    path = sys.argv[sys.argv.index("--file") + 1] if "--file" in sys.argv else os.path.join(HERE, "draft.md")
    text = open(path, encoding="utf-8").read()
    uses = tex_uses(text) if path.endswith(".tex") else draft_uses(text)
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
