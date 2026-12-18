# LaTeX Integration: KaTeX Math in Markdown and TikZ Diagrams

Load before writing math in Markdown or authoring a TikZ diagram. I7 (`SKILL.md` §3) defines the true-notation rule. This file defines how to apply it.

## 1. Scope

- **Math in Markdown** may appear anywhere prose is allowed (walkthroughs, ABI tables, reports, glossary). It formalizes sizes, offsets, address arithmetic, bounds, and complexity. It never replaces the explanation in words: state the meaning in prose, then the formula.
- **TikZ** is the third diagram backend (precedence: Draw.io > Mermaid > TikZ). Use it only for math-centric diagrams or when neither CLI exists. It is fully subject to `diagram-pipeline.md` §4–§5 and `uml-standards.md` §1.

## 2. KaTeX Rules for Markdown

GitHub and most Markdown renderers use KaTeX, so emit only the KaTeX-compatible subset.

1. **Expressions are math, code is code**: `$2^{32} - 1$`, `$a \times b$`, `$x \leq y$`, `$\lfloor n / 2 \rfloor$`, `$\lvert x \rvert$`, `$\alpha$`, `$p \land q$`. Identifiers, hex literals, and mnemonics stay in code spans.
2. **Delimiters**: inline `$...$`, display `$$...$$`. Never `\(...\)`, `\[...\]`, or `\begin{equation}`.
3. **Multi-line**: `$$\begin{aligned} ... \end{aligned}$$`. Never `align`/`align*`.
4. **Macros**: base LaTeX and `amsmath` semantics only (`\times`, `\cdot`, `\oplus`, `\bmod`, `\lfloor`, `\texttt{}`, `\mathbf{}`, `\text{}`, `\frac`, `\binom`, `\xrightarrow`, `\stackrel`). No `tikz`, `siunitx`, or `mhchem` inside Markdown math.
5. **Tables**: never put a raw `|` inside `$...$` in a table cell. Use `\vert` / `\lvert … \rvert`.
6. **Units**: put byte/bit units in `\text{}`, e.g. `$\texttt{offsetof}(\texttt{task}, \texttt{pid}) = 16\,\text{bytes}$`. Values must be grounded per `low-level-abi.md` §2.

## 3. TikZ Pipeline

### 3.1 Detection

```bash
command -v pdflatex || command -v lualatex   # engine
command -v dvisvgm || command -v pdftocairo  # PDF→SVG (dvisvgm preferred: keeps <text> labels checkable)
command -v pdftoppm                          # PDF→PNG
```

If only `pdftocairo` is available, labels become glyph paths and the validator cannot check their notation. Say so, and verify the labels in the PNG.

### 3.2 Template (stroke weights from `uml-standards.md` §1)

```latex
\documentclass[tikz,border=20pt]{standalone}
\usetikzlibrary{arrows.meta,positioning,calc}
\begin{document}
\begin{tikzpicture}[
  font=\sffamily,
  every node/.style={draw=black, fill=white, text=black, line width=1.1pt, inner sep=6pt, rounded corners=0pt},
  every path/.style={draw=black, line width=0.75pt},
  state/.style={rounded corners=4pt},                 % UML Action / State
  boundary/.style={line width=1.5pt},                 % system / privilege boundary
  arrow/.style={-{Stealth[length=3mm, width=2mm]}},   % control flow / sync call
  open/.style={-{Straight Barb[length=3mm]}},         % dependency / async / return
  hollow/.style={-{Triangle[open, length=3mm, width=3mm]}}  % generalization / realization
]
% \node (id) at (x,y) {Label $math$};    \draw[arrow] (a) |- (b);    \draw[open, dashed] (a) -- (x,y) -- (b);
\end{tikzpicture}
\end{document}
```

Constraints: no `\color`, `xcolor`, opacity, shading, or shadows. No prose nodes. Stereotypes are written as `«...»`. No `to[out=,in=]` curves: use `-|`, `|-`, or explicit `-- (x,y) --` waypoints so the overlap checks remain meaningful. Split views over ~15–20 nodes.

### 3.3 Render and Validate

```bash
pdflatex -interaction=nonstopmode -halt-on-error d.tex
dvisvgm --pdf --exact-bbox --font-format=woff2 d.pdf -o d.svg   # or: pdftocairo -svg d.pdf d.svg
pdftoppm -png -r 192 -singlefile d.pdf d
python3 <skill-dir>/scripts/validate_diagram.py d.svg
```

Inspect the PNG per `diagram-pipeline.md` §4. Deliver only `d.tex`, `d.svg`, `d.png` and delete `.aux`/`.log`/`.pdf`. If a defect persists after two remediation iterations, migrate the diagram to Draw.io.
