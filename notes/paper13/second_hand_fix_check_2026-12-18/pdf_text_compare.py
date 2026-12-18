# Fix check (home VS), paper 13: compare the text of the old PDF (12 pages) and the fixed one (11 pages).
# Text from PyMuPDF (pdftotext is not installed at home); page-number lines dropped; all whitespace removed;
# the two character strings are compared and every difference is printed with context.
# Also renders the new PDF's pages to PNG for viewing, and lists non-ASCII characters and blocks near the edge.
# Author: The Architect <love.os.architect@proton.me>
import difflib, re, sys
import fitz

old_p, new_p, png_dir, out_txt = sys.argv[1:5]


def text(path):
    doc = fitz.open(path)
    pages = []
    for p in doc:
        lines = [ln for ln in p.get_text().splitlines() if not re.fullmatch(r"\s*\d{1,2}\s*", ln)]
        pages.append("\n".join(lines))
    return doc, re.sub(r"\s+", "", "".join(pages))


L = []
d_old, a = text(old_p)
d_new, b = text(new_p)
L.append(f"pages: old {d_old.page_count}, new {d_new.page_count}")
L.append(f"characters without whitespace: old {len(a)}, new {len(b)}")
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
n = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        continue
    n += 1
    L.append(f"{tag}: old '{a[i1:i2]}' -> new '{b[j1:j2]}'   context: ...{a[max(0, i1 - 30):i1]}[*]{a[i2:i2 + 15]}...")
L.append(f"differences (raw, floats moved by the new page breaks show as delete + insert): {n}")

# Pair every deleted block with the inserted block it matches best (a float or heading moved to another place),
# then list what differs inside each pair. What is left over is a true change.
dels = [a[i1:i2] for t, i1, i2, j1, j2 in sm.get_opcodes() if t in ("delete", "replace") and i2 - i1 > 20]
ins = [b[j1:j2] for t, i1, i2, j1, j2 in sm.get_opcodes() if t in ("insert", "replace") and j2 - j1 > 20]
small = [(a[i1:i2], b[j1:j2], a[max(0, i1 - 30):i1]) for t, i1, i2, j1, j2 in sm.get_opcodes()
         if t != "equal" and i2 - i1 <= 20 and j2 - j1 <= 20]
old_all, new_all = "".join(dels), "".join(ins)
L.append("")
L.append(f"moved blocks: deleted {len(dels)} ({len(old_all)} chars), inserted {len(ins)} ({len(new_all)} chars)")
# the moved material, joined in each file's order, may come in a different order: compare as sets of pieces
# by aligning the concatenations piece by piece through the matcher.
sm2 = difflib.SequenceMatcher(None, old_all, new_all, autojunk=False)
eq = sum(j2 - j1 for t, i1, i2, j1, j2 in sm2.get_opcodes() if t == "equal")
L.append(f"moved material equal in place: {eq} of {len(new_all)} chars; the remaining differences inside it:")
for t, i1, i2, j1, j2 in sm2.get_opcodes():
    if t != "equal" and max(i2 - i1, j2 - j1) <= 60:
        L.append(f"   {t}: old '{old_all[i1:i2]}' -> new '{new_all[j1:j2]}'   context: ...{old_all[max(0, i1 - 30):i1]}[*]")
    elif t != "equal":
        L.append(f"   {t} (long, order of moved blocks): old {i2 - i1} chars -> new {j2 - j1} chars: "
                 f"'{old_all[i1:i1 + 50]}...' / '{new_all[j1:j1 + 50]}...'")
longs_d = [old_all[i1:i2] for t, i1, i2, j1, j2 in sm2.get_opcodes() if t in ("delete", "replace") and i2 - i1 > 60]
longs_i = [new_all[j1:j2] for t, i1, i2, j1, j2 in sm2.get_opcodes() if t in ("insert", "replace") and j2 - j1 > 60]
for d_ in longs_d:
    best = max(longs_i, key=lambda x: difflib.SequenceMatcher(None, d_, x, autojunk=False).ratio())
    s3 = difflib.SequenceMatcher(None, d_, best, autojunk=False)
    inner = [(d_[i1:i2], best[j1:j2]) for t, i1, i2, j1, j2 in s3.get_opcodes() if t != "equal"]
    L.append(f"   long block of {len(d_)} chars matched to one of {len(best)}; inside it: {inner}")
L.append("")
L.append("small changes outside the moved blocks:")
for o, nw, ctx in small:
    L.append(f"   '{o}' -> '{nw}'   context: ...{ctx}[*]")
for i, p in enumerate(d_new):
    p.get_pixmap(dpi=110).save(f"{png_dir}/v2_p{i + 1:02d}.png")
    t = p.get_text()
    odd = sorted({c for c in t if ord(c) > 127})
    if odd:
        L.append(f"new page {i + 1} non-ASCII: {odd}")
    W = p.rect.width
    over = [b_ for b_ in p.get_text("blocks") if b_[2] > W - 20]
    if over:
        L.append(f"new page {i + 1} blocks near the right edge: {[(round(x[2]), x[4][:40]) for x in over]}")
open(out_txt, "w").write("\n".join(L) + "\n")
print("\n".join(L))
