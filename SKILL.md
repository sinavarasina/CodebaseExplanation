---
name: codebase-explanation
description: Publication-grade codebase comprehension, low-level systems analysis, and scientific UML 2.5.1 Codemap skill. Produces validated, sharp black-and-white multi-level diagrams (Level 0 system context down to Level N function/block, memory layout, and address maps) via Draw.io, Mermaid, or TikZ/LaTeX paired with a split, KISS, hierarchically directed and hyperlinked Markdown codemap, KaTeX-compatible LaTeX math notation for ABI/address arithmetic, ABI memory and compiler optimization analysis across all low-level languages, an Inconsistency Detection Report, and zero-skip code explanations with verified hyperlinked references. Use when explaining codebases, reverse-engineering systems or kernels, generating UML codemaps, inspecting memory/ABI layouts, auditing inconsistencies, or walking through code line by line.
version: 2.5.0
license: MIT
---

# CodebaseExplanation

Analyze, model, verify, and document codebases from macro architecture (Level 0) down to atomic functions, control-flow blocks, and ABI memory layouts (Level N) with minimal token overhead via tiered execution and on-demand reference loading.

## 1. Execution Modes (Token-Budget Gate)

Select the narrowest mode that satisfies the user's request. Do not load unneeded reference files or generate inapplicable diagram levels.

| Mode | Trigger Condition | Required Scope | References to Load |
| :--- | :--- | :--- | :--- |
| **Mode S (Targeted)** | Single function, snippet, line-by-line request, or unusual/tricky code explanation | Zero-skip walkthrough + 4-part justification for non-obvious code in a focused `README.md` + `docs/L<N>/...` split (`<N>` = concrete integer depth, e.g., `L3`, `L4`, `L5`). Generate leaf-level CFG or memory layout only if requested or clarifying complex flow/layout. | [references/markdown-architecture.md](./references/markdown-architecture.md), [references/zero-skip-walkthrough.md](./references/zero-skip-walkthrough.md) (plus [references/low-level-abi.md](./references/low-level-abi.md) if low-level; [references/diagram-pipeline.md](./references/diagram-pipeline.md) only if drawing; [references/latex-integration.md](./references/latex-integration.md) if LaTeX math or TikZ is used) |
| **Mode M (Module)** | Single subsystem, package, driver, or feature comprehension | Level 1 down to deepest concrete integer Level `N` (e.g., `L1`..`L4`/`L5`/`L6`) diagrams for applicable viewpoints only + split hierarchical Markdown docs (`README.md` + `docs/L1..L<N>`) + zero-skip walkthrough of requested symbols + scoped `docs/inconsistency-report.md`. | [references/markdown-architecture.md](./references/markdown-architecture.md), [references/uml-standards.md](./references/uml-standards.md), [references/diagram-pipeline.md](./references/diagram-pipeline.md), [references/inconsistency-audit.md](./references/inconsistency-audit.md), plus [references/low-level-abi.md](./references/low-level-abi.md), [references/zero-skip-walkthrough.md](./references/zero-skip-walkthrough.md), and [references/latex-integration.md](./references/latex-integration.md) (if LaTeX math or TikZ is used) as needed |
| **Mode L (Full Codemap / Systems Audit)** | Full repository, OS/kernel, firmware, or architecture audit | Full Level 0 down to deepest concrete integer Level `N` (e.g., `L0`..`L4`/`L5`/`L6`/`L7`) Codemap across all applicable viewpoints + mirrored split Markdown hierarchy (`README.md` + `docs/L0..L<N>`) + ABI/memory/address maps (when applicable) + `docs/inconsistency-report.md` + `docs/references.md` + exhaustive walkthrough of requested areas. | Load all applicable files in `references/` on demand per phase |

## 2. Non-Negotiable Invariants

