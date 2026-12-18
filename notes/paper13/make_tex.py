"""Build notes/paper13/paper13.tex from draft.md, in the form of papers 11 and 12 (T1 fonts, captions set left, author
TN Holdings). The abstract and the body are draft.md converted (one source); the tables are tables/tabN.tex and the
figures figures/*.pdf, both made from the records (make_tables.py, make_figures.py). The captions are written here and
hold no number that is not in numbers.md or in the table or figure itself.

  python notes/paper13/make_tex.py      (from the notebook root; then: cd notes/paper13 && latexmk -pdf paper13.tex)

Author: The Architect (workplace, 2026-12-17; home's instruction of 2026-12-17 (handover), item 2).
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

TITLE = r"Where the Loss Sits: A User-Side Diagnosis\\ on IBM Heron Without the Calibration Map"
PDFTITLE = "Where the Loss Sits: A User-Side Diagnosis on IBM Heron Without the Calibration Map"

F, T = "figure", "table"
CAP = {
    ("table", 1): "The DD night (ibm\\_fez, 2026-12-03): DD minus no DD and the declared words.",
    ("table", 2): "The split night (ibm\\_fez, 2026-12-04): the three beside questions, per qubit or edge.",
    ("figure", 1): "The split night: the mean $\\langle Z\\rangle$ of each edge's two qubits against the number of CZ "
                   "pairs k. From \\texttt{results/split-2026-12-04/split/score.json}.",
    ("table", 3): "The edge scan (ibm\\_fez, 2026-12-07): every working coupler in one job.",
    ("figure", 2): "The edge scan: d of every scored edge, sorted, with 2 SE bars; the three edges NEGATIVE AT K "
                   "circled. From \\texttt{results/edge-scan-2026-12-07/edges/score.json}.",
    ("figure", 3): "The edge scan on the coupling graph of ibm\\_fez, each scored edge shaded by d; dotted: couplers not "
                   "scored. Qubits are placed from the device record's couplers only (\\texttt{make\\_figures.py}).",
    ("figure", 4): "Beside, not declared: on edge 82-83, each end's own $\\langle Z\\rangle$ at k = 0 and 16, "
                   "checked by the project's second hand (files in the notebook's notes); the edge's mean does not "
                   "fall although 83 does.",
    ("table", 4): "Question 3, the arrow night (ibm\\_fez, 2026-12-09).",
    ("figure", 5): "Question 3: the device's D against s at A and B (2 SE), with explanation (i)'s model beside: "
                   "relaxation and a fixed Z turn once per Trotter step, 6 qubits, density matrix, not fitted "
                   "(\\texttt{notes/arrow\\_night\\_2026-12-09/model\\_check\\_out.txt}). A computation, not a measurement.",
    ("figure", 6): "Question 3: the device's D against s, with explanation (ii) beside: a fixed Z turn on both qubits "
                   "after every CZ, 12 qubits, exact state vectors "
                   "(\\texttt{notes/coherent\\_cz\\_2026-12-17/out\\_2026-12-16.json}). A computation, not a measurement.",
    ("table", 5): "The arrow-phase test (ibm\\_fez, 2026-12-11).",
    ("figure", 7): "The arrow-phase test: D against the added phase at A and B (2 SE). From "
                   "\\texttt{results/arrow-phase-2026-12-11/phase/score.json}.",
    ("table", 6): "Question 1, the return night (ibm\\_fez, 2026-12-10).",
    ("table", 7): "Question 2, the size night (ibm\\_fez, 2026-12-11).",
    ("figure", 8): "Question 2: the interior mean on the mirror against n, arrangements A and B (2 SE); open markers: "
                   "n = 16 in blocks of 4. From \\texttt{results/size-night-2026-12-11/size/score.json}.",
    ("table", 9): "The edge scan again, part K (ibm\\_kingston, 2026-12-09; no prediction).",
    ("table", 10): "Part F, ibm\\_fez again (2026-12-12).",
    ("table", 11): "Does avoiding pay (ibm\\_fez, 2026-12-14).",
    ("table", 8): "The twirl test (ibm\\_fez, 2026-12-17).",
    ("figure", 9): "The twirl test: the device's D at places A and B, plain and twirled (2 SE), with the two "
                    "explanations' computations beside: (ii) a fixed Z turn on both qubits after every CZ (12 qubits; the "
                    "twirled value is the exact mean over the Pauli pairs) and (i) a Z turn and relaxation once per step "
                    "(6 qubits; the twirl leaves it as it was). Computations, not measurements "
                    "(\\texttt{notes/paper13/twirl\\_models\\_2026-12-18/}).",
    ("figure", 10): "Does avoiding pay: m per chain (2 SE); G avoids the list, W runs through it. From "
                   "\\texttt{results/avoid-pays-2026-12-14/pays/score.json}.",
}
FIGFILE = {1: "figure1_split_edges", 2: "figure2_scan_sorted", 3: "figure3_scan_graph", 4: "figure4_82_83",
           5: "figure5_q3_per_step", 6: "figure6_q3_two_explanations", 7: "figure7_arrow_phase", 8: "figure8_size",
           9: "figure9_twirl_test", 10: "figure10_avoid_pays"}
FIGWIDTH = {2: "0.9", 3: "0.95"}
# floats placed after the paragraph that starts with this text (in the order the text first names them)
AFTER = [
    ("The first declaration stopped", [(T, 1)]),
    ("35 circuits x 4 000 shots", [(T, 2), (F, 1)]),
    ("15 circuits x 4 000 shots, 173", [(T, 3), (F, 2), (F, 3), (F, 4)]),
    ("**Question 3, the arrow night", [(T, 4)]),
    ("Either breaks the circuits", [(F, 5), (F, 6)]),
    ("**The arrow-phase test", [(T, 5), (F, 7)]),
    ("**Question 1, the return night", [(T, 6)]),
    ("**Question 2, the size night", [(T, 7), (F, 8)]),
    ("**The edge scan again, part K", [(T, 9)]),
    ("**Part F", [(T, 10)]),
    ("**The twirl test", [(T, 8), (F, 9)]),
    ("**Does avoiding pay", [(T, 11), (F, 10)]),
]

MATH = [  # literal replacements before escaping (order matters)
    ("D = P_F - P_B", r"$D = P_F - P_B$"), ("P_F", r"$P_F$"), ("P_B", r"$P_B$"), ("|0...0>", r"$\ket{0\cdots0}$"),
    ("|00...0>", r"$\ket{00\cdots0}$"), ("|0101...>", r"$\ket{0101\cdots}$"), ("|1010...>", r"$\ket{1010\cdots}$"),
    ("|0>", r"$\ket{0}$"), ("|1>", r"$\ket{1}$"), ("<Z>", r"$\langle Z\rangle$"), ("2 tau_M", r"$2\tau_M$"),
    ("U-dagger", r"$U^{\dagger}$"), ("rz(phi)", r"$R_z(\phi)$"), ("phi = ", r"$\phi$ = "), ("Delta", r"$\Delta$"),
    ("int(p x (n - 1))", r"$\lfloor p(n-1)\rfloor$"), ("2^20", r"$2^{20}$"),
]


def esc(s):
    parts = re.split(r"(\$[^$]*\$|\\texttt\{[^}]*\}|\\cite\{[^}]*\})", s)
    out = []
    for p in parts:
        if p.startswith("$") or p.startswith("\\texttt") or p.startswith("\\cite"):
            out.append(p)
        else:
            out.append(p.replace("\\", r"\textbackslash{}").replace("&", r"\&").replace("%", r"\%")
                       .replace("#", r"\#").replace("_", r"\_").replace("~", r"\textasciitilde{}"))
    return "".join(out)


def inline(s):
    codes = []

    def keep(m):
        codes.append(r"\texttt{" + m.group(1).replace("_", r"\_").replace("%", r"\%") + "}")
        return f"\x00{len(codes) - 1}\x00"
    s = re.sub(r"`([^`]+)`", keep, s)
    s = re.sub(r" ?\[(\d)\]", lambda m: (codes.append(r"~\cite{r" + m.group(1) + "}"),
                                          f"\x00{len(codes) - 1}\x00")[1], s)
    for a, b in MATH:
        if a in s:
            codes.append(b)
            s = s.replace(a, f"\x00{len(codes) - 1}\x00")
    s = esc(s)
    s = re.sub(r'"([^"]+)"', r"``\1''", s)
    # 2026-12-18 (home): keep a number and its unit "s" on one line (not "s = ...", the step count)
    s = re.sub(r"(\d) s(?=[,.;:)]|$| (?!=))", r"\1~s", s, flags=re.M)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)
    return s


def floats(specs, notes):
    s = []
    for kind, n in specs:
        if kind == F:
            w = FIGWIDTH.get(n, "0.62")
            s.append("\\begin{figure}[htbp]\\centering\n\\includegraphics[width=" + w + "\\textwidth]{figures/" +
                     FIGFILE[n] + ".pdf}\n\\caption{" + CAP[(F, n)] + "}\\label{fig:" + str(n) + "}\n\\end{figure}")
        else:
            cap = CAP[(T, n)] + "".join(" " + inline(x) for x in notes.get(str(n), []))
            s.append("\\begin{table}[htbp]\\centering\\footnotesize\n\\adjustbox{max width=\\textwidth}{\\input{tables/tab"
                     + str(n) + ".tex}}\n\\caption{" + cap + " Made from the records by \\texttt{make\\_tables.py}.}"
                     "\\label{tab:" + str(n) + "}\n\\end{table}")
    return "\n".join(s)


def items(block):
    its = re.split(r"\n(?=- )", block.strip())
    return ("\\begin{itemize}\\setlength{\\itemsep}{1pt}\n" +
            "\n".join("\\item " + inline(re.sub(r"\s*\n\s*", " ", it[2:])) for it in its) + "\n\\end{itemize}")


def body(md, notes):
    md = "## 1. Introduction" + md.split("## 1. Introduction", 1)[1].split("## References", 1)[0]
    out, placed = [], set()
    for p in re.split(r"\n\s*\n", md):
        p = p.rstrip()
        m = re.match(r"^##\s+(\d+)\.\s+(.*)$", p)
        if m:
            out.append(f"\\section{{{inline(m.group(2))}}}\\label{{sec:{m.group(1)}}}")
            continue
        if p.lstrip().startswith("- "):
            out.append(items(p))
        else:
            out.append(inline(re.sub(r"\s*\n\s*", " ", p)))
        for start, specs in AFTER:
            if p.lstrip().startswith(start) and start not in placed:
                out.append(floats(specs, notes))
                placed.add(start)
    missing = [s for s, _ in AFTER if s not in placed]
    if missing:
        raise SystemExit(f"STOP: no paragraph starts with {missing}")
    return "\n\n".join(out)


def refs(md):
    block = md.split("## References", 1)[1]
    entries = re.findall(r"^(\d+)\. (.*?)(?=^\d+\. |\Z)", block, flags=re.S | re.M)
    lines = ["\\begin{thebibliography}{9}\\footnotesize"]
    for n, text in entries:
        lines.append(f"\\bibitem{{r{n}}} " + re.sub(r'"([^"]+)"', r"``\1''", esc(re.sub(r"\s*\n\s*", " ", text.strip()))))
    lines.append("\\end{thebibliography}")
    return "\n".join(lines)


def main():
    md = open(os.path.join(HERE, "draft.md"), encoding="utf-8").read()
    notes = json.load(open(os.path.join(HERE, "tables", "notes.json"), encoding="utf-8"))
    abstract = re.sub(r"\s*\n\s*", " ", md.split("## Abstract", 1)[1].split("## 1. Introduction", 1)[0].strip())
    tex = r"""% Paper 13 (TN Holdings), built by notes/paper13/make_tex.py from draft.md. Every number of the text is a row of
