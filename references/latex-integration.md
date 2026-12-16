# LaTeX Integration: Math Notation and TikZ Diagram Pipeline

Load this reference before using LaTeX math notation in Markdown or authoring TikZ/LaTeX-based diagrams. All existing invariants (`SKILL.md` Section 2) apply unchanged: strict monochrome output, pure technical content, and mandatory render-validate remediation.

## 1. Scope and Precedence

- **LaTeX math notation** is permitted wherever Markdown prose is already permitted (walkthroughs, ABI analyses, Inconsistency Reports). It never replaces prose rules; it formalizes sizes, offsets, address arithmetic, and complexity/formula expressions.
- **TikZ diagrams** are a third diagram backend alongside Draw.io and Mermaid, and are **fully subordinate to `references/diagram-pipeline.md`**: its monochrome configuration rules (Section 2), automated + visual validation gate (Section 4), and remediation loop (Section 5) apply to every TikZ artifact without exception. TikZ-specific rendering and export commands are defined in Section 4.2 below. This file only adds LaTeX-specific constraints; it never relaxes `diagram-pipeline.md`.
- **Backend precedence for diagrams**: Draw.io > Mermaid (`elk`) > TikZ. Use TikZ only when (a) the diagram is math-centric (formulas, bitfield arithmetic, or address equations inside nodes), or (b) `drawio`/`mmdc` are unavailable while the LaTeX toolchain is available.
- If no toolchain is installed, report the missing tool explicitly rather than emitting unvalidated output — identical to the diagram pipeline rule.

## 2. Environment Detection

```bash
command -v pdflatex || command -v lualatex   # TeX engine
command -v dvisvgm                            # PDF/SVG conversion
command -v pdftoppm                           # PDF/PNG rasterization
command -v drawio || command -v mmdc          # competing backends (precedence check)
```

Record which of these are present before selecting TikZ. If `dvisvgm` is absent, do not emit TikZ SVG; if `pdftoppm` is absent, rasterize via the TeX distribution's `gs`/`mutool` fallback and state which tool was used.

## 3. LaTeX Math Notation in Markdown

**System-support rule**: emit only the KaTeX-compatible subset, because GitHub-flavored Markdown, Vibe, and most renderers use KaTeX.

1. **True representation only (zero ASCII math) — Global (SKILL.md §2.7)**: this invariant binds all references and every deliverable in every mode. Within this reference it means: every mathematical or formal expression in delivered Markdown must be typeset as real math via `$...$`/`$$...$$`. Write `$2^{32} - 1$`, `$a \times b$`, `$x \leq y$`, `$\mathbf{r} \oplus \mathbf{k}$`, `$\lfloor n / 2 \rfloor$`; never ASCII approximations such as `2^32 - 1`, `a*b`, `x <= y`, `|x|`. The same applies to all other formal notations: use the true symbol or construct (UML stereotypes `«...»`, Greek letters `$\alpha$`, logic operators `$\land$`/`$\lor$`), never an ASCII stand-in. Identifiers and file paths in running text remain inline code; expressions are math.
2. Delimiters: inline `$...$`, display `$$...$$`. Never use `\(...\)`/`\[...\]` or raw `\begin{equation}`.
3. Multi-line derivations use `$$ ... \begin{aligned} ... \end{aligned} ... $$`, not `align`/`align*` environments.
4. Use only KaTeX-supported macros (base LaTeX + `amsmath` semantics): `\times`, `\cdot`, `\oplus`, `\bmod`, `\lfloor`, `\texttt{}`, `\mathbf{}`, `\text{}`, subscripts/superscripts, `\frac`, `\binom`, `\xrightarrow` (KaTeX-supported), `\stackrel`. Avoid packages with no KaTeX equivalent (`tikz`, `siunitx`, `mhchem`) inside Markdown math.
5. Escape pipes: inside Markdown tables, replace every `|` in math with `\vert` or wrap the cell in backticks — never leave a raw `|` inside `$...$` within a table.
6. Byte-level ABI claims still require the unit suffix in `\text{}` (e.g., `$\texttt{offsetof}(\texttt{task}, \texttt{pid}) = 16\,\text{bytes}$`) and must remain grounded in `references/low-level-abi.md` evidence rules.
7. Zero emoticons and zero conversational filler inside or around math, per the Scientific Markdown Style invariant.

## 4. TikZ Diagram Pipeline

### 4.1 Mandatory Monochrome Template

```latex
\documentclass[tikz,border=20pt]{standalone}
\usetikzlibrary{arrows.meta,positioning,calc}
\begin{document}
\begin{tikzpicture}[
  font=\sffamily,
  every node/.style={draw=black, fill=white, text=black,
                     line width=0.75pt, inner sep=6pt, rounded corners=0pt},
  every path/.style={draw=black, line width=0.6pt},
  arrow/.style={-{Stealth[length=3mm, width=2mm]}},
  orth/.style={arrow, rounded corners=0pt}
]
% Nodes: \node (id) [anchor] at (x,y) {Label $math$};
% Edges: \draw[orth] (a) |- (b);  or with explicit waypoints: -- (x,y) --
\end{tikzpicture}
\end{document}
```

Hard constraints on the TikZ source:

- **Strict monochrome**: no `xcolor`-defined colors, no `\color`, no fill other than `white`, no opacity/shading/drop-shadow options. Ink is `black` on a `white` canvas only.
- **Pure technical content**: no prose sentences, no `label={...:narrative}`, no emoticons inside the diagram; explanations live in the paired Markdown.
- **UML 2.5.1 notation must be explicit**: stereotypes in `«...»`, and arrowheads chosen to match UML semantics (e.g., open head for Dependency/Return, hollow triangle for Generalization/Realization, filled diamond `start` for Composition).
- **Waypoints required** for any edge sharing a routing channel with another edge; TikZ `to[out=,in=]` curves are forbidden — use orthogonal segments (`-|`, `|-`, or explicit `-- (x,y) --`) so the validator's collinear-overlap check remains meaningful.
- Views exceeding ~15–20 nodes must be split into sub-levels (`Level 2a` / `Level 2b`), same as the other backends.

### 4.2 Render, Rasterize, Validate

```bash
# 1. Compile (stop on first error; never ship from a draft run)
pdflatex -interaction=nonstopmode -halt-on-error diagram.tex

# 2. Export vector SVG for the geometric validator
dvisvgm --pdf --exact-bbox --font-format=woff2 diagram.pdf -o diagram.svg

# 3. Rasterize high-DPI PNG for visual inspection
pdftoppm -png -r 192 diagram.pdf diagram

# 4. Automated validation gate (same gate as Draw.io / Mermaid)
python3 scripts/validate_diagram.py diagram.svg
```

Then visually inspect the rasterized PNG against the same 8 zero-tolerance criteria as `references/diagram-pipeline.md` Section 4 (including criterion 8, True Notation). Clean auxiliary files (`diagram.aux`, `diagram.log`) before delivery; deliver only `diagram.tex`, `diagram.svg`, and `diagram.png`.

### 4.3 Remediation Loop

Identical to `references/diagram-pipeline.md` Section 5: fix `node distance`/`inner sep`, add explicit waypoints, flip orientation, or split the view; re-run `pdflatex` → `dvisvgm` → validator → visual check until `PASS` with zero visual defects. If a defect cannot be remediated in TikZ within two iterations, migrate the diagram to Draw.io with explicit ports/waypoints.