1. **Strict Monochrome UML Compliance**: All diagrams must conform to OMG UML 2.5.1 (ISO/IEC 19505-2), ISO/IEC/IEEE 42010, and IEEE Std 1016. Strictly sharp black-and-white (`#000000` ink on `#FFFFFF` canvas); zero colors, zero gradients, zero drop shadows, zero decorative styling.
2. **Pure Technical Diagrams**: Zero prose explanations, zero UML Note boxes (narrative or otherwise), and zero emoticons inside diagrams. All explanations belong strictly in Markdown.
3. **Zero Layout Defects (Validated)**: Every diagram must be rendered via Draw.io CLI, Mermaid CLI, or the TikZ/LaTeX toolchain (per [references/latex-integration.md](./references/latex-integration.md)), and validated with [scripts/validate_diagram.py](./scripts/validate_diagram.py) plus visual PNG inspection. Zero overlapping same-direction lines, zero overlapping boxes, zero lines crossing over boxes, zero occluded arrowheads or labels, and unmistakable UML arrow types.
4. **Scientific KISS Markdown Style (Technical-Completeness Precedence)**: Objective, clear, concise, third-person technical prose — neither under-explained nor polluted. KISS removes fluff, filler, diagram restatement, and cross-file duplication (explain each fact once in its owning file and hyperlink everywhere else); **never** remove technical depth. **Precedence rule**: whenever brevity conflicts with technical completeness (invariants, edge cases, error/cleanup paths, state transitions, concurrency/memory semantics, ABI/compiler effects, or non-obvious rationale), **technical completeness always wins**. Strictly zero emoticons, zero conversational filler, zero redundant summaries.
5. **Verified Authoritative References Only**: Cite only verified peer-reviewed published papers, official standards (OMG/ISO/IEEE/IETF/W3C/ISA/ABI specs), official docs, or official repository artifacts (issues/PRs/commits/ADRs). Never cite papers under peer review, unrefereed preprints, or informal blogs/articles.
6. **Zero-Skip Exhaustiveness**: Never elide requested code (`...`, "boilerplate omitted"). Every non-obvious construct requires an explicit four-part technical justification.
7. **True Mathematical Notation (Zero ASCII Math) — Global Invariant**: Every mathematical expression must be typeset as real math — LaTeX/KaTeX (`$...$` / `$$...$$`) in Markdown — using proper operators and symbols (e.g., `$2^{32} - 1$`, `$a \times b$`, `$x \leq y$`, `$\texttt{base} + \texttt{offset}$`). ASCII pseudo-math (`2^32 - 1`, `a*b`, `x <= y`) is forbidden in formal expressions. The same applies to all formal notations: use the true symbol, never an ASCII approximation. This invariant is global: it binds every deliverable in every mode — walkthrough prose, ABI/layout tables, Inconsistency Reports, diagram labels, and citations — across all `references/` files; the other reference files only add context-specific deltas and never redefine it. Scope split: Markdown prose and tables always use KaTeX `$...$`/`$$...$$` (per `references/latex-integration.md` §3); rendered diagram labels use the exact Unicode symbol (`≤`, `⊕`, `×`, `«...»`) because diagram renderers do not evaluate KaTeX. LaTeX usage (math or TikZ) must fully comply with `references/diagram-pipeline.md` and `references/latex-integration.md`.
8. **Mandatory Split, Hierarchical, Hyperlinked Markdown Codemap (Zero Monoliths)**: Diagrams are never a standalone deliverable, and file-based analyses are **never** dumped into a single monolithic Markdown file. Every run must deliver a split, level-first, domain-mirrored Markdown hierarchy rooted at `<output-root>/README.md` using concrete integer depth levels (`L0`, `L1`, `L2`, `L3`, `L4`, ..., `L<N>` down to the smallest component — never literal `LN`), with clear reading direction, bidirectional navigation (`Up` / `Drill-Down` / `Related`), zero orphan files, and clickable hyperlinks for every code symbol/line reference, diagram, cross-view relation, `INC-xx` finding, and external `REF-xx` citation per Section 5 and [references/markdown-architecture.md](./references/markdown-architecture.md). Validate with [scripts/validate_docs.py](./scripts/validate_docs.py).
9. **Language Compliance**: Default deliverable language is English. When the user's request is written in, or explicitly requests, another language, all Markdown deliverables follow the user's language instead (user override wins). Code identifiers, file paths, UML stereotypes/keywords, and cited source titles always remain in their original form.

## 3. Stepwise Workflow

1. **Scope and Index First (Low-Token Discovery)**:
   Inspect repository layout, build/linker/compiler configs (`Makefile`, `CMakeLists.txt`, `Cargo.toml`, `build.zig`, `*.ld`, `Kconfig`, `package.json`, etc.), and symbol indices before reading full source files. Classify the request into **Mode S**, **Mode M**, or **Mode L**.
