---
name: codebase-explaination
description: Publication-grade codebase comprehension, low-level systems analysis, and scientific UML 2.5.1 Codemap skill. Produces validated, sharp black-and-white multi-level diagrams (Level 0 system context down to Level N function/block, memory layout, and address maps) via Draw.io, Mermaid, or TikZ/LaTeX, with KaTeX-compatible LaTeX math notation for ABI/address arithmetic, analyzes ABI memory structures and compiler optimizations across all low-level languages, emits an Inconsistency Detection Report, and enforces zero-skip code explanation with verified references. Use when explaining codebases, reverse-engineering systems or kernels, generating UML codemaps, inspecting memory/ABI layouts, auditing inconsistencies, or walking through code line by line.
version: 2.1.0
license: MIT
---

# CodebaseExplaination

Analyze, model, verify, and document codebases from macro architecture (Level 0) down to atomic functions, control-flow blocks, and ABI memory layouts (Level N) with minimal token overhead via tiered execution and on-demand reference loading.

## 1. Execution Modes (Token-Budget Gate)

Select the narrowest mode that satisfies the user's request. Do not load unneeded reference files or generate inapplicable diagram levels.

| Mode | Trigger Condition | Required Scope | References to Load |
| :--- | :--- | :--- | :--- |
| **Mode S (Targeted)** | Single function, snippet, line-by-line request, or unusual/tricky code explanation | Zero-skip walkthrough + 4-part justification for non-obvious code. Generate Level N CFG or memory layout only if requested or clarifying complex flow/layout. | `references/zero-skip-walkthrough.md` (plus `references/low-level-abi.md` if low-level; `references/diagram-pipeline.md` only if drawing; `references/latex-integration.md` if LaTeX math or TikZ is used) |
| **Mode M (Module)** | Single subsystem, package, driver, or feature comprehension | Level 1 to Level N diagrams for applicable viewpoints only + zero-skip walkthrough of requested symbols + scoped Inconsistency Report. | `references/uml-standards.md`, `references/diagram-pipeline.md`, `references/inconsistency-audit.md`, plus `references/low-level-abi.md` and `references/zero-skip-walkthrough.md` as needed |
| **Mode L (Full Codemap / Systems Audit)** | Full repository, OS/kernel, firmware, or architecture audit | Full Level 0 to Level N Codemap across all applicable viewpoints + ABI/memory/address maps (when applicable) + full Inconsistency Detection Report + exhaustive walkthrough of requested areas. | Load all applicable files in `references/` on demand per phase |

## 2. Non-Negotiable Invariants

1. **Strict Monochrome UML Compliance**: All diagrams must conform to OMG UML 2.5.1 (ISO/IEC 19505-2), ISO/IEC/IEEE 42010, and IEEE Std 1016. Strictly sharp black-and-white (`#000000` ink on `#FFFFFF` canvas); zero colors, zero gradients, zero drop shadows, zero decorative styling.
2. **Pure Technical Diagrams**: Zero prose explanations, zero UML Note boxes with narrative text, and zero emoticons inside diagrams. All explanations belong strictly in Markdown.
3. **Zero Layout Defects (Validated)**: Every diagram must be rendered via Draw.io CLI or Mermaid CLI and validated with `scripts/validate_diagram.py` plus visual PNG inspection. Zero overlapping same-direction lines, zero overlapping boxes, zero lines crossing over boxes, zero occluded arrowheads or labels, and unmistakable UML arrow types.
4. **Scientific Markdown Style**: Objective, concise, third-person technical prose. Strictly zero emoticons, zero conversational filler, zero redundant summaries.
5. **Verified Authoritative References Only**: Cite only verified peer-reviewed published papers, official standards (OMG/ISO/IEEE/IETF/W3C/ISA/ABI specs), official docs, or official repository artifacts (issues/PRs/commits/ADRs). Never cite papers under peer review, unrefereed preprints, or informal blogs/articles.
6. **Zero-Skip Exhaustiveness**: Never elide requested code (`...`, "boilerplate omitted"). Every non-obvious construct requires an explicit four-part technical justification.
7. **True Mathematical Notation (Zero ASCII Math) — Global Invariant**: Every mathematical expression must be typeset as real math — LaTeX/KaTeX (`$...$` / `$$...$$`) in Markdown — using proper operators and symbols (e.g., `$2^{32} - 1$`, `$a \times b$`, `$x \leq y$`, `$\texttt{base} + \texttt{offset}$`). ASCII pseudo-math (`2^32 - 1`, `a*b`, `x <= y`) is forbidden in formal expressions. The same applies to all formal notations: use the true symbol, never an ASCII approximation. This invariant is global: it binds every deliverable in every mode — walkthrough prose, ABI/layout tables, Inconsistency Reports, diagram labels, and citations — across all `references/` files. LaTeX usage (math or TikZ) must fully comply with `references/diagram-pipeline.md` and `references/latex-integration.md`.

