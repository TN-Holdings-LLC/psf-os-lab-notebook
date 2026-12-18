# Second hand (home VS), paper 13: render paper13.pdf pages for viewing, list non-ASCII characters, fonts, blocks near the right edge.
# Author: The Architect <love.os.architect@proton.me>
# Render paper13.pdf pages to PNG and list fonts / text for a garbled-character check.
import sys, fitz
src, out = sys.argv[1], sys.argv[2]
doc = fitz.open(src)
print("pages", doc.page_count)
bad = 0
for i, p in enumerate(doc):
    p.get_pixmap(dpi=110).save(f"{out}/p{i+1:02d}.png")
    t = p.get_text()
    odd = [c for c in t if ord(c) > 127 and c not in "αβγδεφψτμ⟨⟩∣−×≤≥±·…–—’‘“”⌊⌋†√∼≈→ﬁﬂﬀﬃ"]
    bad += len(odd)
    if odd: print("page", i+1, "non-ascii:", sorted(set(odd)))
    # text beyond the right margin: any word block whose x1 exceeds the page width minus a small margin
    W = p.rect.width
    over = [b for b in p.get_text("blocks") if b[2] > W - 20]
    if over: print("page", i+1, "blocks near/over the right edge:", [(round(b[2]), b[4][:40]) for b in over])
fonts = set()
for i in range(doc.page_count):
    for f in doc.get_page_fonts(i): fonts.add((f[3], f[1]))
print("fonts:", sorted(fonts))
print("non-ascii total", bad)
