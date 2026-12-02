"""Build notes/paper12/paper12.tex from draft.md (workplace Claude, 2026-12-02; author The Architect), in the form of
the synthesis paper (release_v1/synthesis_v1.tex): T1 fonts, captions set left, the figures and tables of
notes/paper12/figs/. The body is draft.md converted; the abstract and the captions are written here and use only
numbers that stand in numbers.md (checked by draft_check.py --file paper12.tex).

  python notes/paper12/make_tex.py      (from the notebook root)
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

TITLE = r"Rulers Inside the Circuit: What Raw Quantum Dynamics Carries,\\ and What It Leaves, on IBM Heron"

ABSTRACT = r"""
A raw, unmitigated result from a quantum device can be readable and still sit far from the exact value, and nothing in
the result says how far. We ask whether rulers made of the job's own circuits (mirrors of the compiled circuit, string
mirrors, readout pairs), declared before the data and run in the same job, can say how far a raw result can be
trusted, without correcting it. On light-cone circuits of a 40-qubit chain with a sealed exact transfer W, run on
ibm\_fez and ibm\_kingston on six nights from 24 November to 1 December 2026, the vanity numbers are these: the raw W
read at t = 3 in every arm on every ruler night, and the readout-corrected string-mirror ruler (de) agreed with the exact
W in four, five, five and six of six cells at t $\geq$ 3 on the four nights it was judged. The essence numbers stand
beside them: the raw W stayed above the exact value by +0.129 to +0.467 at t = 3 and 4; on the night (de) agreed in
all six cells its widths were about twice those of the kingston night before; and at t = 3 the rulers' d leaned
positive, but not uniformly. Pooled over two nights per device (beside, for kingston chosen after the data), (de) at
t = 3 was +0.017, +0.038 and +0.041 on fez and +0.015, -0.004 and +0.013 on kingston. A fixed two-qubit rotation in the
dry runs moved the rulers the other way, so the lean is not explained. No shot is discarded, no ruler corrects a result,
and every answer is computed exactly on a classical machine.
"""

FIGS = {  # after the subsection with this number: (kind, file, label, caption)
    "3.1": [("figure", "figs/fig1_raw_window.pdf", "fig:raw",
             r"The raw window: raw W minus the exact W per cell, with 2 SE, one marker per night (filled: ibm\_fez; open: "
             r"ibm\_kingston). Data: \texttt{fig\_data.csv}, figure 1, from each night's scores.")],
    "3.2": [("table", "figs/tab1_rulers.tex", "tab:rulers",
             r"Which ruler agreed with the exact W, night by night: AGREES (t quantile) of the six cells at t $\geq$ 3, "
             r"from each night's scores; ``-'' where the night did not run the ruler. Which rulers were judged and which "
             r"were beside on each night is in that night's declaration (\texttt{prereg/}). Data: \texttt{fig\_data.csv}, T1.")],
    "3.3": [("figure", "figs/fig2_readout_half.pdf", "fig:half",
             r"The readout's half: d of the string mirrors (d, open circles) and of the readout-corrected ruler (de, filled "
             r"squares) per cell with its t width, on the four nights with readout circuits (each panel: the arms A0 to A2 at t = 1, 3 and 4); last panel, the dry runs' share of "
             r"cells where each agreed at t = 3 under no fault (none), a one-sided readout fault (ro1), a two-sided one (ro2) "
             r"and a fault outside the window (bo04), from the fifth night's declared table. Data: \texttt{fig\_data.csv}, figure 2.")],
    "3.4": [("figure", "figs/fig3_t3_lean.pdf", "fig:lean",
             r"What the rulers leave at t = 3: d with its t width for five rulers per arm and night (filled: ibm\_fez; open: "
             r"ibm\_kingston), one panel per arm; lower right, the twirl dry runs: d of (d) and (de) at t = 3 against a fixed ZZ angle after every CZ, "
             r"with no twirl, a twirl of the mirrors only and a twirl of every circuit, and (e) with every circuit "
             r"twirled (\texttt{notes/twirl\_dry\_2026-11-27/}). Data: \texttt{fig\_data.csv}, figure 3."),
            ("table", "figs/tab4_two_devices.tex", "tab:devices",
             r"The two devices side by side (beside, never judged): per cell, d pooled over the device's two nights with its "
             r"shot error, and the nights' difference over its shot error; fez: 26 November and 1 December (declared before "
             r"the second night's data; the readout circuits differ between the two nights); kingston: 27 and 30 November. "
             r"$^{*}$Kingston's pooled values were chosen after the data. From "
             r"\texttt{results/ohm-ruler6-night-2026-12-01/side\_by\_side/pooled.csv}; \texttt{fig\_data.csv}, T4.")],
    "3.5": [("table", "figs/tab2_direction.tex", "tab:direction",
             r"The direction per cell: the word with the circuit's total ($\rho_a$) / with the kept qubits' total "
             r"($\rho_{a'}$, judged from 26 November); LESS and MORE stand for WINDOW SHRINKS LESS and MORE. From each "
             r"night's scores; \texttt{fig\_data.csv}, T2.")],
    "3.6": [("figure", "figs/fig4_qubit_record.pdf", "fig:qubits",
             r"The per-qubit record at t = 4 on the nights with a \texttt{qubits.csv}: the $\ket{0}$ mirror per physical qubit, "
             r"lowest over the three arms (dark: low), crosses for MIRROR\_LOW and small triangles for R\_LOW (top: fez; middle: kingston); bottom, "
             r"physical 104 on fez, its mirror, its factor on the test (r\_q) and its readout (e\_q) per arm and depth. "
             r"Data: \texttt{fig\_data.csv}, figure 4.")],
    "3.7": [("table", "figs/tab3_calibration.tex", "tab:calib",
             r"IBM's calibration marks on what our in-job checks found, as hit rate over chance per IBM column, and the "
             r"findings IBM marked in no column (beside; synthesis paper, analysis C; "
             r"\texttt{notes/calib\_compare\_2026-11-26/tables.md}, section 1).")],
}

REFS = r"""
\begin{thebibliography}{99}\footnotesize
\bibitem{p9} TN Holdings, What Makes Raw Quantum Dynamics Readable? The Share of Signal Kept, Across 179 Results on IBM Heron, v1 (2026), doi:10.5281/zenodo.24278888.
\bibitem{syn} TN Holdings, What a User-Side Layer Can Know Without the Calibration Map: Declared Tests on IBM Heron Devices, 2026, v1 (2026), doi:10.5281/zenodo.24641066.
\bibitem{psfos} TN Holdings, psf-os 0.3.3 (2026), doi:10.5281/zenodo.24496267.
\bibitem{proctor2022prl} T. Proctor et al., Scalable randomized benchmarking of quantum computers using mirror circuits, Phys. Rev. Lett. 129, 150502 (2022), arXiv:2112.09853.
\bibitem{wallman2016} J. J. Wallman and J. Emerson, Noise tailoring for scalable quantum computation via randomized compiling, Phys. Rev. A 94, 052325 (2016), arXiv:1512.01098.
\end{thebibliography}
"""

MATH = [  # literal replacements before escaping (order matters)
    ("U U^dagger", r"$UU^{\dagger}$"),
    ("m = g^2\n  e", r"$m = g^2 e$"), ("m = g^2 e", r"$m = g^2 e$"),
    ("(g e)", r"($ge$)"), ("square root of m e is g e", r"square root of $me$ is $ge$"),
    ("|0>", r"$\ket{0}$"), ("|1>", r"$\ket{1}$"), ("|d|", r"$|d|$"), (">=", r"$\geq$"),
    ("rho_a'", r"$\rho_{a'}$"), ("rho_a", r"$\rho_a$"),
    ("O = (Z_s - Z_c)/2", r"$O = (Z_s - Z_c)/2$"),
    ("W = -sum over the window of O / 2 plus a constant", r"$W = -\sum_{\mathrm{window}} O/2$ plus a constant"),
    ("m_q e_q", r"$m_q e_q$"), ("m_q", r"$m_q$"), ("e_q", r"$e_q$"),
    ("tau = 0.3", r"$\tau = 0.3$"), ("tau 0.3", r"$\tau$ 0.3"), ("below tau", r"below $\tau$"),
    ("K - 1", r"$K-1$"), ("r / e", r"$r/e$"),
]


def esc(s):
    """Escape LaTeX specials outside $...$ and already-built commands."""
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
    for a, b in MATH:                      # each replacement is kept aside at once, so later ones cannot touch it
        if a in s:
            codes.append(b)
            s = s.replace(a, f"\x00{len(codes) - 1}\x00")
    for a, b in (("paper 9)", r"paper 9~\cite{p9})"),
                 ("(TN Holdings,\ndoi:10.5281/zenodo.24641066,", r"\cite{syn} (doi:10.5281/zenodo.24641066,")):
        if a in s:                         # kept aside too, so that the tilde is not escaped (the workplace VS)
            codes.append(b)
            s = s.replace(a, f"\x00{len(codes) - 1}\x00")
    s = esc(s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)
    return s


def body(md):
    md = md.split("## 1. Introduction", 1)[1]
    md = "## 1. Introduction" + md
    out, inlist, sec = [], False, None
    paras = re.split(r"\n\s*\n", md)
    for p in paras:
        p = p.rstrip()
        m = re.match(r"^(#{2,3})\s+(\d+(?:\.\d+)?)\.?\s+(.*)$", p)
        if m:
            if sec in FIGS:
                out.append(floats(FIGS[sec]))
            sec = m.group(2)
            cmd = "section" if len(m.group(1)) == 2 else "subsection"
            out.append(f"\\{cmd}{{{inline(m.group(3))}}}\\label{{sec:{sec}}}")
            continue
        if p.lstrip().startswith("- "):
            items = re.split(r"\n(?=- )", p.strip())
            out.append("\\begin{itemize}\\setlength{\\itemsep}{1pt}\n" +
                       "\n".join("\\item " + inline(re.sub(r"\s*\n\s*", " ", it[2:])) for it in items) +
                       "\n\\end{itemize}")
            continue
        lines = p.split("\n")
        if len(lines) > 1 and lines[1].lstrip().startswith("- "):        # a lead line, then a list
            out.append(inline(lines[0]))
            items = re.split(r"\n(?=- )", "\n".join(lines[1:]).strip())
            out.append("\\begin{itemize}\\setlength{\\itemsep}{1pt}\n" +
                       "\n".join("\\item " + inline(re.sub(r"\s*\n\s*", " ", it[2:])) for it in items) +
                       "\n\\end{itemize}")
            continue
        out.append(inline(p))
    if sec in FIGS:
        out.append(floats(FIGS[sec]))
    return "\n\n".join(out)


def floats(specs):
    s = []
    for kind, f, lab, cap in specs:
        if kind == "figure":
            s.append("\\begin{figure}[H]\\centering\n\\includegraphics[width=\\textwidth]{" + f + "}\n\\caption{" + cap +
                     "}\\label{" + lab + "}\n\\end{figure}")
        else:
            s.append("\\begin{table}[H]\\centering\\footnotesize\n\\adjustbox{max width=\\textwidth}{\\input{" + f + "}}\n\\caption{" + cap + "}\\label{" + lab +
                     "}\n\\end{table}")
    return "\n".join(s)


def main():
    md = open(os.path.join(HERE, "draft.md"), encoding="utf-8").read()
    tex = r"""% Paper 12 (TN Holdings), version 1 for Zenodo, built by notes/paper12/make_tex.py from draft.md (2026-12-02).