## 3. Stepwise Workflow

1. **Scope and Index First (Low-Token Discovery)**:
   Inspect repository layout, build/linker/compiler configs (`Makefile`, `CMakeLists.txt`, `Cargo.toml`, `build.zig`, `*.ld`, `Kconfig`, `package.json`, etc.), and symbol indices before reading full source files. Classify the request into **Mode S**, **Mode M**, or **Mode L**.
2. **Select Applicable Viewpoints and Levels**:
   Map only the viewpoints relevant to the codebase (skip stateless State Machines or high-level-only ABI sections when inapplicable):
   - **Level 0**: System Context, external actors/protocols, CPU privilege/hardware boundaries (`L0.<n>`).
   - **Level 1**: Packages, modules, kernel subsystems, linker sections, virtual/physical address-space maps (`L1.<n>.<m>`).
   - **Level 2**: Structural classifiers (`«struct»`, `«interface»`, `«trait»`, `«component»`), syscalls/IRQs, state machines, primary interaction sequences.
   - **Level 3 .. N-1**: Intra-module call graphs, concurrency/lock domains, DMA/data pipelines.
   - **Level N**: Individual function CFGs, basic blocks, branch/loop predicates, ABI struct byte/bitfield layouts, MMIO register maps.
3. **Load Reference Rules On Demand**:
   - Before authoring any diagram, read `references/uml-standards.md` and `references/diagram-pipeline.md`.
   - Before using LaTeX math notation in Markdown or a TikZ diagram backend, read `references/latex-integration.md` (KaTeX-compatible subset only; TikZ output passes the same validation gate).
   - When the codebase uses any low-level, systems, embedded, kernel, GPU/shader, HDL, or FFI/unmanaged-memory language, read `references/low-level-abi.md`.
   - When executing line-by-line, per-function, or non-obvious code walkthroughs, read `references/zero-skip-walkthrough.md`.
   - Before emitting the Inconsistency Detection Report (Mode M/L, or Mode S when defects surface), read `references/inconsistency-audit.md`.
4. **Generate, Render, and Validate Diagrams**:
   - Prefer `drawio` CLI (`.drawio` XML) for dense graphs, exact UML shapes, and memory/bitfield grids; use `mmdc` (`.mmd` with monochrome `base` theme + `elk` layout) when Draw.io is unavailable or for clean hierarchical/sequence views; use TikZ/LaTeX (`references/latex-integration.md`) only for math-centric diagrams or when both CLIs are unavailable but the LaTeX toolchain (`pdflatex`/`dvisvgm`) is present. TikZ/LaTeX output must fully comply with `references/diagram-pipeline.md` without exception.
   - Export both `.svg` and high-DPI `.png` (`scale >= 2`).
   - Run the bundled validator instead of reading raw SVG/XML into context:
     ```bash
     python3 scripts/validate_diagram.py path/to/diagram.svg
     ```
   - Inspect the rendered `.png` visually. If the validator or visual check reports any defect, remediate layout/waypoints/splitting and re-run until `PASS` with zero visual defects.
5. **Write Scientific Markdown and Inconsistency Report**:
   Pair each validated diagram with concise viewpoint-framed analysis (ISO/IEC/IEEE 42010 & IEEE Std 1016), deliver zero-skip walkthroughs, emit the structured Inconsistency Detection Report, and attach only verified authoritative references.

## 4. Pre-Delivery Quality Gate

- [ ] Narrowest appropriate Execution Mode (`S`, `M`, or `L`) applied without unnecessary token bloat.
- [ ] All generated diagrams conform to UML 2.5.1 monochrome rules (`#000000` on `#FFFFFF`) and contain zero prose explanations.
- [ ] Every diagram passed `python3 scripts/validate_diagram.py` (`PASS`) and visual `.png` inspection with zero overlaps, box-crossings, or occluded arrowheads — including TikZ-produced SVGs.
- [ ] Any LaTeX math in Markdown is restricted to the KaTeX-compatible subset (`references/latex-integration.md` Section 3) with no raw pipes inside math in Markdown tables.
- [ ] Every mathematical and formal expression uses true notation (LaTeX/KaTeX math, true symbols); zero ASCII pseudo-math in delivered output.
- [ ] All LaTeX/TikZ artifacts fully comply with `references/diagram-pipeline.md` (monochrome templates, validation gate, remediation loop).
- [ ] Low-level endpoints, ABI-grounded memory sizes/offsets/padding, and compiler optimization effects documented where applicable.
- [ ] Inconsistency Detection Report included (in Mode M/L or whenever defects are found) with exact `file:line` evidence.
- [ ] Zero-skip code walkthrough completed with explicit four-part justifications for non-obvious constructs; zero emojis; all external citations verified and authoritative.
