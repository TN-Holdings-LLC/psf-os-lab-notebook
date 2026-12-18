# Fix check (home VS), paper 13: is any number split from its unit "s" across a line end, in each PDF?
# Also: on which page of the new PDF each figure 2, 5, 6, 7, 9 and the references sit.
# Author: The Architect <love.os.architect@proton.me>
import re, sys
import fitz
for path in sys.argv[1:]:
    doc = fitz.open(path)
    hits = []
    for i, p in enumerate(doc):
        lines = [l for l in p.get_text().splitlines() if l.strip()]
        for a, b in zip(lines, lines[1:]):
            if re.search(r"\d$", a.rstrip()) and re.match(r"s([,.;:)]|$| (?!=))", b.lstrip()):
                hits.append((i + 1, a[-30:], b[:20]))
    print(path, "number | line end | s:", hits if hits else "none")
    for i, p in enumerate(doc):
        t = p.get_text()
        found = [k for k in ("Figure 2:", "Figure 5:", "Figure 6:", "Figure 7:", "Figure 9:", "References") if k in t]
        if found: print("   page", i + 1, found)
