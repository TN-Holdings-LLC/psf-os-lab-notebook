"""The arXiv packages of the synthesis paper and paper 12 (workplace Claude, 2026-12-02; home's instruction f; author
The Architect). Each package holds only what arXiv compiles: main.tex (and paper 12's four figures). The text is the
Zenodo version's; what differs:
  - the full-line comments at the top (internal notes) and the unused \\pending macro are removed;
  - the author line is the one of the synthesis paper's arXiv version (the owner's decision); paper 12's PDF author
    field follows it;
  - paper 12's tables, read by \\input from figs/ in the Zenodo build, are written into main.tex (one source file).
The tar files are made reproducibly (sorted names, mtime 0, owner 0), so the tar's sha256 depends on the content
only; the gzip around it can differ from machine to machine (the zlib build; the workplace VS, 2026-12-02), so
SHA256SUMS lists both: the .tar.gz as made here and the .tar inside it.

  python notes/arxiv_ready/make_arxiv.py            (from the notebook root)
"""
import gzip
import hashlib
import io
import os
import re
import subprocess
import tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notes", "arxiv_ready")
SYN_REF = "synthesis-2026-11-28"                  # the branch holding the synthesis paper's release (home)
SYN_TEX = "notes/synthesis_2026-11-28/release_v1/arxiv/main.tex"
P12 = os.path.join(ROOT, "notes", "paper12")
# 2026-12-18 (home, the owner): no personal name in the notebook. The name is given only when the packages are built
# for a submission, on the owner's machine, and the packages built that way are not committed:
#   ARXIV_AUTHOR_NAME="..." python notes/arxiv_ready/make_arxiv.py
NAME = os.environ.get("ARXIV_AUTHOR_NAME", "[AUTHOR NAME]")
AUTHOR = r"\author{" + NAME + r"\\ \small TN Holdings LLC, Japan\\ \small \texttt{love.os.architect@proton.me}}"
FIGS = ("fig1_raw_window.pdf", "fig2_readout_half.pdf", "fig3_t3_lean.pdf", "fig4_qubit_record.pdf")


def drop_head_comments(tex):
    """Remove the full-line comments before \\documentclass (internal notes); report any other comment."""
    lines = tex.split("\n")
    k = 0
    while k < len(lines) and lines[k].startswith("%"):
        k += 1
    body = lines[k:]
    left = [i for i, ln in enumerate(body) if re.search(r"(?<!\\)%", ln)]
    if left:
        raise SystemExit(f"comments left beyond the head at lines {left}: look at them by hand")
    return "\n".join(body)


def synthesis(ref):
    tex = subprocess.run(["git", "-C", ROOT, "show", f"{ref}:{SYN_TEX}"], capture_output=True, text=True,
                         check=True).stdout
    tex = drop_head_comments(tex)
    pend = r"\newcommand{\pending}[1]{\textbf{[PENDING: #1]}}" + "\n"
    assert tex.count(pend) == 1 and tex.count(r"\pending") == 1, "pending is used, or defined otherwise"
    old = re.findall(r"\\author\{.*\}", tex)
    assert len(old) == 1
    tex = tex.replace(old[0], AUTHOR)  # 2026-12-18: the same author line as paper 12's (the name given at build time)
    return tex.replace(pend, ""), {}


def paper12():
    tex = drop_head_comments(open(os.path.join(P12, "paper12.tex"), encoding="utf-8").read())
    old = re.findall(r"\\author\{.*\}", tex)
    assert len(old) == 1
    tex = tex.replace(old[0], AUTHOR)
    assert tex.count("pdfauthor={TN Holdings}") == 1
    tex = tex.replace("pdfauthor={TN Holdings}", "pdfauthor={" + NAME + "}")

    def inline(m):
        return open(os.path.join(P12, m.group(1)), encoding="utf-8").read().rstrip("\n")
    tex, n = re.subn(r"\\input\{(figs/tab\d_[a-z_]+\.tex)\}", inline, tex)
    assert n == 4, n
    used = re.findall(r"\\includegraphics\[[^]]*\]\{figs/([^}]+)\}", tex)
    assert tuple(used) == FIGS, used
    return tex, {f"figs/{f}": open(os.path.join(P12, "figs", f), "rb").read() for f in FIGS}


def write(name, tex, extra):
    d = os.path.join(OUT, name)
    os.makedirs(os.path.join(d, "figs") if extra else d, exist_ok=True)
    files = {"main.tex": tex.encode("utf-8")}
    files.update(extra)
    for rel, data in files.items():
        with open(os.path.join(d, rel), "wb") as f:
            f.write(data)
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as t:
        for rel in sorted(files):
            info = tarfile.TarInfo(rel)
            info.size, info.mtime, info.mode, info.uid, info.gid = len(files[rel]), 0, 0o644, 0, 0
            t.addfile(info, io.BytesIO(files[rel]))
    tgz = os.path.join(OUT, f"{name}_arxiv.tar.gz")
    with open(tgz, "wb") as f:
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
            g.write(buf.getvalue())
    h = hashlib.sha256(open(tgz, "rb").read()).hexdigest()
    ht = hashlib.sha256(buf.getvalue()).hexdigest()
    print(f"{os.path.basename(tgz)}  sha256 {h}; the tar inside {ht}  ({', '.join(sorted(files))})")
    return h, ht


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthesis-ref", default=SYN_REF)
    a = ap.parse_args()
    sums = []
    for name, made in (("synthesis_v1", synthesis(a.synthesis_ref)), ("paper12_v1", paper12())):
        h, ht = write(name, *made)
        sums += [f"{h}  {name}_arxiv.tar.gz", f"{ht}  {name}_arxiv.tar"]
    with open(os.path.join(OUT, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sums) + "\n")


if __name__ == "__main__":
    main()