2. **Select Applicable Viewpoints and Levels**:
   Map only the viewpoints relevant to the codebase (skip stateless State Machines or high-level-only ABI sections when inapplicable):
   - **Level 0**: System Context, external actors/protocols, CPU privilege/hardware boundaries (`L0.<n>`).
   - **Level 1**: Packages, modules, kernel subsystems, linker sections, virtual/physical address-space maps (`L1.<n>.<m>`).
   - **Level 2**: Structural classifiers (`«struct»`, `«interface»`, `«trait»`, `«component»`), syscalls/IRQs, state machines, primary interaction sequences.
   - **Level 3 .. N-1**: Intermediate structural/behavioral decomposition (`L3`, `L4`, `L5`, ...) — intra-module call graphs, sub-components, concurrency/lock domains, DMA/data pipelines — continuing down as many concrete integer levels as the codebase requires.
   - **Level N (Concrete Integer Leaf Level, e.g., `L3`, `L4`, `L5`, `L6`, `L7`)**: Smallest atomic components — individual function CFGs, basic blocks, branch/loop predicates, ABI struct byte/bitfield layouts, MMIO register maps. Always resolve `N` to the actual numeric depth; never emit literal `LN`.
3. **Load Reference Rules On Demand**:
   - Before structuring or authoring any Markdown deliverable, read [references/markdown-architecture.md](./references/markdown-architecture.md).
   - Before authoring any diagram, read [references/uml-standards.md](./references/uml-standards.md) and [references/diagram-pipeline.md](./references/diagram-pipeline.md).
   - Before using LaTeX math notation in Markdown or a TikZ diagram backend, read [references/latex-integration.md](./references/latex-integration.md) (KaTeX-compatible subset only; TikZ output passes the same validation gate).
   - When the codebase uses any low-level, systems, embedded, kernel, GPU/shader, HDL, or FFI/unmanaged-memory language, read [references/low-level-abi.md](./references/low-level-abi.md).
   - When executing line-by-line, per-function, or non-obvious code walkthroughs, read [references/zero-skip-walkthrough.md](./references/zero-skip-walkthrough.md).
   - Before emitting the Inconsistency Detection Report (Mode M/L, or Mode S when defects surface), read [references/inconsistency-audit.md](./references/inconsistency-audit.md).
4. **Generate, Render, and Validate Diagrams**:
   - Prefer `drawio` CLI (`.drawio` XML) for dense graphs, exact UML shapes, and memory/bitfield grids; use `mmdc` (`.mmd` with monochrome `base` theme + `elk` layout) when Draw.io is unavailable or for clean hierarchical/sequence views; use TikZ/LaTeX (`references/latex-integration.md`) only for math-centric diagrams or when both CLIs are unavailable but the LaTeX toolchain (`pdflatex`/`dvisvgm`) is present. TikZ/LaTeX output must fully comply with `references/diagram-pipeline.md` without exception.
   - Export both `.svg` and high-DPI `.png` (`scale >= 2`).
   - Run the bundled validator instead of reading raw SVG/XML into context:
     ```bash
     python3 scripts/validate_diagram.py path/to/diagram.svg
     ```
   - Inspect the rendered `.png` visually. If the validator or visual check reports any defect, remediate layout/waypoints/splitting and re-run until `PASS` with zero visual defects.
5. **Author and Validate the Split, Hyperlinked Markdown Codemap**:
   In the same pass as the diagrams — never deliver diagrams alone and never collapse the analysis into one monolithic file (Invariant 8) — write the split Markdown hierarchy defined in **Section 5** and [references/markdown-architecture.md](./references/markdown-architecture.md). Reference only diagrams that already passed step 4's validation gate; emit `docs/inconsistency-report.md` per [references/inconsistency-audit.md](./references/inconsistency-audit.md) and `docs/references.md` (when external sources are cited) per [references/zero-skip-walkthrough.md](./references/zero-skip-walkthrough.md) §4. Run [scripts/validate_docs.py](./scripts/validate_docs.py) and fix any reported issue until `PASS`:
   ```bash
   python3 scripts/validate_docs.py <output-root> --mode <S|M|L>
   ```