% Every number of the text is a row of numbers.md (numbers_check.py, draft_check.py --file paper12.tex); the figures
% and tables come from the records through figs/make_figs.py, every value in fig_data.csv with its source.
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
\hypersetup{pdftitle={Rulers Inside the Circuit: What Raw Quantum Dynamics Carries, and What It Leaves, on IBM Heron},
  pdfauthor={TN Holdings}}

\title{""" + TITLE + r"""}
\author{TN Holdings\\ \small contact: \texttt{love.os.architect@proton.me}}
\date{Version 1, December 2026}

\begin{document}
\maketitle

\begin{abstract}""" + ABSTRACT + r"""\end{abstract}

""" + body(md) + r"""

\section*{Data and code}
Declarations, raw counts, scores, sealed answers and the scripts behind every number, figure and table are in
psf-os-lab-notebook (\texttt{https://github.com/TN-Holdings-LLC/psf-os-lab-notebook}): the nights under
\texttt{results/ohm-ruler*-night-*}, this paper's numbers in \texttt{notes/paper12/numbers.md} and its figures in
\texttt{notes/paper12/figs/}. The layer is psf-os 0.3.3~\cite{psfos}. Mirror circuits as a benchmark are older than this
series~\cite{proctor2022prl}; twirling as a noise tailoring is from~\cite{wallman2016}.
""" + REFS + r"""\end{document}
"""
    open(os.path.join(HERE, "paper12.tex"), "w", encoding="utf-8", newline="\n").write(tex)
    print("paper12.tex written")


if __name__ == "__main__":
    main()
