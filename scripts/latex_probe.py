"""Check the official template/compiler independently of scientific drafting."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1]
paper=root/'paper';paper.mkdir(exist_ok=True)
for name in ['cvpr.sty','ieeenat_fullname.bst']:
    shutil.copy2(root/'vendor/cvpr2026'/name,paper/name)
(paper/'probe.tex').write_text(r'''\documentclass[10pt,twocolumn,letterpaper]{article}
\usepackage[pagenumbers]{cvpr}
\usepackage{amsmath,amssymb,booktabs,graphicx}
\usepackage[colorlinks,allcolors=blue]{hyperref}
\def\confName{Course Research}\def\confYear{2026}
\title{Compilation Check}\author{Liuxu Zhou\\Beijing University of Posts and Telecommunications}
\begin{document}\maketitle
\begin{abstract}This file checks only the compilation environment. It contains no research results.\end{abstract}
\section{Template}The official author kit is available. $x_t=s_t+i_t$.
\end{document}
''',encoding='utf-8')