## 4. Pre-Delivery Quality Gate

- [ ] Narrowest appropriate Execution Mode (`S`, `M`, or `L`) applied without unnecessary token bloat.
- [ ] All generated diagrams conform to UML 2.5.1 monochrome rules (`#000000` on `#FFFFFF`) and contain zero prose explanations.
- [ ] Every diagram passed `python3 scripts/validate_diagram.py` (`PASS`) and visual `.png` inspection with zero overlaps, box-crossings, or occluded arrowheads — including TikZ-produced SVGs.
- [ ] Any LaTeX math in Markdown is restricted to the KaTeX-compatible subset (`references/latex-integration.md` Section 3) with no raw pipes inside math in Markdown tables.
- [ ] Every mathematical and formal expression uses true notation (LaTeX/KaTeX math, true symbols); zero ASCII pseudo-math in delivered output.
- [ ] All LaTeX/TikZ artifacts fully comply with `references/diagram-pipeline.md` (monochrome templates, validation gate, remediation loop).
- [ ] Low-level endpoints, ABI-grounded memory sizes/offsets/padding, and compiler optimization effects documented where applicable.
- [ ] Inconsistency Detection Report emitted in `docs/inconsistency-report.md` (in Mode M/L or whenever defects are found) with clickable source-line hyperlinks and `#inc-xx` anchors.
- [ ] Zero-skip code walkthrough completed in the deepest concrete integer level `docs/L<N>/...` (e.g., `L3`, `L4`, `L5`, `L6`, `L7` — never literal `LN`) with `#L<n>` source hyperlinks and explicit four-part justifications for non-obvious constructs; zero emoticons; all external citations verified, authoritative, and hyperlinked via `docs/references.md`.
- [ ] Split, hierarchical, KISS Markdown codemap delivered per Section 5 and [references/markdown-architecture.md](./references/markdown-architecture.md) — never a single monolithic file, never diagram-only, zero cross-file duplication, zero loss of technical completeness (invariants/edge cases/failure modes preserved), clear reading direction from `README.md`, bidirectional navigation headers, and clickable hyperlinks for every code reference, diagram, cross-view trace, finding, and external citation.
- [ ] Documentation tree passed `python3 scripts/validate_docs.py <output-root> --mode <S|M|L>` (`PASS`) with zero literal `LN` placeholders, zero broken relative links/anchors, zero orphan Markdown or diagram files, and zero missing upward navigation links.
- [ ] Deliverable language complies with Invariant 9 (default English; user language overrides when the request is written in another language).
- [ ] Both `docs/` and `diagrams/` mirror the same level-first, codebase-domain tree using real codebase part names, strict lowercase hyphenated filenames (`L<k>[.<m>]-<viewpoint|artifact>-<entity>.<ext>` for diagrams), diagram sources beside rendered outputs, and all Markdown links resolving cleanly into this exact tree.

## 5. Deliverable Structure

Every file-based run delivers a **split, hierarchically directed Markdown codemap** (`README.md` + `docs/`) mirrored by its validated visual assets (`diagrams/`). **Never collapse Mode S/M/L file deliverables into a single monolithic analysis file**, **never emit a literal `LN/` folder or `LN.*` filename** (always resolve `N` to the real integer depth: `L3`, `L4`, `L5`, `L6`, `L7`, ... down to the smallest atomic component), and never create empty placeholder directories or stub files for inapplicable levels. Full skeletons, splitting triggers, and link syntax live in [references/markdown-architecture.md](./references/markdown-architecture.md).

### 5.1 Split Directory Layout (`docs/` Mirrors `diagrams/`)