% numbers.md (check_draft_numbers.py); the tables and figures are made from the records (make_tables.py,
% make_figures.py).
\documentclass[10pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[margin=2.2cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{array}
\usepackage{graphicx}
\usepackage[hidelinks]{hyperref}
\usepackage{float}
\usepackage{adjustbox}
\usepackage[justification=raggedright,singlelinecheck=false,font=small]{caption}
\input{glyphtounicode}
\pdfgentounicode=1
\setlength{\parskip}{4pt}
\setlength{\parindent}{0pt}
\sloppy
\newcommand{\ket}[1]{|#1\rangle}
\hypersetup{pdftitle={""" + PDFTITLE + r"""}, pdfauthor={TN Holdings}}

\title{""" + TITLE + r"""}
\author{TN Holdings\\ \small contact: \texttt{love.os.architect@proton.me}}
\date{Version 1 (draft), December 2026}

\begin{document}
\maketitle

\begin{abstract}
""" + inline(abstract) + r"""
\end{abstract}

""" + body(md, notes) + r"""

\section*{Data and code}
Declarations, raw counts, scores and the scripts behind every number, figure and table are in psf-os-lab-notebook
(\texttt{https://github.com/TN-Holdings-LLC/psf-os-lab-notebook}): the nights under \texttt{results/}, their
declarations under \texttt{prereg/}, this paper's numbers in \texttt{notes/paper13/numbers.md}, its tables in
\texttt{notes/paper13/tables.md} and its figures in \texttt{notes/paper13/figures/}. The software versions of each night
are in its own record.

""" + refs(md) + r"""
\end{document}
"""
    open(os.path.join(HERE, "paper13.tex"), "w", encoding="utf-8", newline="\n").write(tex)
    print("paper13.tex written")


if __name__ == "__main__":
    main()