Both `docs/` and `diagrams/` follow the same level-first, codebase-domain tree using actual package/subsystem/module names and concrete integer levels (`L0`, `L1`, `L2`, `L3`, `L4`, ... up to the codebase's deepest level `L<N>`):

```text
<output-root>/
├── README.md                                  # Root hub: scope, reading direction, master linked index
├── docs/                                      # Split single-responsibility Markdown docs (omit inapplicable levels)
│   ├── L0/
│   │   └── system-context.md                  # L0: macro system context & boundaries
│   ├── L1/
│   │   ├── subsystems.md                      # L1 index: subsystem topology & address/linker map
│   │   ├── <domain-a>.md                      # Domain A overview + L2 drill-downs
│   │   └── <domain-b>.md                      # Domain B overview + L2 drill-downs
│   ├── L2/
│   │   └── <domain-a>/
│   │       └── <submodule-x>.md               # Classifiers, interfaces, state machines, sequences
│   ├── L3/                                    # Continue numerically (L3, L4, L5, L6, L7...) down to smallest component
│   │   └── <domain-a>/<submodule-x>/
│   │       └── <component>.md                 # Sub-component / concurrency / pipeline decomposition
│   ├── L4/                                    # Example leaf level (use actual integer depth L<N>; NEVER literal 'LN')
│   │   └── <domain-a>/<module>/
│   │       ├── <symbol>.md                    # Zero-skip walkthrough + CFG analysis
│   │       └── abi-<entity>.md                # Optional (low-level): ABI struct/MMIO/memory layouts
│   ├── inconsistency-report.md                # Mode M/L (or Mode S if defects found): INC-xx registry
│   └── references.md                          # Verified external citations (REF-xx); omit if none cited
└── diagrams/                                  # Exact level/domain mirror (sources + .svg + .png side by side)
    ├── L0/
    │   └── L0-1-context-<system>.{drawio,svg,png}
    ├── L1/
    │   ├── <domain-a>/
    │   │   └── L1.1-<viewpoint>-<entity>.{drawio,svg,png}
    │   └── <domain-b>/
    │       └── L1.2-<viewpoint>-<entity>.{drawio,svg,png}
    ├── L2/<domain-a>/<submodule-x>/
    │   └── L2.1-<viewpoint>-<entity>.{drawio,svg,png}
    └── L4/<domain-a>/<module>/                # Matches actual integer leaf level (L3, L4, L5, L6, L7...)
        └── L4.1-<artifact>-<entity>.{drawio,svg,png}   # e.g. cfg-, memlayout-, bitfield-
```

### 5.2 Naming, Splitting, and Hyperlink Rules

- **Concrete Integer Levels (`L0`..`L<N>`)**: Resolve `N` dynamically to the codebase's real decomposition depth (`L3`, `L4`, `L5`, `L6`, `L7`, ...) down to the smallest component/function/basic-block. Literal `LN` folders or filenames are forbidden (`scripts/validate_docs.py` rejects them).
- **Mode Scaling**: Mode S populates `README.md` + `docs/L<N>/<domain>/<module>/<symbol>.md` at its true depth (+ optional `abi-*.md`, `inconsistency-report.md`, `references.md`, `diagrams/L<N>/...`). Mode M populates `README.md` + `L1..L<N>` for the scoped domain + `inconsistency-report.md`. Mode L populates `README.md` + full `L0..L<N>` + cross-cutting reports.
- **File Naming**: Strictly lowercase hyphenated, no spaces, no `v2`/`final` suffixes. Diagram files follow `L<k>[.<m>]-<viewpoint|artifact>-<entity>.<ext>` (where `<k>` is an integer `0, 1, 2, 3, 4, ...`) with `.svg`, `.png`, and source side by side; Markdown files use real codebase entity names (`<domain>.md`, `<submodule>.md`, `<symbol>.md`, `abi-<entity>.md`).
- **KISS Single Responsibility (No Loss of Technical Depth)**: One file owns one abstraction level and one domain/module/symbol (or cross-cutting report). Explain each fact once at its owning level with complete technical rigor and hyperlink everywhere else; zero filler, zero diagram restatement, zero duplicated sections.
- **Mandatory Hyperlink Graph**:
  - `README.md` defines the top-down **Reading Direction** and links every generated doc and diagram (zero orphans).
  - Every non-root `.md` file opens with a compact directional navigation block (`Up` / `Drill-Down` / `Related`).
  - Every code file/symbol/line (`[file:L10-L42](relative/path#L10-L42)`), diagram (`.png` + `.svg`/source), cross-view trace (`L<k-1>` ↔ `L<k>` ↔ `L<k+1>`), defect (`[INC-01](...#inc-01)`), and external authority (`[REF-01](...#ref-01)` → verified URL/DOI) must be a working relative or external Markdown hyperlink. Never hardcode local absolute `file:///` paths inside generated docs.
