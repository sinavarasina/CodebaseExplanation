---
name: codebase-explanation
description: Explains codebases for learning and comprehension, from system architecture (L0) down to individual functions, basic blocks, and ABI memory layouts (L<N>). Produces a split, hyperlinked Markdown codemap with validated monochrome UML 2.5.1 diagrams (Draw.io, Mermaid, TikZ), KaTeX math, zero-skip walkthroughs, and an inconsistency report. Use when explaining, learning, or reverse-engineering code, kernels, or firmware, generating UML codemaps, or inspecting memory/ABI layouts.
version: 2.6.0
license: MIT
---

# CodebaseExplanation — All Files Combined

> Auto-generated from the [`CodebaseExplanation`](https://github.com/sinavarasina/CodebaseExplanation) repository. All file contents are copied **verbatim**, unchanged.
> Each file is preceded by a heading with its original path and wrapped in a code block matching its type.

## Table of Contents

- [`SKILL.md`](#SKILLmd)
- [`CHANGELOG.md`](#CHANGELOGmd)
- [`LICENSE`](#LICENSE)
- [`.gitignore`](#gitignore)
- [`references/diagram-pipeline.md`](#referencesdiagram-pipelinemd)
- [`references/inconsistency-audit.md`](#referencesinconsistency-auditmd)
- [`references/latex-integration.md`](#referenceslatex-integrationmd)
- [`references/low-level-abi.md`](#referenceslow-level-abimd)
- [`references/markdown-architecture.md`](#referencesmarkdown-architecturemd)
- [`references/uml-standards.md`](#referencesuml-standardsmd)
- [`references/zero-skip-walkthrough.md`](#referenceszero-skip-walkthroughmd)
- [`scripts/validate_diagram.py`](#scriptsvalidate_diagrampy)
- [`scripts/validate_docs.py`](#scriptsvalidate_docspy)
- [`tests/test_validators.py`](#teststest_validatorspy)
- [`tests/fixtures/good.drawio`](#testsfixturesgooddrawio)
- [`tests/fixtures/good.svg`](#testsfixturesgoodsvg)

---

<a id="SKILLmd"></a>

## `SKILL.md`

````markdown
---
name: codebase-explanation
description: Explains codebases for learning and comprehension, from system architecture (L0) down to individual functions, basic blocks, and ABI memory layouts (L<N>). Produces a split, hyperlinked Markdown codemap with validated monochrome UML 2.5.1 diagrams (Draw.io, Mermaid, TikZ), KaTeX math, zero-skip walkthroughs, and an inconsistency report. Use when explaining, learning, or reverse-engineering code, kernels, or firmware, generating UML codemaps, or inspecting memory/ABI layouts.
version: 2.6.0
license: MIT
---

# CodebaseExplanation

Goal: make a reader **understand and learn** a codebase, from macro architecture (`L0`) down to atomic functions, control-flow blocks, and ABI memory layouts (`L<N>`), with every claim traceable to source lines.

## 1. Priorities (Apply in This Order)

1. **Learning clarity**: a reader new to the codebase can follow the explanation top-down without outside help.
2. **Technical completeness**: invariants, edge cases, error/cleanup paths, state transitions, concurrency/memory semantics, ABI/compiler effects, and rationale for non-obvious code are never dropped.
3. **Brevity**: remove only filler, diagram restatement, and cross-file duplication.

Token efficiency applies to the **process** (on-demand reference loading, index-first discovery, no re-reading files, validators instead of reading raw SVG/XML). It never shortens or shallows the explanations delivered to the reader.

## 2. Execution Modes

**Default: Mode L.** Switch modes only when the user explicitly asks for one (e.g., "Mode S", "only explain `foo()`", "just this module", "answer briefly in chat").

| Mode | When | Deliverable | References to load |
| :--- | :--- | :--- | :--- |
| **L — Full Codemap** (default) | Any request without an explicit mode change | `README.md` + full `docs/L0..L<N>` + `diagrams/` mirror + `docs/inconsistency-report.md` + `docs/glossary.md` + `docs/references.md` (if sources cited) + ABI/memory maps (if applicable) + zero-skip walkthroughs of key symbols | All applicable, loaded per phase (§4 step 3) |
| **M — Module** | User restricts scope to one subsystem/package/driver/feature | Same structure, scoped to `L1..L<N>` of that domain + scoped inconsistency report + glossary | `markdown-architecture`, `uml-standards`, `diagram-pipeline`, `inconsistency-audit`, + as needed |
| **S — Targeted** | User restricts scope to one function/snippet/line range | `README.md` + `docs/L<N>/<domain>/<module>/<symbol>.md` (+ optional `abi-*.md`, CFG/layout diagram, inconsistency report, glossary) | `markdown-architecture`, `zero-skip-walkthrough`, + as needed |
| **Inline** | User explicitly wants a chat answer without files | Same explanation rules (I3–I7) in the chat reply; no files, no validators | `zero-skip-walkthrough`, + as needed |

`<N>` is always the codebase's real integer depth (`L3`, `L4`, `L5`, …); a literal `LN` folder or filename is forbidden everywhere.

## 3. Invariants

- **I1 — Monochrome UML diagrams**: OMG UML 2.5.1 (ISO/IEC 19505-2), ISO/IEC/IEEE 42010, IEEE Std 1016; `#000000` ink on `#FFFFFF` only. Full visual rules: [uml-standards.md §1](./references/uml-standards.md).
- **I2 — Pure technical diagrams**: no prose, no UML Note boxes, no emoticons inside diagrams. All explanation lives in Markdown.
- **I3 — Validated diagrams**: render via Draw.io, Mermaid, or TikZ; pass `validate_diagram.py` **and** visual PNG inspection before any doc references them ([diagram-pipeline.md](./references/diagram-pipeline.md)).
- **I4 — Didactic technical prose**: objective, precise, and teachable. Explain *why* before *how*; define every domain term on first use and link it to `docs/glossary.md`; ground abstract flows in a concrete traced example (input → state changes → output). No emoticons, no conversational filler, no promotional adjectives, no redundant summaries. Each fact is explained once in its owning file and hyperlinked elsewhere.
- **I5 — Verified authoritative references only**: peer-reviewed published papers, official standards/specs, official docs, or official repository artifacts. Never preprints, blogs, forums, or unverifiable sources ([zero-skip-walkthrough.md §4](./references/zero-skip-walkthrough.md)).
- **I6 — Zero-skip exhaustiveness**: never elide requested code (`...`, "boilerplate omitted"); every non-obvious construct gets the four-part justification ([zero-skip-walkthrough.md §2.3](./references/zero-skip-walkthrough.md)).
- **I7 — True notation**: every mathematical/formal expression in Markdown is KaTeX (`$2^{32} - 1$`, `$a \times b$`, `$x \leq y$`), never ASCII pseudo-math (`2^32 - 1`, `a*b`, `x <= y`). Diagram labels use exact Unicode symbols (`≤`, `≠`, `⊕`, `×`, `«…»`) because renderers do not evaluate KaTeX. Exact source code stays in code spans. KaTeX subset and table escaping: [latex-integration.md §2](./references/latex-integration.md). This invariant is defined only here; references point back to it.
- **I8 — Split, hierarchical, hyperlinked codemap**: never a single monolithic file and never diagrams alone. Level-first `docs/` + mirrored `diagrams/`, bidirectional navigation (`Up` / `Drill-Down` / `Related`), zero orphans, and a clickable link for every source line, diagram, cross-view trace, `INC-xx`, and `REF-xx` ([markdown-architecture.md](./references/markdown-architecture.md)).
- **I9 — Language**: deliverables follow the user's language (default English). Code identifiers, paths, UML keywords, cited titles, and the navigation labels `Up` / `Drill-Down` / `Related` stay verbatim.

## 4. Workflow

`<skill-dir>` is the directory containing this file. Run scripts as `python3 <skill-dir>/scripts/<name>.py`; the working directory is the user's repository.

1. **Locate output**: default `<output-root>` is `<repo>/codemap/`. Ask first if that path already exists with unrelated content or the repository is read-only.
2. **Index before reading (process efficiency)**:
   - Map the tree and build configs first: `git ls-files`, `rg --files`, `Makefile`, `CMakeLists.txt`, `Cargo.toml`, `build.zig`, `*.ld`, `Kconfig`, `package.json`, etc.
   - Locate symbols with `rg -n '<pattern>'` or `ctags -R`, then read only the needed line ranges; never re-read a file already in context.
   - Mode L on large repositories: split independent domains across parallel subagents, each owning `docs/L2+/<domain>/` and `diagrams/L2+/<domain>/`; the coordinator owns `README.md`, `L0`, `L1`, the glossary, and cross-cutting reports.
3. **Load references on demand** (read each once per run):

   | Before… | Read |
   | :--- | :--- |
   | Writing any Markdown | [markdown-architecture.md](./references/markdown-architecture.md) |
   | Drawing any diagram | [uml-standards.md](./references/uml-standards.md), [diagram-pipeline.md](./references/diagram-pipeline.md) |
   | Using KaTeX math or TikZ | [latex-integration.md](./references/latex-integration.md) |
   | Analyzing systems/embedded/kernel/GPU/HDL/FFI code | [low-level-abi.md](./references/low-level-abi.md) |
   | Writing walkthroughs or citing sources | [zero-skip-walkthrough.md](./references/zero-skip-walkthrough.md) |
   | Writing the inconsistency report | [inconsistency-audit.md](./references/inconsistency-audit.md) |

4. **Select viewpoints and levels**: only those that apply (skip state machines for stateless code, ABI maps for managed-only code).
   - `L0`: system context, external actors/protocols, privilege/hardware boundaries.
   - `L1`: packages, subsystems, linker sections, address-space maps.
   - `L2`: classifiers (`«struct»`, `«interface»`, `«trait»`, `«component»`), syscalls/IRQs, state machines, primary sequences.
   - `L3 … L<N-1>`: intra-module call graphs, sub-components, lock domains, data pipelines.
   - `L<N>`: function CFGs, basic blocks, predicates, struct byte/bitfield layouts, MMIO register maps.
5. **Render and validate diagrams** per [diagram-pipeline.md](./references/diagram-pipeline.md): `python3 <skill-dir>/scripts/validate_diagram.py <file.svg|file.drawio>`, then inspect the PNG; fix and re-run until `PASS`.
6. **Write the codemap** per [markdown-architecture.md](./references/markdown-architecture.md), referencing only validated diagrams, then run `python3 <skill-dir>/scripts/validate_docs.py <output-root> --mode <L|M|S>` and fix until `PASS`.
7. **Reply to the user** (chat, in the user's language, friendly and brief): what was analyzed, the link to `<output-root>/README.md`, the suggested starting point for learning, notable `INC-xx` findings, validator results, and any skipped tool or assumption.

If no diagram renderer is installed, deliver the Markdown codemap without diagrams, state which tools were missing, and never emit an unvalidated diagram.

## 5. Pre-Delivery Quality Gate

- [ ] Mode L applied unless the user explicitly chose another mode.
- [ ] A newcomer can follow `README.md` → `L0` → … → `L<N>`: terms defined via glossary, *why* before *how*, concrete traced examples (I4).
- [ ] Technical completeness preserved: invariants, edge cases, error/cleanup paths, concurrency/ABI effects (§1).
- [ ] Every diagram: monochrome, prose-free, `validate_diagram.py` `PASS`, visual PNG check clean (I1–I3).
- [ ] Zero-skip walkthroughs with `#L<n>` source links and four-part justifications (I6).
- [ ] True notation everywhere: KaTeX in Markdown, Unicode in diagram labels (I7).
- [ ] Low-level targets: ABI anchored, offsets/padding/compiler effects documented ([low-level-abi.md](./references/low-level-abi.md)).
- [ ] `validate_docs.py` `PASS` (structure, links, anchors, line ranges, orphans, naming, diagram sets) (I8); citations verified (I5); language per I9.

## 6. Deliverable Structure (Summary)

```text
<output-root>/
├── README.md                 # Hub: scope, learning path (reading direction), prerequisites, master index
├── docs/
│   ├── L0/ … L<N>/           # One file = one level + one scope; real codebase names, lowercase-hyphenated
│   ├── glossary.md           # Domain terms, acronyms, and concepts linked from first use
│   ├── inconsistency-report.md
│   └── references.md         # Only when external sources are cited
└── diagrams/L0/ … L<N>/      # Mirrors docs/; L<k>[.<m>]-<viewpoint>-<entity>.{drawio|mmd|tex,svg,png}
```

Full tree, splitting rules, skeletons, and link syntax: [markdown-architecture.md](./references/markdown-architecture.md).
````

<a id="CHANGELOGmd"></a>

## `CHANGELOG.md`

```markdown
# Changelog

## 2.6.0 — 2026-12-18

### Changed
- **Mode L (Full Codemap) is the default.** Mode M, Mode S, and the new Inline mode apply only when the user explicitly asks for them.
- **Learning-first priorities**: learning clarity > technical completeness > brevity. Token efficiency applies only to the process (index-first discovery, on-demand references, validators), never to explanation depth.
- Deliverables add a learning path and prerequisites in `README.md`, `docs/glossary.md`, worked traces in behavioral and leaf docs, and *why before how* ordering.
- Invariants renamed `I1`–`I9`, each defined once. References point back instead of restating them (about 30% fewer instruction tokens per run).
- Diagram naming unified to `L<k>[.<m>]-…` (`L0.1-context-…` replaces `L0-1-…`).
- Stroke weights unified in `uml-standards.md` §1 across Draw.io, Mermaid, and TikZ. TikZ template gains rounded `state` and UML arrow styles.
- Scripts are invoked as `python3 <skill-dir>/scripts/…`. Default output root is `<repo>/codemap/`.
- Draw.io SVG export requires `--svg-theme light` (the default `auto` emits `light-dark()` dark-mode colors). Mermaid template uses `htmlLabels: false`.

### Fixed
- `validate_diagram.py`: compressed `.drawio` files passed vacuously. Multi-page files mixed pages. CSS-class-styled SVG (Mermaid) skipped geometry. `<foreignObject>` and Draw.io HTML labels skipped notation and color checks. Container-relative waypoints and `exitX/entryX` ports were ignored. Only `translate` transforms were applied. Multi-subpath paths created bridging segments.
- `validate_docs.py`: GFM slugs dropped intra-word underscores (`alloc_page` → `allocpage`). `Related` links satisfied the `Up` navigation check.

### Added
- `validate_diagram.py`: `EMPTY_DIAGRAM`, `UNREADABLE_DIAGRAM`, `light-dark()` resolution, `!=` and `<<stereotype>>` notation checks, `NO_GEOMETRY` warning.
- `validate_docs.py`: `BAD_FILENAME`, `LEVEL_MISMATCH`, `INCOMPLETE_DIAGRAM_SET`, mode-specific `EXPECTED_FILE` warnings.
- `tests/`: stdlib `unittest` regression suite with real Draw.io 29 fixtures (`python3 -m unittest discover -s tests`).
- `LICENSE` (MIT).
```

<a id="LICENSE"></a>

## `LICENSE`

```text
MIT License

Copyright (c) 2026 Varasina Farmadani

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

<a id="gitignore"></a>

## `.gitignore`

```text
__pycache__/
```

<a id="referencesdiagram-pipelinemd"></a>

## `references/diagram-pipeline.md`

````markdown
# Diagram Generation, Rendering, and Validation Pipeline

Load before generating or validating any diagram. Visual rules (colors, stroke weights, fonts, corners, allowed content) are defined only in `uml-standards.md` §1.

## 1. Tool Detection and Selection

```bash
command -v drawio || command -v draw.io      # preferred
command -v mmdc                              # Mermaid CLI
command -v pdflatex || command -v lualatex   # TikZ (see latex-integration.md)
```

- **Draw.io (`.drawio`)**: preferred for dense graphs, exact UML shapes and arrowheads, explicit ports and waypoints, and all memory/register bitfield grids.
- **Mermaid (`.mmd`)**: for clean hierarchical, sequence, or state views when Draw.io is unavailable, or when the result passes validation with zero defects.
- **TikZ**: only for math-centric diagrams or when neither CLI exists ([latex-integration.md §3](./latex-integration.md)).
- **None available**: deliver Markdown without diagrams and state which tools were missing (`SKILL.md` §4). Never emit an unvalidated diagram.

## 2. Backend Templates

### 2.1 Draw.io

- **File**: save uncompressed XML and set `background="#FFFFFF"` on `<mxGraphModel>`.
- **Structural vertex**: `rounded=0;html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor=#000000;fontColor=#000000;strokeWidth=1.5;`
- **Action / state**: same, with `rounded=1;arcSize=12;`
- **Edge**: `edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#000000;fontColor=#000000;strokeWidth=1;labelBackgroundColor=#FFFFFF;jumpStyle=arc;jumpSize=6;`
- **UML arrowheads**:
  - Generalization `endArrow=block;endFill=0;`; Realization adds `dashed=1;`
  - Composition `startArrow=diamondThin;startFill=1;`; Aggregation `startFill=0;`
  - Dependency / Return `endArrow=open;endFill=0;dashed=1;`; Async / Control flow `endArrow=open;endFill=0;`
  - Synchronous call `endArrow=block;endFill=1;`
- **Separated tracks**: when edges share a face or channel, give each distinct `exitX/exitY/entryX/entryY` ports and explicit `<Array as="points">` waypoints with ≥ 16 px corridor separation. The validator reads ports and waypoints, including those of edges nested in containers.

### 2.2 Mermaid

```mermaid
%%{init: {
  "theme": "base",
  "flowchart": { "curve": "linear", "nodeSpacing": 60, "rankSpacing": 70, "htmlLabels": false },
  "themeVariables": {
    "primaryColor": "#FFFFFF", "primaryTextColor": "#000000", "primaryBorderColor": "#000000",
    "lineColor": "#000000", "secondaryColor": "#FFFFFF", "tertiaryColor": "#FFFFFF",
    "background": "#FFFFFF", "mainBkg": "#FFFFFF", "nodeBorder": "#000000",
    "clusterBkg": "#FFFFFF", "clusterBorder": "#000000", "titleColor": "#000000",
    "edgeLabelBackground": "#FFFFFF", "actorBkg": "#FFFFFF", "actorBorder": "#000000",
    "actorTextColor": "#000000", "signalColor": "#000000", "signalTextColor": "#000000",
    "labelBoxBkgColor": "#FFFFFF", "labelBoxBorderColor": "#000000", "labelTextColor": "#000000",
    "stateBkg": "#FFFFFF", "stateLabelColor": "#000000", "transitionColor": "#000000",
    "transitionLabelColor": "#000000", "fontFamily": "DejaVu Sans, Arial, sans-serif"
  }
}}%%
```

- `"curve": "linear"` produces straight segments that the validator can measure. Curved edges are reported as `SKIPPED_CURVES`.
- `"htmlLabels": false` produces SVG `<text>` labels. HTML labels are also checked, but plain text renders consistently.
- The `elk` layout (`"layout": "elk"` in the config passed with `-c`) requires `@mermaid-js/layout-elk` in Mermaid v11+. Use it when the default layout produces crossings.

## 3. Rendering

Export both `.svg` (for the geometric validator) and `.png` at scale ≥ 2 (for visual inspection):

```bash
# Draw.io: --svg-theme light is required; the default "auto" emits light-dark() dark-mode colors
drawio --export --format svg --svg-theme light --border 20 --output d.svg d.drawio
drawio --export --format png --scale 2 --border 20 --output d.png d.drawio
#   headless Linux: append --no-sandbox, or wrap with xvfb-run -a

# Mermaid
mmdc -i d.mmd -o d.svg -b white
mmdc -i d.mmd -o d.png -b white -s 2
```

## 4. Validation Gate

```bash
python3 <skill-dir>/scripts/validate_diagram.py d.drawio d.svg
```

Read only the compact `FAIL` lines. Never read raw SVG or XML into context.

| Code | Meaning |
| :--- | :--- |
| `OVERLAP_BOX` / `CLEARANCE_BOX` | Boxes intersect, or are < 24 px apart without touching (touching grid cells are exempt; text-only labels are exempt from clearance only) |
| `EDGE_CROSSES_BOX` | Edge segment passes through a non-endpoint, non-enclosing box |
| `OVERLAP_EDGE` / `CLEARANCE_EDGE` | Collinear same-direction overlap, or parallel edges < 16 px apart (sequence request/return pairs count) |
| `NON_MONOCHROME` | Color outside black/white in attributes, inline style, CSS, Draw.io HTML labels, or `light-dark()` |
| `FORBIDDEN_NOTE_BOX` / `FORBIDDEN_SHADOW` / `FORBIDDEN_GRADIENT` | Violates I2 or I1 |
| `ASCII_MATH` | `<=`, `>=`, `!=`, `2^n`, or `<<stereotype>>` in a label (the message gives the Unicode replacement) |
| `EMPTY_DIAGRAM` / `UNREADABLE_DIAGRAM` | No cells, or a compressed page that failed to inflate |
| `WARN: SKIPPED_CURVES` / `WARN: NO_GEOMETRY` | Geometry not measurable; inspect the PNG more closely |

Supported inputs: compressed and multi-page `.drawio` files (each page validated separately), CSS-class-styled SVG (Mermaid), and all SVG transforms.

Then inspect the PNG for what the script cannot measure:

1. Arrowheads are sharp, correctly oriented, and the correct UML type (`uml-standards.md` §2.3).
2. No arrowhead, label, stereotype, multiplicity, or hex offset is occluded.
3. Text is crisp, margins are not clipped, and parallel edges are visibly separated.
4. The diagram contains no prose and every label uses true notation (I2, I7).

## 5. Remediation Loop

1. Use the failing IDs and coordinates from the validator, or the defect seen in the PNG.
2. Fix it: increase spacing, flip orientation (`TB` ↔ `LR`), add ports and waypoints, switch Mermaid to `elk`, migrate to Draw.io, or split views over ~15–20 nodes into sub-diagrams (`L2.1`, `L2.2`).
3. Re-render and re-validate until `PASS` with a clean visual check.
````

<a id="referencesinconsistency-auditmd"></a>

## `references/inconsistency-audit.md`

```markdown
# Inconsistency Detection Audit Protocol

Load in Mode L (default) and Mode M, and in Mode S/Inline whenever an inconsistency surfaces.

## 1. Mandatory Audit Categories

Cross-check implementation against architecture, target ABI, hardware/OS contracts, concurrency invariants, and documentation:

1. **ABI & Memory Layout**:
   - Struct size, field offset, alignment, or signedness mismatches across FFI, syscall, IPC, GPU (`std140`/`std430`), or assembly boundaries.
   - Taking aligned references/pointers to fields of `packed` structs (Undefined Behavior in C/C++/Rust/Zig).
   - Uninitialized internal/tail padding bytes copied across kernel-to-user, DMA, disk, or network boundaries (information leak or nondeterministic hashing).
   - Data-model width portability bugs (`long`/`size_t`/`usize` across LP64, LLP64, ILP32) or host vs. wire/device endianness mismatches.
2. **Address, Linker, & Hardware**:
   - Overlapping virtual/physical memory regions, misaligned page/section boundaries, or linker script symbols contradicting source declarations.
   - Hardcoded MMIO base addresses, register offsets, or bitmasks diverging from headers, device trees, or datasheets.
   - Missing `volatile`, missing memory/compiler barriers, or missing cache maintenance on MMIO, DMA descriptors, or ISR-shared state.
3. **Concurrency, Atomicity, & Cache**:
   - Lock-ordering inversions (deadlock), sleeping/blocking while holding spinlocks, or acquiring non-IRQ-safe locks inside interrupt handlers.
   - Insufficient atomic memory ordering (e.g., `Relaxed` where `Acquire`/`Release` or `SeqCst` is required to synchronize dependent data).
   - False sharing of independently mutated hot atomic fields inside the same cache line.
4. **Control-Flow, Safety, & Contracts**:
   - Dead/unreachable branches, silent integer overflow/underflow or narrowing truncation, unchecked return values or dropped `errno`/status bits, resource/lock/FD/memory leaks on error paths.
   - Contradictions between source comments/docstrings/specs and actual compiled/runtime behavior.
   - Cross-level architectural drift (cyclic dependencies, layering inversions, interface-implementation mismatches).

## 2. Severity Classification

- **`CRITICAL`**: Immediate Undefined Behavior, memory corruption, privilege escalation, kernel panic, deadlock, data race, or ABI breakage.
- **`HIGH`**: Conditional UB/data corruption, information leak via padding/MMIO, error-path resource leak, or cross-target portability failure.
- **`MEDIUM`**: Performance/cache pathology (false sharing), non-fatal contract drift, dead code masking intent, or missing defensive validation.
- **`LOW`**: Minor documentation-vs-code divergence or non-breaking architectural layering inconsistency.

## 3. Report Format (`docs/inconsistency-report.md`)

Emit the report in `docs/inconsistency-report.md` with `> **Up**: [Codemap Root](../README.md)`. Always include a summary table followed by `### INC-xx` evidence subsections (exact heading text guarantees `#inc-xx` anchors for cross-linking from overview, walkthrough, and ABI docs). If zero inconsistencies are found, explicitly list the audit categories checked (with hyperlinks to audited docs/files) and state that zero defects were detected.

| ID | Severity | Category | Location | Summary of Inconsistency |
| :--- | :--- | :--- | :--- | :--- |
| [`INC-01`](#inc-01) | `CRITICAL` | ABI / Memory | [`path/to/file:120`](../../path/to/file#L120) | Exact one-line factual statement |

For each `### INC-xx`:
- **Location**: Clickable relative source hyperlink(s) (`#L<n>` or `#L<start>-L<end>`).
- **Observed Evidence**: Exact symbols, hex offsets, flags, or control paths in conflict (source-linked).
- **Technical Mechanism & Impact**: Concrete failure mode.
- **Verification Basis**: State whether proven statically from code/ABI rules or conditional on specific compiler/target flags (link `[REF-xx](references.md#ref-xx)` when citing an external spec).
- **Related Analysis**: Relative hyperlink(s) to the owning `L1`/`L2`/`L<N>` doc(s).

Derived expressions (offsets, bounds, sizes) follow I7. Write each finding so a learner understands it: state what the code assumes, what actually happens, and a concrete triggering input or sequence where possible.
```

<a id="referenceslatex-integrationmd"></a>

## `references/latex-integration.md`

````markdown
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
````

<a id="referenceslow-level-abimd"></a>

## `references/low-level-abi.md`

```markdown
# Low-Level Systems, Kernel, OS, Memory Layout, and ABI Analysis

Load whenever analyzing any low-level, systems, hardware-adjacent, or ABI-sensitive code.

## 1. Covered Languages and Domains

Apply these rules across **all** low-level and ABI-sensitive languages and artifacts, including:
- **Systems & Compiled Native Languages**: C, C++, Rust, Zig, Odin, Nim, D, Ada/SPARK, Fortran, Hare, C3, V, Objective-C/C++, Swift (low-level/unsafe).
- **Assembly & Machine-Level Code**: x86/x86_64, ARM/AArch64, RISC-V, MIPS, PowerPC, AVR, Xtensa, MSP430, WebAssembly text/binary (WAT/WASM linear memory), eBPF bytecode/C.
- **GPU, Shader, & Accelerator Kernels**: CUDA, HIP, OpenCL C, Metal Shading Language (MSL), WGSL, GLSL, HLSL, SYCL, SPIR-V, PTX (covering `std140`/`std430`/scalar buffer layouts, warp/wavefront alignment, shared/local memory bank conflicts).
- **Hardware, Firmware, & OS Infrastructure**: Verilog, SystemVerilog, VHDL, Chisel, Linker Scripts (`.ld`/`.lds`), Device Tree (`.dts`/`.dtsi`), Kconfig, ACPI ASL, Bootloaders, RTOS/OS Kernels, Hypervisors, Device Drivers.
- **FFI & Unmanaged-Memory Layers in Higher-Level Languages**: Go (`unsafe`, `cgo`), C# (`unsafe`, `StructLayout`, `Marshal`), Java (Panama FFM, JNI), Python (`ctypes`, `cffi`, C-API, `struct`), LuaJIT FFI, Node/Deno/Bun N-API/FFI.

## 2. Target Architecture and ABI Anchoring (Mandatory First Step)

Never state type sizes, offsets, or calling conventions without anchoring to an explicit target ABI:
1. Extract build/target metadata from repository files (`Makefile`, `CMakeLists.txt`, `Cargo.toml`, `.cargo/config.toml`, `build.zig`, `meson.build`, `Kconfig`, `.ld` scripts, compiler flags) and link each consulted file via a clickable relative hyperlink.
2. State explicitly:
   - **ISA & Pointer Width**: e.g., `x86_64` (LP64 / LLP64), `aarch64` (LP64), `riscv32` / `riscv64`, `xtensa-esp32` (ILP32), `wasm32`, `ptx64`.
   - **Endianness**: Little-endian or big-endian (plus wire/device endianness if distinct).
   - **ABI Specification**: e.g., System V AMD64 ABI, AAPCS64, RISC-V psABI, Windows x64 ABI, Itanium C++ ABI, MSVC C++ ABI, GPU `std140`/`std430`.
   - **Active Optimization & Codegen Flags**: e.g., `-O0`/`-O2`/`-O3`/`-Os`/`-Oz`, `-flto`, `-fno-strict-aliasing`, `-fpack-struct`, `-march=...`, `-C target-cpu=...`.
3. If the repository omits target/ABI metadata, state the assumed ABI explicitly as an assumption.

## 3. Hardware, Kernel, OS, and Address-Space Endpoints

1. **Address-Space & Linker Layout**:
   - Map virtual and physical address ranges (`0x... - 0x...`), region sizes, alignment, page sizes (`4 KiB`, `2 MiB`, `1 GiB`), cache/memory attributes (WB, WT, WC, UC/Device), and permissions (`R`, `W`, `X`, User/Supervisor/Hypervisor).
   - Map linker sections (`.text`, `.rodata`, `.data`, `.bss`, `.init`, `.percpu`, `.eh_frame`, DMA pools, stack/heap/guard pages) to runtime addresses.
2. **MMIO, Register Maps, and DMA Endpoints**:
   - Document peripheral base addresses, register offsets, access widths (`8/16/32/64-bit`), access modes (`RO`, `WO`, `RW`, `RW1C`, `W1S`), bitfield slices (`[hi:lo]`), reset values, `volatile` qualification, and required barriers (`mfence`/`lfence`/`sfence`, `dsb`/`dmb`/`isb`, `fence`) or cache flush/invalidate operations.
3. **Privilege, Interrupt, Trap, and Syscall Boundaries**:
   - Document privilege levels (Ring 0–3, EL0–EL3, M/S/U-mode), vector tables (IVT/IDT/VBAR/mtvec/stvec), IRQ/exception dispatch paths, syscall numbers and register calling conventions, and saved trap/context-switch register frames.

## 4. ABI Memory Layout and Compiler Optimization Analysis

### 4.1 Exact Composite Type Layout Table

For every critical `struct`, `union`, `enum`/tagged union, `class`, GPU buffer block, or FFI/wire/MMIO type, write `docs/L<N>/<domain>/<module>/abi-<entity>.md` (`markdown-architecture.md` §5.4). Link the source declarations, the byte-offset diagrams, and related `INC-xx` findings. Begin with one paragraph on why the layout matters, e.g. which boundary it crosses (syscall, DMA, wire, GPU) and what breaks if it changes. Then compute and report:
- Explicit representation modifiers (`#[repr(C)]`, `#[repr(Rust)]`, `#[repr(packed)]`, `#[repr(align(N))]`, `extern struct`, `packed struct`, `__attribute__((packed/aligned))`, `#pragma pack`, `alignas(N)`, `[StructLayout(LayoutKind.Explicit)]`, `layout(std430)`).
- Per-field **hex & decimal offset**, **size**, **alignment**, and **explicit internal padding** (`[PAD: N B]`).
- **Tail padding**, **total `sizeof`**, **total `alignof`**, hidden metadata (`vptr`, discriminant tag, fat pointer `(ptr, len/vtable)`, GC/object header), and **cache-line footprint** (e.g., 64B cache lines and false-sharing boundaries).
- **Derivation (I7)**: show how each offset and padding value follows from the alignment rules, as KaTeX (e.g., `$\texttt{sizeof}(\texttt{S}) = 24\,\text{bytes}$`). This lets the reader reproduce the layout instead of just reading it. Hex addresses and field names stay in code spans.

| Offset (Hex) | Offset (Dec) | Field / Padding | Type | Size (B) | Align (B) | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `+0x00` | `0` | `<field_a>` | `<type>` | `<n>` | `<a_n>` | Cache line 0 |
| `+0x..` | `..` | `[INTERNAL PADDING]` | — | `<p>` | — | Alignment gap |

### 4.2 Language-Specific Representation Rules

- **C / C++**: Standard-layout vs. non-standard-layout, `vptr` placement, virtual base offsets, Empty Base Optimization (EBO) / `[[no_unique_address]]`, strict aliasing (TBAA), implementation-defined bitfield packing order.
- **Rust**: `repr(Rust)` field reordering, niche optimization (`Option<NonNull<T>>`, `Option<&T>`, `NonZero*`), Zero-Sized Types (ZSTs), unsized fat pointers, `UnsafeCell` / `MaybeUninit` invariants.
- **Zig / Odin / Nim / D / Ada / Hare / C3**: Distinguish default layout vs. `extern struct` / `packed struct` (bit-packed in Zig) / `C` ABI records / Ada representation clauses (`for T use record ... at ... range ...`).
- **GPU Shaders (CUDA/HIP/OpenCL/MSL/WGSL/GLSL/HLSL)**: `std140` vs. `std430` vs. scalar block alignment (e.g., `vec3` 16-byte alignment trap), shared-memory stride/bank conflicts, coalesced global memory access patterns.
- **FFI / Managed Interop**: Pinning/GC relocation hazards, marshaling copies vs. zero-copy views, `usize`/`size_t`/`c_long` width portability.

### 4.3 Compiler Optimization Effects

Document how active optimization passes affect correctness, layout, and execution:
- **Memory & Ordering**: Dead-Store Elimination (e.g., stripping secret zeroization without `explicit_bzero`/`volatile_set`), load/store hoisting or tearing across threads/ISRs without atomics or `volatile`, strict-aliasing miscompilations.
- **Control & Call Frame**: Inlining, Tail-Call Optimization (TCO), stack-frame elision, RVO/NRVO, devirtualization, branchless `cmov` lowering, loop unrolling, auto-vectorization (SIMD alignment requirements), LTO cross-TU inlining.
- **Hardware/ABI Traps**: Unaligned load/store faults or UB on packed structs, red-zone clobbering in kernel/interrupt handlers (`-mno-red-zone`), FPU/SIMD register clobbering in kernel mode (`-mgeneral-regs-only`).

### 4.4 Monochrome Low-Level Diagrams

Render address-space maps, struct byte-offset grids, and register bitfield diagrams in strict `#000000` on `#FFFFFF` (Draw.io strongly preferred for proportional byte/bit grids), labeling exact hex addresses/offsets, field widths, explicit `[PADDING: N B]` cells, and cache-line or page boundaries.
```

<a id="referencesmarkdown-architecturemd"></a>

## `references/markdown-architecture.md`

````markdown
# Markdown Codemap Architecture, Didactic Narrative, and Hyperlink Contract

Load before structuring or writing any Markdown deliverable. Invariants are defined in `SKILL.md` §3 (I1–I9). Mode scope is defined in `SKILL.md` §2. This file defines layout, narrative, links, and skeletons.

## 1. Splitting Rules

1. **One file = one level + one scope**: never merge abstraction levels or distinct domains in one file.
2. **Concrete integer levels**: `L0`, `L1`, … down to the real leaf depth `L<N>`. Shallow libraries may end at `L3`; kernels and large services continue to `L5`–`L7`.
3. **Root hub only**: `README.md` holds scope, learning path, prerequisites, and the master index. Walkthroughs, ABI tables, and findings never go in it.
4. **Cross-cutting files**: `docs/glossary.md`, `docs/inconsistency-report.md`, and `docs/references.md` (omit if no citations). Other docs link to their anchors instead of repeating content.
5. **Leaf granularity**: in `docs/L<N>/<domain>/<module>/`, write one `<symbol>.md` per complex function or cohesive group (at most 3 tightly coupled helpers), plus a sibling `abi-<entity>.md` for layouts.
6. **No empty shells**: create only applicable levels and files; no placeholders.
7. **Optional `index.md`**: only when a `docs/L<k>/<domain>/` folder has 3 or more files.

## 2. Directory Tree

`docs/` and `diagrams/` mirror the same level-first, domain tree using real codebase names. Filenames are lowercase-hyphenated with no spaces and no `v2`/`final` suffixes.

```text
<output-root>/
├── README.md                                   # Hub: scope, learning path, prerequisites, master index
├── docs/
│   ├── L0/system-context.md                    # Actors, external protocols, privilege/hardware boundaries
│   ├── L1/
│   │   ├── subsystems.md                       # Subsystem topology, cross-domain flow, address/linker map
│   │   └── <domain>.md                         # Domain responsibilities, contracts, L2 drill-downs
│   ├── L2/<domain>/<submodule>.md              # Classifiers, interfaces, state machines, primary sequences
│   ├── L3/<domain>/<submodule>/<component>.md  # Call chains, sub-components, lock/DMA pipelines (repeat to L<N-1>)
│   ├── L<N>/<domain>/<module>/
│   │   ├── <symbol>.md                         # Zero-skip walkthrough, worked trace, CFG mapping
│   │   └── abi-<entity>.md                     # Low-level only: offsets, padding, MMIO, compiler effects
│   ├── glossary.md                             # Terms, acronyms, concepts (anchor per term)
│   ├── inconsistency-report.md                 # INC-xx registry
│   └── references.md                           # REF-xx registry (only when sources cited)
└── diagrams/
    ├── L0/L0.1-context-<system>.{drawio,svg,png}
    ├── L1/<domain>/L1.1-<viewpoint>-<entity>.{drawio,svg,png}
    ├── L2/<domain>/<submodule>/L2.1-<viewpoint>-<entity>.{drawio,svg,png}
    └── L<N>/<domain>/<module>/L<N>.1-<artifact>-<entity>.{drawio,svg,png}   # cfg-, memlayout-, bitfield-
```

Diagram names follow `L<k>[.<m>]-<viewpoint|artifact>-<entity>.<ext>`. `<k>` equals the `diagrams/L<k>/` folder. Source (`.drawio`/`.mmd`/`.tex`), `.svg`, and `.png` sit side by side.

## 3. Didactic Narrative (I4)

The reader is learning the codebase. Explanations must be understandable on first read, without sacrificing technical precision.

### 3.1 Required

- **Learning path**: `README.md` lists the recommended reading order with a one-line "what you will learn" note per stop, plus prerequisites (languages, concepts, tools) linked to the glossary or authoritative references.
- **Why before how**: each document opens its analysis with the problem the component solves and its role in the parent level, then describes mechanics.
- **Terms on first use**: link each domain term or acronym to `docs/glossary.md#<term>` the first time it appears in a file.
- **Concrete traced example**: every L2+ behavioral doc and every leaf walkthrough includes at least one worked trace, i.e. a concrete input followed step by step through the relevant code with state changes, ending in the output or effect. Use a table when states are tabular.
- **Full technical mechanics at the owning level**: what it does, how control and data flow across boundaries, which pre/postconditions, invariants, locks, and memory orderings govern it, how errors and edge cases propagate, and why non-obvious mechanisms exist.
- **Viewpoint framing (ISO/IEC/IEEE 42010)** for every doc with diagrams: viewpoint name, concerns addressed, and a hyperlinked cross-view correspondence (`L<k-1>` ↔ `L<k>` ↔ `L<k+1>`).
- **Design entity attributes (IEEE Std 1016)** where applicable: identification, type, purpose, dependencies, interface contract, resources (memory, registers, locks, FDs), processing/data invariants, failure modes.

### 3.2 Omitted

- Restating labels already legible in a diagram. Explain semantics, contracts, and behavior instead.
- Copying an explanation into a second file. Link to its owner with a one-line contextual pointer.
- Filler ("In this document we explore…", "As shown above…"), promotional adjectives, end-of-file recaps.

## 4. Hyperlink Contract

Every structural relation, code location, diagram, term, defect, and citation is a clickable link: relative for local targets, `https://` for external ones. Plain "see L2", "see `foo.c:42`", or "see INC-01" is a violation. Never use `file:///` or absolute local paths.

### 4.1 Link Classes

1. **Navigation header** directly under `# Title` in every non-root doc. The labels `Up`, `Drill-Down`, and `Related` stay in English (I9) because `validate_docs.py` reads the `Up` line. Example for `docs/L2/mm/page-alloc.md`:
   ```markdown
   > **Up**: [Codemap Root](../../../README.md) / [L1: Subsystems](../../L1/subsystems.md) / [L1: `mm`](../../L1/mm.md)
   > **Drill-Down**: [`alloc_pages()`](../../L4/mm/page-alloc/alloc-pages.md) · [`free_pages()`](../../L4/mm/page-alloc/free-pages.md)
   > **Related**: [Glossary: buddy allocator](../../glossary.md#buddy-allocator) · [INC-01](../../inconsistency-report.md#inc-01)
   ```
   Omit `Drill-Down` on leaf docs and omit any inapplicable `Related` item.
2. **Source links** use paths relative to the current file, with `#L<n>` or `#L<start>-L<end>`:
   `` [`alloc_page()` (`src/mm/page.c:42-98`)](../../../../src/mm/page.c#L42-L98) ``
3. **Diagrams**: embed the validated PNG, then link the SVG and source:
   ```markdown
   ![L1.1 Kernel dependencies](../../diagrams/L1/kernel/L1.1-dependency-kernel.png)
   *Assets: [SVG](../../diagrams/L1/kernel/L1.1-dependency-kernel.svg) · [Source](../../diagrams/L1/kernel/L1.1-dependency-kernel.drawio)*
   ```
4. **Cross-view tables** link each entity to its parent doc, child doc, and defining source lines.
5. **Anchors**: use exact headings `### INC-01`, `### REF-01`, and `### <term>` in their registries (GFM slugs `#inc-01`, `#ref-01`, `#<term>`). `REF-xx` entries carry a verified URL/DOI and `Used In` back-links.

### 4.2 Graph Integrity

- Every doc and every rendered diagram is reachable from `README.md`.
- Every non-root doc has an `Up` link to `README.md` or a higher level.
- Every relative path, heading anchor, and line range resolves.

## 5. Skeletons

Paths in the examples assume the file location shown in each heading. Omit optional blocks when they do not apply.

### 5.1 `README.md`
```markdown
# <System> — Codemap (Mode <L|M|S>)

- **Scope**: [`<repo-or-target>`](../)
- **Target ABI / Toolchain**: `<ISA, endianness, ABI, flags>`   <!-- low-level only -->

## 1. Learning Path
1. [L0: System Context](docs/L0/system-context.md): what the system is and who talks to it.
2. [L1: Subsystems](docs/L1/subsystems.md): how responsibilities are divided.
3. … down to `L<N>`, then [Inconsistency Report](docs/inconsistency-report.md).

## 2. Prerequisites
Concepts and tools the reader should know, each linked to [Glossary](docs/glossary.md) entries or verified references.

## 3. Documentation Map
| Level | Scope | Document | Key Source Entry Points |
| :--- | :--- | :--- | :--- |

## 4. Diagram Index
| ID | Viewpoint | Asset | Analyzed In |
| :--- | :--- | :--- | :--- |
| `L0.1` | System Context | [PNG](diagrams/L0/L0.1-context-sys.png) · [SVG](diagrams/L0/L0.1-context-sys.svg) | [System Context](docs/L0/system-context.md#2-diagrams-and-analysis) |
```

### 5.2 Level Document (`docs/L<k>/…`, `k < N`)
```markdown
# L<k>: <Entity>

> **Up**: … · **Drill-Down**: … · **Related**: …   <!-- one line each, as in §4.1 -->

## 1. Purpose and Context
Problem solved, role in the parent level, viewpoint framing, and cross-view correspondence table.

## 2. Diagrams and Analysis
Per diagram: embedded PNG + asset links, then contracts, control/data flow, and invariants.

## 3. Worked Example
Concrete scenario traced across the components at this level.

## 4. Components and Interfaces
IEEE 1016 attributes, failure modes, and source-linked symbols with drill-down links.
```

### 5.3 Leaf Walkthrough (`docs/L<N>/<domain>/<module>/<symbol>.md`)
```markdown
# L<N>: `<symbol>` Walkthrough

> **Up**: [Codemap Root](../../../../README.md) / [L<N-1>: `<parent>`](../../../L<N-1>/<domain>/<parent>.md)
> **Related**: [ABI Layout](abi-<entity>.md) · [INC-01](../../../inconsistency-report.md#inc-01)

- **Definition**: [`<file>:<start>-<end>`](../../../../../<path>#L<start>-L<end>)
- **Purpose**: why this symbol exists and who calls it (linked).
- **Signature and Contract**: signature, preconditions, postconditions, side effects, callers/callees.

## 1. Control-Flow Diagram          <!-- optional -->
## 2. Worked Trace
Concrete input followed line by line with state changes (table).
## 3. Zero-Skip Walkthrough
Per `zero-skip-walkthrough.md`, with `#L<n>` links and four-part justifications.
```

### 5.4 ABI Layout (`docs/L<N>/<domain>/<module>/abi-<entity>.md`)
Navigation header, target ABI (linked `REF-xx`), source links to type definitions, optional layout diagram, then offset/size/alignment/padding tables and compiler effects per `low-level-abi.md` §4.

### 5.5 Cross-Cutting Docs
- `glossary.md`: `Up: [Codemap Root](../README.md)`, then alphabetical `### <term>` entries. Each entry has a 1–3 sentence definition, the defining source link or `REF-xx`, and links to the docs that use it.
- `inconsistency-report.md`: format in `inconsistency-audit.md` §3.
- `references.md`: entries formatted per `zero-skip-walkthrough.md` §4.

## 6. Validation

```bash
python3 <skill-dir>/scripts/validate_docs.py <output-root> --mode <L|M|S>
```

Fix every reported issue until `PASS`: monolith layout, literal `LN`, broken links, anchors, or line ranges, orphans, missing `Up` navigation, missing source links in leaf/ABI/INC sections, unlinked `REF-xx`, bad filenames, level-prefix mismatches, and incomplete diagram sets. Review `WARN` lines for missing expected files.
````

<a id="referencesuml-standardsmd"></a>

## `references/uml-standards.md`

```markdown
# Diagramming and Architecture Standards

Load before authoring any diagram or viewpoint description. Embeds the mandatory rules of **OMG UML 2.5.1 (ISO/IEC 19505-2)**, **ISO/IEC/IEEE 42010**, and **IEEE Std 1016**. This section is the single source of the visual rules for every backend (Draw.io, Mermaid, TikZ).

## 1. Monochrome Visual Specification (I1, I2)

- **Ink / strokes / text**: `#000000` only. **Canvas / fills**: `#FFFFFF` only (set an explicit white background; never rely on transparency, which turns unreadable in dark viewers).
- **Forbidden**: hue colors, grayscale fills, gradients, shadows, decorative icons, emoticons.
- **Semantic differentiation** only via line style (solid, dashed, dotted), stroke weight, UML stereotypes (`«...»`), and standard UML geometry.
- **Stroke weights** (the backend equivalents below are the only values to use):

  | Element | Weight | Draw.io `strokeWidth` | TikZ `line width` |
  | :--- | :--- | :--- | :--- |
  | Edges / connectors | 1 px | `1` | `0.75pt` |
  | Classifier / node borders | 1.5 px | `1.5` | `1.1pt` |
  | System / privilege boundaries | 2 px | `2` | `1.5pt` |
  | Fork / join bars | ≥ 4 px | `4` | `3pt` |

- **Typography**: sans-serif (`DejaVu Sans`, `Liberation Sans`, `Helvetica`, `Arial`) for identifiers and labels; monospace (`DejaVu Sans Mono`, `Liberation Mono`) for hex addresses, offsets, bit ranges, and signatures. Effective size `10pt`–`12pt` at 100% scale.
- **Corners**: sharp (`rounded=0`) for Class, Struct, Package, Component, Node, Lifeline, and Memory Block. Rounded only where UML 2.5.1 requires it (Activity Actions, State Machine States).
- **Allowed content**: symbol names, signatures, types, stereotypes, visibilities (`+ - # ~`), multiplicities (`0..1`, `1..*`), guards (`[cond]`), hex addresses, byte offsets, and 1–3 word labels. **Forbidden**: UML Note boxes of any kind, sentences, tutorial hints, and paragraph legends.
- **Notation**: exact UML constructs and Unicode math symbols in labels (`≤`, `≠`, `⊕`, `×`, `«…»`), per I7.

## 2. OMG UML 2.5.1 (ISO/IEC 19505-2) Core Notation

### 2.1 Structural Diagrams
- **Class / Struct / Interface Classifier**: Rectangle divided by solid horizontal rules into up to three compartments:
  1. **Header**: Optional `«stereotype»` (`«interface»`, `«struct»`, `«union»`, `«enum»`, `«trait»`, `«module»`, `«mmio_reg»`) centered above bold classifier name. Abstract classifiers use italic names or `{abstract}`.
  2. **Attributes**: `visibility name: Type [multiplicity] = default {property-string}` (e.g., `- flags: u32 = 0 {readOnly}`).
  3. **Operations**: `visibility name(dir param: Type): ReturnType {property-string}`.
- **Visibility Markers**: `+` public, `-` private, `#` protected, `~` package/module-internal.
- **Static Members**: Underlined.
- **Package**: Tabbed rectangle (small top-left tab for package name when body contains nested elements; name centered in body when empty). Inter-package edges use dashed open arrows labeled `«import»`, `«access»`, or `«merge»`.
- **Component & Port**: Rectangle labeled `«component»`; ports rendered as small squares straddling the component border; provided interfaces use lollipop (solid line + hollow circle), required interfaces use socket (solid line + semicircle).
- **Deployment Node**: 3D isometric white cube with black border for hardware/OS/execution environments (`«device»`, `«executionEnvironment»`, `«kernel»`).

### 2.2 Behavioral Diagrams
- **Activity Diagram**:
  - Initial node: solid filled black circle.
  - Activity final node: bullseye (filled black circle inside hollow black ring).
  - Flow final node: hollow circle with internal `X`.
  - Action node: rounded rectangle with concise symbol/action label.
  - Decision / Merge: hollow diamond; all outgoing decision edges must carry mutually exclusive `[guard]` conditions.
  - Fork / Join: thick solid black bar (stroke weight per §1) for parallel concurrency splits/joins.
  - Partitions / Swimlanes: solid horizontal or vertical divisions naming actor, thread, CPU privilege ring, or subsystem.
- **Sequence Diagram**:
  - Lifeline: rectangle header (`instance : Type`) above a vertical dashed line.
  - Execution specification: narrow vertical white rectangle with black border overlaid on the lifeline.
  - Combined fragments: solid frame with top-left pentagon operator tab (`alt`, `opt`, `loop`, `par`, `critical`, `break`, `ref`) and horizontal dashed operand dividers with `[guard]` predicates.
  - Destruction: bold `X` terminating the lifeline.
- **State Machine Diagram**:
  - State: rounded rectangle with optional internal behavior compartment (`entry / op`, `do / op`, `exit / op`).
  - Transition label: `trigger [guard] / effect` (omit absent clauses).
  - Pseudo-states: initial (filled circle), final (bullseye), choice (hollow diamond), junction (small filled circle), history (encircled `H` / `H*`).
  - Orthogonal regions inside a composite state: separated by dashed lines.

### 2.3 Mandatory UML 2.5.1 Connector Semantics

| Relationship | Line Style | Arrowhead / Endpoint | Exact Semantics |
| :--- | :--- | :--- | :--- |
| **Association** | Solid | None or open stick (`>`) for navigability | Structural link between classifiers |
| **Dependency** | Dashed | Open stick (`>`) | Client depends on supplier (`«use»`, `«call»`, `«create»`, `«import»`) |
| **Generalization** | Solid | Closed hollow triangle | Subtype inherits from supertype |
| **Realization** | Dashed | Closed hollow triangle | Classifier implements interface/trait/contract |
| **Aggregation** | Solid | Hollow diamond on whole end | Shared whole-part ownership |
| **Composition** | Solid | Filled black diamond on whole end | Exclusive lifecycle ownership |
| **Control / Object Flow** | Solid | Open stick (`>`) | Execution or data transfer in Activity/CFG |
| **Synchronous Call** | Solid | Filled solid triangle | Blocking invocation in Sequence Diagram |
| **Asynchronous Call** | Solid | Open stick (`>`) | Non-blocking signal/IRQ/message |
| **Return Message** | Dashed | Open stick (`>`) | Return value/control in Sequence Diagram |

## 3. ISO/IEC/IEEE 42010 and IEEE Std 1016 Viewpoint Governance

- **Viewpoint Framing (ISO/IEC/IEEE 42010)** and **Design Entity Attributes (IEEE Std 1016)**: required in the owning Markdown doc as specified in `markdown-architecture.md` §3.1.

### Codemap Viewpoint Mapping

| Codemap Dimension | IEEE 1016 / ISO 42010 Viewpoint | UML 2.5.1 / Scientific Diagram Type | Levels |
| :--- | :--- | :--- | :--- |
| **System Workflow** | Context & Behavioral | UML Activity (swimlanes) / Use Case | L0, L1, L2 |
| **Code Execution Flow** | Interaction & Algorithm | UML Sequence / Activity / Control-Flow Graph (CFG) | L1, L2, L3..N |
| **Dependency Graph** | Dependency & Composition | UML Package / Component Dependency Graph | L0, L1, L2, L3 |
| **Structural Relations** | Structure & Interface | UML Class / Composite Structure / Deployment | L0, L1, L2, L3 |
| **State & Lifecycle** | State Dynamics | UML State Machine | L1, L2, L3..L<N> |
| **Low-Level Memory & Address** | Resource & Hardware Interface | Monochrome Address-Space Map / Struct Byte-Offset Grid / Register Bitfield | L0, L1, L2, L3..L<N> |
```

<a id="referenceszero-skip-walkthroughmd"></a>

## `references/zero-skip-walkthrough.md`

```markdown
# Zero-Skip Exhaustive Code Walkthrough and Reference Policy

Load when writing line-by-line, per-function, or non-obvious code explanations, or when citing external sources.

## 1. Zero-Skip Rule

- Never abbreviate requested walkthroughs with ellipses (`...`), "remaining lines follow the same pattern", or "standard boilerplate omitted".
- Cover every branch (`if`/`else`, `match`/`switch` arms, early returns, error propagation, cleanup/drop/defer handlers, interrupt exits, and loop termination conditions).

## 2. Granularity Modes

### 2.1 Line-by-Line Analysis
Walk every executable line in order, anchoring each line or contiguous span with a relative source link (`` [`src/mm/page.c:42`](../../../../../src/mm/page.c#L42) ``), stating:
1. Syntactic, runtime, or machine-level operation performed.
2. Variable, register, or memory state mutation.
3. Control-flow effect.
4. Interaction with enclosing invariants.

### 2.2 Per-Function / Per-Method Analysis
For every function in scope (in `docs/L<N>/<domain>/<module>/<symbol>.md`), document:
- Purpose: the problem it solves and where it sits in the call flow (linked callers).
- Definition hyperlink (`[file:start-end](relative/path#Lstart-Lend)`), exact signature, and calling convention/ABI notes (when low-level).
- Parameter preconditions and return postconditions.
- Side effects (memory, MMIO, I/O, locks, heap/stack allocations, global state).
- Error and edge-case handling.
- Time/space complexity (when non-trivial) and hyperlinked direct callers/callees (linking to sibling `L<N>` docs or source definitions).

### 2.3 Anomalous, Non-Obvious, or Low-Level Code ("Unusual Code")
For any unconventional construct (bit hacks, `unsafe` blocks, inline assembly, pointer provenance/aliasing workarounds, memory barriers, intentional fallthrough, macro indirection, magic constants, linker-section attributes, or compiler-bug workarounds), provide all four parts:
1. **Observed Mechanism**: Exact operational semantics as executed.
2. **Explicit Justification / Reasoning**: Concrete reason this implementation is chosen over a straightforward/idiomatic alternative (e.g., ABI alignment, branchless timing, UB avoidance, zero-copy DMA, preventing dead-store elimination, hardware errata).
3. **Preconditions and Invariants**: Exact conditions that must hold for soundness.
4. **Failure Modes and Evidence Basis**: What breaks if altered or if invariants fail. Explicitly distinguish **verified evidence** (specs, comments, git history, compiler rules) from **inferred rationale** (deduced from static/dynamic analysis).

### 2.4 Learning Aids (I4)

- **Worked trace**: follow one concrete input through the function and tabulate the state after each significant step:

  | Step | Line | Condition / Operation | State After |
  | :--- | :--- | :--- | :--- |
  | 1 | [`L42`](…#L42) | `n == 0` is false | `i = 0`, `acc = 0` |

  Add a second trace for the most important edge or error path.
- **Idioms and language features**: on first use, name the idiom or feature (RAII guard, `?` propagation, `goto err` cleanup ladder, double-checked locking, intrusive list) in one sentence and link it to the glossary.
- **Order of explanation**: purpose → contract → worked trace → line-by-line details → non-obvious constructs (§2.3).

## 3. Notation

Follow I7: `$O(n \log n)$`, `$2^{32} - 1$`, `$x \leq y$`, never `O(n log n)`, `2^32 - 1`, `x <= y`.

## 4. Verified Reference and Citation Policy

- **Mandatory Verification**: Verify exact title, author/standards body, venue/domain, version/date, and DOI/RFC/URL before citing. Never fabricate or guess citations.
- **Permitted Sources**:
  - Peer-reviewed published papers in established journals or conferences (verified DOI, ISBN, or publisher record).
  - Official technical standards and specifications (OMG UML 2.5.1, ISO/IEC, IEEE, IETF RFC, W3C, ECMA, POSIX, CPU ISA manuals such as Intel SDM, ARM ARM, RISC-V ISA Spec, System V ABI).
  - Official language, compiler, runtime, OS, and library documentation.
  - Official upstream repository artifacts (official GitHub/GitLab issues, pull requests, commit hashes, ADRs, RFCs, security advisories).
- **Strictly Prohibited Sources**:
  - Papers still under peer review, unrefereed preprints, or draft manuscripts not yet accepted in a peer-reviewed venue.
  - Informal or unverified web articles (personal blogs, Medium/Dev.to/Substack posts, generic tutorials, Q&A forums, or AI-generated summaries).
- **Fallback**: If no verified authoritative external source exists, omit external citations and ground the explanation strictly in verified repository code evidence.
- **Citation Format**: Emit each reference as one of:
  - Standard/spec: `[Body, "Title", Version/Year](URL-or-DOI)` — e.g., `[OMG, "OMG Unified Modeling Language (OMG UML), v2.5.1", 2017](https://www.omg.org/spec/UML/2.5.1)`.
  - Paper: `[Author(s), "Title", Venue, Year](DOI)` — venue must be the published, peer-reviewed venue; never "preprint" or "under review".
  - Repository artifact: `[Repo/Project, Issue/PR/Commit/ADR #id, Date](URL)`.
- **Placement & Cross-Linking**: Emit consulted external citations in `docs/references.md` under stable `### REF-xx` headings (each with its verified clickable URL/DOI and `Used In` back-links), and cite them inline as `[REF-xx](relative/path/to/references.md#ref-xx)` per `references/markdown-architecture.md`. Omit `docs/references.md` if no external sources were consulted; zero padding, zero decorative citation lists.
```

<a id="scriptsvalidate_diagrampy"></a>

## `scripts/validate_diagram.py`

```python
#!/usr/bin/env python3
"""Deterministic geometry, monochrome, and notation validator for .svg and .drawio diagrams.

Checks:
1. Strict monochrome palette (#000000 / #FFFFFF only) in attributes, inline styles,
   <style> CSS rules, and Draw.io HTML labels; zero gradients, shadows, or UML Note boxes.
2. No overlapping boxes and >= 24px clearance between non-touching boxes.
3. No edge segments crossing through non-endpoint, non-enclosing box interiors.
4. No collinear same-direction overlapping edges and >= 16px parallel-edge separation.
5. No ASCII pseudo-math in labels (SVG <text>/<tspan>/<foreignObject>, Draw.io values).

Supports compressed and multi-page Draw.io files (each page validated independently),
CSS-class-styled SVG (Mermaid), full SVG affine transforms, and multi-subpath paths.
Outputs compact PASS/FAIL lines to minimize LLM context token consumption.
"""

from __future__ import annotations

import argparse
import base64
import html
import math
import re
import sys
import xml.etree.ElementTree as ET
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple
from urllib.parse import unquote

CLEARANCE_BOX_PX = 24.0
CLEARANCE_EDGE_PX = 16.0

ALLOWED_COLORS = {
    "", "none", "transparent", "inherit", "initial", "unset", "currentcolor",
    "black", "white", "#000", "#000000", "#fff", "#ffffff",
    "rgb(0,0,0)", "rgb(255,255,255)",
    "rgba(0,0,0,1)", "rgba(255,255,255,1)", "rgba(0,0,0,0)", "rgba(255,255,255,0)",
}

COLOR_KEYS = {
    "fill", "stroke", "color", "fillcolor", "strokecolor", "fontcolor",
    "labelbackgroundcolor", "labelbordercolor", "gradientcolor", "background",
    "background-color", "swimlanefillcolor",
}

HTML_COLOR_RE = re.compile(
    r"(?:background-color|background|color)\s*[:=]\s*[\"']?\s*"
    r"(#[0-9a-fA-F]{3,8}|rgba?\([^)]*\)|[a-zA-Z]+)",
    re.IGNORECASE,
)
HTML_TAG_RE = re.compile(r"<[^>]+>")

ASCII_MATH_PATTERNS = [
    (re.compile(r"<[ \t]*="), "use ≤"),
    (re.compile(r">[ \t]*="), "use ≥"),
    (re.compile(r"!="), "use ≠"),
    (re.compile(r"\d+[ \t]*\^[ \t]*[A-Za-z0-9]+"), "use superscript, e.g. 2³²"),
    (re.compile(r"<<[ \t]*[A-Za-z][\w \t-]*>>"), "use «...»"),
]

Matrix = Tuple[float, float, float, float, float, float]
IDENTITY: Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
Point = Tuple[float, float]


@dataclass(frozen=True)
class Box:
    node_id: str
    x1: float
    y1: float
    x2: float
    y2: float
    is_label: bool = False

    @property
    def width(self) -> float:
        return self.x2 - self.x1

    @property
    def height(self) -> float:
        return self.y2 - self.y1

    @property
    def area(self) -> float:
        return max(0.0, self.width) * max(0.0, self.height)

    def contains(self, other: "Box", tol: float = 1.0) -> bool:
        return (
            self.x1 - tol <= other.x1
            and self.y1 - tol <= other.y1
            and self.x2 + tol >= other.x2
            and self.y2 + tol >= other.y2
        )


@dataclass(frozen=True)
class Segment:
    edge_id: str
    x1: float
    y1: float
    x2: float
    y2: float
    source_id: Optional[str] = None
    target_id: Optional[str] = None


# --------------------------------------------------------------------------- colors


def normalize_color(value: str) -> str:
    norm = value.strip().lower().replace("!important", "")

    def _rgb_norm(m: "re.Match[str]") -> str:
        # RGB channel percentages scale to 0-255; an alpha percentage scales to 0-1.
        parts = re.findall(r"[0-9.]+%?", m.group(0))
        nums = []
        for idx, p in enumerate(parts):
            if p.endswith("%"):
                f = float(p[:-1]) / 100.0
                f = round(f * 255) if idx < 3 else f
                nums.append(str(int(f)) if f == int(f) else str(f))
            else:
                nums.append(p)
        if len(nums) == 3:
            return "rgb(" + ",".join(nums) + ")"
        if len(nums) == 4:
            return "rgba(" + ",".join(nums) + ")"
        return m.group(0)

    norm = re.sub(r"rgba?\([^)]*\)", _rgb_norm, norm)
    return re.sub(r"\s+", "", norm)


def is_monochrome_color(value: str) -> bool:
    return normalize_color(value) in ALLOWED_COLORS


def _split_light_dark(value: str) -> Optional[Tuple[str, str]]:
    """Split CSS `light-dark(<light>, <dark>)` at its top-level comma."""
    v = value.strip()
    if not v.lower().startswith("light-dark(") or not v.endswith(")"):
        return None
    inner, depth = v[len("light-dark("):-1], 0
    for idx, ch in enumerate(inner):
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            return inner[:idx].strip(), inner[idx + 1:].strip()
    return None


def color_violation(value: str, light_only: bool = False) -> bool:
    """True when `value` is not monochrome. `light-dark()` resolves to its light branch
    only when the SVG root forces `color-scheme: light`; otherwise both branches count."""
    pair = _split_light_dark(value)
    if pair is None:
        return not is_monochrome_color(value)
    branches = pair[:1] if light_only else pair
    return any(not is_monochrome_color(b) for b in branches)


def is_visible_paint(value: Optional[str]) -> bool:
    return value is not None and normalize_color(value) not in ("", "none", "transparent")


def parse_style_map(style_str: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for item in style_str.split(";"):
        item = item.strip()
        if not item:
            continue
        if "=" in item:
            k, v = item.split("=", 1)
            out[k.strip().lower()] = v.strip()
        elif ":" in item:
            k, v = item.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def label_ascii_math(text: str) -> Optional[str]:
    """Return the first ASCII pseudo-math violation found in a diagram label."""
    for pattern, name in ASCII_MATH_PATTERNS:
        m = pattern.search(text)
        if m:
            return f"'{m.group(0)}' ({name})"
    return None


# --------------------------------------------------------------------------- geometry


def boxes_overlap_strict(a: Box, b: Box, eps: float = 1.0) -> bool:
    if a.contains(b) or b.contains(a):
        return False
    ox = min(a.x2, b.x2) - max(a.x1, b.x1)
    oy = min(a.y2, b.y2) - max(a.y1, b.y1)
    return ox > eps and oy > eps


def boxes_clearance_violation(
    a: Box, b: Box, min_gap: float = CLEARANCE_BOX_PX, eps: float = 1.0
) -> bool:
    """True when boxes neither overlap, enclose, nor touch, but sit closer than min_gap.
    Separation is the Euclidean distance between nearest sides/corners; exactly touching
    boxes (shared edge, e.g. memory grid cells) are exempt."""
    if a.contains(b) or b.contains(a):
        return False
    ox = min(a.x2, b.x2) - max(a.x1, b.x1)
    oy = min(a.y2, b.y2) - max(a.y1, b.y1)
    if ox > eps and oy > eps:
        return False  # real overlap is reported by boxes_overlap_strict
    gap = math.hypot(max(0.0, -ox), max(0.0, -oy))
    return eps < gap < min_gap


def segment_intersects_box_interior(seg: Segment, box: Box, inset: float = 2.0) -> bool:
    bx1, by1, bx2, by2 = box.x1 + inset, box.y1 + inset, box.x2 - inset, box.y2 - inset
    if bx1 >= bx2 or by1 >= by2:
        return False
    dx = seg.x2 - seg.x1
    dy = seg.y2 - seg.y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, seg.x1 - bx1), (dx, bx2 - seg.x1), (-dy, seg.y1 - by1), (dy, by2 - seg.y1)):
        if abs(p) < 1e-9:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return False
                t0 = max(t0, r)
            else:
                if r < t0:
                    return False
                t1 = min(t1, r)
    return t1 - t0 > 1e-4


def _axis_overlap(a1: float, a2: float, b1: float, b2: float) -> float:
    return min(max(a1, a2), max(b1, b2)) - max(min(a1, a2), min(b1, b2))


def same_direction_collinear_overlap(
    a: Segment, b: Segment, pos_tol: float = 1.5, min_overlap: float = 3.0
) -> bool:
    a_h = abs(a.y1 - a.y2) <= pos_tol and abs(a.x2 - a.x1) > min_overlap
    b_h = abs(b.y1 - b.y2) <= pos_tol and abs(b.x2 - b.x1) > min_overlap
    if a_h and b_h and abs(a.y1 - b.y1) <= pos_tol:
        if (a.x2 - a.x1) * (b.x2 - b.x1) > 0 and _axis_overlap(a.x1, a.x2, b.x1, b.x2) >= min_overlap:
            return True
    a_v = abs(a.x1 - a.x2) <= pos_tol and abs(a.y2 - a.y1) > min_overlap
    b_v = abs(b.x1 - b.x2) <= pos_tol and abs(b.y2 - b.y1) > min_overlap
    if a_v and b_v and abs(a.x1 - b.x1) <= pos_tol:
        if (a.y2 - a.y1) * (b.y2 - b.y1) > 0 and _axis_overlap(a.y1, a.y2, b.y1, b.y2) >= min_overlap:
            return True
    return False


def parallel_edges_too_close(
    a: Segment, b: Segment, min_sep: float = CLEARANCE_EDGE_PX,
    pos_tol: float = 1.5, min_overlap: float = 3.0,
) -> bool:
    """True when two same-orientation edges with overlapping spans run closer than min_sep
    (distinct from the exact-collinear case, which is reported separately)."""
    a_h = abs(a.y1 - a.y2) <= pos_tol and abs(a.x2 - a.x1) > min_overlap
    b_h = abs(b.y1 - b.y2) <= pos_tol and abs(b.x2 - b.x1) > min_overlap
    if a_h and b_h and pos_tol < abs(a.y1 - b.y1) < min_sep:
        if _axis_overlap(a.x1, a.x2, b.x1, b.x2) >= min_overlap:
            return True
    a_v = abs(a.x1 - a.x2) <= pos_tol and abs(a.y2 - a.y1) > min_overlap
    b_v = abs(b.x1 - b.x2) <= pos_tol and abs(b.y2 - b.y1) > min_overlap
    if a_v and b_v and pos_tol < abs(a.x1 - b.x1) < min_sep:
        if _axis_overlap(a.y1, a.y2, b.y1, b.y2) >= min_overlap:
            return True
    return False


def _segments_from_points(
    pts: Sequence[Point], edge_id: str, src: Optional[str] = None, tgt: Optional[str] = None,
    min_len: float = 1.0,
) -> List[Segment]:
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if math.hypot(x2 - x1, y2 - y1) > min_len:
            out.append(Segment(edge_id, x1, y1, x2, y2, src, tgt))
    return out


# --------------------------------------------------------------------------- draw.io


def load_drawio_models(path: Path) -> Tuple[List[Tuple[str, ET.Element]], List[str]]:
    """Return (page_name, mxGraphModel) pairs, inflating compressed <diagram> payloads."""
    issues: List[str] = []
    root = ET.parse(path).getroot()
    if root.tag == "mxGraphModel":
        return [("page-1", root)], issues

    models: List[Tuple[str, ET.Element]] = []
    diagrams = list(root.iter("diagram"))
    for idx, diag in enumerate(diagrams, start=1):
        name = diag.attrib.get("name") or f"page-{idx}"
        model = diag.find("mxGraphModel")
        if model is None:
            payload = (diag.text or "").strip()
            if not payload:
                issues.append(f"EMPTY_DIAGRAM page={name}")
                continue
            try:
                raw = zlib.decompress(base64.b64decode(payload), -15)
                model = ET.fromstring(unquote(raw.decode("utf-8")))
            except (ValueError, zlib.error, ET.ParseError) as exc:
                issues.append(f"UNREADABLE_DIAGRAM page={name} ({type(exc).__name__})")
                continue
        models.append((name, model))

    if not diagrams:
        model = root.find(".//mxGraphModel")
        if model is not None:
            models.append(("page-1", model))
    return models, issues


def _drawio_label_text(value: str, is_html: bool) -> str:
    if not is_html:
        return value
    return html.unescape(HTML_TAG_RE.sub(" ", value))


def parse_drawio_model(model: ET.Element, page_tag: str) -> Tuple[List[Box], List[Segment], List[str]]:
    issues: List[str] = []
    cells: Dict[str, ET.Element] = {}
    for cell in model.iter("mxCell"):
        cid = cell.attrib.get("id")
        if cid:
            cells[cid] = cell

    if not [c for c in cells if c not in ("0", "1")]:
        issues.append(f"EMPTY_DIAGRAM{page_tag} (zero cells)")
        return [], [], issues

    origin_cache: Dict[str, Point] = {}

    def get_origin(cid: Optional[str], depth: int = 0) -> Point:
        """Absolute top-left of cell `cid` (container origin for its children)."""
        if not cid or cid not in cells or depth > 64:
            return (0.0, 0.0)
        if cid in origin_cache:
            return origin_cache[cid]
        cell = cells[cid]
        px, py = get_origin(cell.attrib.get("parent"), depth + 1)
        geom = cell.find("mxGeometry")
        if geom is not None and geom.attrib.get("relative") != "1" and cell.attrib.get("edge") != "1":
            px += float(geom.attrib.get("x", "0"))
            py += float(geom.attrib.get("y", "0"))
        origin_cache[cid] = (px, py)
        return px, py

    boxes: List[Box] = []
    abs_boxes: Dict[str, Box] = {}
    styles: Dict[str, Dict[str, str]] = {}

    for cid, cell in cells.items():
        if cid in ("0", "1"):
            continue
        raw_style = cell.attrib.get("style", "")
        style = parse_style_map(raw_style)
        styles[cid] = style
        for k, v in style.items():
            if k in COLOR_KEYS and not is_monochrome_color(v):
                issues.append(f"NON_MONOCHROME{page_tag} cell={cid} {k}={v}")
            if k == "shadow" and v == "1":
                issues.append(f"FORBIDDEN_SHADOW{page_tag} cell={cid}")
        if style.get("shape") == "note":
            issues.append(f"FORBIDDEN_NOTE_BOX{page_tag} cell={cid}")

        value = cell.attrib.get("value", "")
        if value:
            is_html = style.get("html") == "1"
            if is_html:
                for m in HTML_COLOR_RE.finditer(value):
                    if not is_monochrome_color(m.group(1)):
                        issues.append(f"NON_MONOCHROME{page_tag} cell={cid} label-html {m.group(0)}")
            violation = label_ascii_math(_drawio_label_text(value, is_html))
            if violation:
                issues.append(f"ASCII_MATH{page_tag} cell={cid} {violation}")

        geom = cell.find("mxGeometry")
        if geom is None or cell.attrib.get("vertex") != "1" or geom.attrib.get("relative") == "1":
            continue
        w = float(geom.attrib.get("width", "0"))
        h = float(geom.attrib.get("height", "0"))
        if w <= 0 or h <= 0:
            continue
        x, y = get_origin(cid)
        first_token = raw_style.split(";", 1)[0].strip().lower()
        is_label = first_token in ("text", "edgelabel") or (
            normalize_color(style.get("strokecolor", "")) == "none"
            and normalize_color(style.get("fillcolor", "none")) in ("none", "")
        )
        box = Box(cid, x, y, x + w, y + h, is_label)
        abs_boxes[cid] = box
        boxes.append(box)

    segments: List[Segment] = []

    def endpoint(box_id: Optional[str], style: Dict[str, str], prefix: str) -> Optional[Point]:
        if not box_id or box_id not in abs_boxes:
            return None
        b = abs_boxes[box_id]
        try:
            fx = float(style[f"{prefix}x"])
            fy = float(style[f"{prefix}y"])
            return (b.x1 + fx * b.width, b.y1 + fy * b.height)
        except (KeyError, ValueError):
            return ((b.x1 + b.x2) / 2.0, (b.y1 + b.y2) / 2.0)

    for cid, cell in cells.items():
        if cell.attrib.get("edge") != "1":
            continue
        geom = cell.find("mxGeometry")
        if geom is None:
            continue
        style = styles.get(cid, {})
        src, tgt = cell.attrib.get("source"), cell.attrib.get("target")
        ox, oy = get_origin(cell.attrib.get("parent"))
        pts: List[Point] = []

        src_pt = geom.find("mxPoint[@as='sourcePoint']")
        start = endpoint(src, style, "exit")
        if start is not None:
            pts.append(start)
        elif src_pt is not None and "x" in src_pt.attrib and "y" in src_pt.attrib:
            pts.append((ox + float(src_pt.attrib["x"]), oy + float(src_pt.attrib["y"])))

        arr = geom.find("Array[@as='points']")
        if arr is not None:
            for pt in arr.findall("mxPoint"):
                pts.append((ox + float(pt.attrib.get("x", "0")), oy + float(pt.attrib.get("y", "0"))))

        tgt_pt = geom.find("mxPoint[@as='targetPoint']")
        end = endpoint(tgt, style, "entry")
        if end is not None:
            pts.append(end)
        elif tgt_pt is not None and "x" in tgt_pt.attrib and "y" in tgt_pt.attrib:
            pts.append((ox + float(tgt_pt.attrib["x"]), oy + float(tgt_pt.attrib["y"])))

        segments.extend(_segments_from_points(pts, cid, src, tgt))

    return boxes, segments, issues


def parse_drawio(path: Path) -> Tuple[List[Tuple[List[Box], List[Segment]]], List[str]]:
    models, issues = load_drawio_models(path)
    if not models and not issues:
        issues.append("EMPTY_DIAGRAM (no <diagram> or <mxGraphModel> found)")
    pages = []
    for name, model in models:
        page_tag = f" page={name}" if len(models) > 1 else ""
        boxes, segments, page_issues = parse_drawio_model(model, page_tag)
        issues.extend(page_issues)
        pages.append((boxes, segments))
    return pages, issues


# --------------------------------------------------------------------------- SVG


def _mat_mul(m: Matrix, n: Matrix) -> Matrix:
    a1, b1, c1, d1, e1, f1 = m
    a2, b2, c2, d2, e2, f2 = n
    return (
        a1 * a2 + c1 * b2, b1 * a2 + d1 * b2,
        a1 * c2 + c1 * d2, b1 * c2 + d1 * d2,
        a1 * e2 + c1 * f2 + e1, b1 * e2 + d1 * f2 + f1,
    )


def _apply(m: Matrix, x: float, y: float) -> Point:
    a, b, c, d, e, f = m
    return (a * x + c * y + e, b * x + d * y + f)


def parse_svg_transform(transform: str) -> Matrix:
    m = IDENTITY
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", transform or ""):
        v = [float(t) for t in re.findall(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", args)]
        name = name.lower()
        if name == "translate" and v:
            t: Matrix = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0.0)
        elif name == "scale" and v:
            t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == "rotate" and v:
            r = math.radians(v[0])
            t = (math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0, 0)
            if len(v) == 3:
                t = _mat_mul(_mat_mul((1, 0, 0, 1, v[1], v[2]), t), (1, 0, 0, 1, -v[1], -v[2]))
        elif name == "matrix" and len(v) == 6:
            t = (v[0], v[1], v[2], v[3], v[4], v[5])
        elif name == "skewx" and v:
            t = (1, 0, math.tan(math.radians(v[0])), 1, 0, 0)
        elif name == "skewy" and v:
            t = (1, math.tan(math.radians(v[0])), 0, 1, 0, 0)
        else:
            continue
        m = _mat_mul(m, t)
    return m


_PATH_ARITY = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7, "z": 0}


def parse_svg_path_points(d: str) -> Tuple[List[List[Point]], int]:
    """Split a path into straight polylines (raw coordinates). Curves break polylines
    and are counted as skipped; the current point still advances to their end point."""
    tokens = re.findall(r"[MmLlHhVvZzCcQqSsAaTt]|[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", d or "")
    polylines: List[List[Point]] = []
    current: List[Point] = []
    skipped = 0
    cx = cy = sx = sy = 0.0
    cmd = ""
    i = 0

    def flush() -> None:
        nonlocal current
        if len(current) > 1:
            polylines.append(current)
        current = []

    while i < len(tokens):
        tok = tokens[i]
        if tok.isalpha():
            cmd = tok
            i += 1
            if cmd in "Zz":
                if current:
                    current.append((sx, sy))
                cx, cy = sx, sy
                flush()
                continue
            if cmd.lower() in "cqsta":
                skipped += 1
        if not cmd:
            i += 1
            continue
        arity = _PATH_ARITY[cmd.lower()]
        if i + arity > len(tokens) or any(tokens[j].isalpha() for j in range(i, i + arity)):
            i += 1
            continue
        vals = [float(tokens[j]) for j in range(i, i + arity)]
        i += arity
        rel = cmd.islower()
        lc = cmd.lower()
        if lc == "m":
            flush()
            cx, cy = (cx + vals[0], cy + vals[1]) if rel else (vals[0], vals[1])
            sx, sy = cx, cy
            current = [(cx, cy)]
            cmd = "l" if rel else "L"
        elif lc == "l":
            cx, cy = (cx + vals[0], cy + vals[1]) if rel else (vals[0], vals[1])
            current.append((cx, cy))
        elif lc == "h":
            cx = cx + vals[0] if rel else vals[0]
            current.append((cx, cy))
        elif lc == "v":
            cy = cy + vals[0] if rel else vals[0]
            current.append((cx, cy))
        else:  # curve: advance current point, break polyline
            flush()
            ex, ey = vals[-2], vals[-1]
            cx, cy = (cx + ex, cy + ey) if rel else (ex, ey)
            current = [(cx, cy)]
    flush()
    return polylines, skipped


Compound = Tuple[Optional[str], Set[str], Optional[str]]
CssRule = Tuple[List[Compound], Dict[str, str]]


def _parse_compound(text: str) -> Optional[Compound]:
    if not text:
        return None
    tag_m = re.match(r"^([a-zA-Z][\w-]*|\*)", text)
    tag = tag_m.group(1).lower() if tag_m and tag_m.group(1) != "*" else None
    ids = re.findall(r"#([\w-]+)", text)
    classes = set(re.findall(r"\.([\w-]+)", text))
    return (tag, classes, ids[0] if ids else None)


def parse_css(root: ET.Element, issues: List[str], light_only: bool = False) -> List[CssRule]:
    """Parse <style> blocks into simple descendant-selector rules; report non-monochrome colors."""
    rules: List[CssRule] = []
    for elem in root.iter():
        if _strip_ns(elem.tag) != "style" or not (elem.text or "").strip():
            continue
        css = re.sub(r"/\*.*?\*/", "", elem.text, flags=re.S)
        for sel_text, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            props: Dict[str, str] = {}
            for decl in body.split(";"):
                if ":" not in decl:
                    continue
                prop, val = decl.split(":", 1)
                prop, val = prop.strip().lower(), val.strip()
                props[prop] = val
                if prop in COLOR_KEYS and color_violation(val, light_only):
                    issues.append(f"NON_MONOCHROME css selector={sel_text.strip()[:40]} {prop}={val}")
            for selector in sel_text.split(","):
                selector = selector.strip()
                if not selector or selector.startswith("@") or ":" in selector or "[" in selector:
                    continue
                parts = [p for p in re.split(r"[\s>+~]+", selector) if p]
                chain = [c for c in (_parse_compound(p) for p in parts) if c is not None]
                if chain:
                    rules.append((chain, props))
    return rules


def _compound_matches(comp: Compound, info: Compound) -> bool:
    tag, classes, eid = comp
    etag, eclasses, eeid = info
    return (tag is None or tag == etag) and classes <= eclasses and (eid is None or eid == eeid)


def _selector_matches(chain: List[Compound], info: Compound, ancestors: List[Compound]) -> bool:
    if not _compound_matches(chain[-1], info):
        return False
    idx = len(ancestors) - 1
    for comp in reversed(chain[:-1]):
        while idx >= 0 and not _compound_matches(comp, ancestors[idx]):
            idx -= 1
        if idx < 0:
            return False
        idx -= 1
    return True


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1].lower() if isinstance(tag, str) else ""


def _floats(text: str) -> List[float]:
    return [float(v) for v in re.findall(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", text or "")]


def parse_svg(path: Path) -> Tuple[List[Box], List[Segment], List[str]]:
    issues: List[str] = []
    root = ET.parse(path).getroot()
    root_style = parse_style_map(root.attrib.get("style", ""))
    light_only = normalize_color(root_style.get("color-scheme", "")) == "light"

    def bad(value: str) -> bool:
        return color_violation(value, light_only)

    rules = parse_css(root, issues, light_only)

    boxes: List[Box] = []
    segments: List[Segment] = []
    skipped_curves = 0
    counter = [0]

    def bbox(m: Matrix, pts: Iterable[Point]) -> Tuple[float, float, float, float]:
        tp = [_apply(m, x, y) for x, y in pts]
        xs, ys = [p[0] for p in tp], [p[1] for p in tp]
        return min(xs), min(ys), max(xs), max(ys)

    def walk(elem: ET.Element, m: Matrix, inherited: Dict[str, str], ancestors: List[Compound]) -> None:
        nonlocal skipped_curves
        tag = _strip_ns(elem.tag)
        if tag in ("lineargradient", "radialgradient"):
            issues.append(f"FORBIDDEN_GRADIENT tag={tag}")
            return
        if tag in ("defs", "marker", "filter", "style", "title", "desc", "metadata", "clippath", "mask", "symbol"):
            return

        counter[0] += 1
        eid = elem.attrib.get("id") or f"{tag}_{counter[0]}"
        info: Compound = (tag, set(elem.attrib.get("class", "").split()), elem.attrib.get("id"))

        # Effective paint: inherited < presentation attribute < CSS rule < inline style
        props = dict(inherited)
        for attr in ("fill", "stroke", "color"):
            val = elem.attrib.get(attr)
            if val is not None:
                props[attr] = val
                if bad(val):
                    issues.append(f"NON_MONOCHROME elem={eid} {attr}={val}")
        for chain, rprops in rules:
            if _selector_matches(chain, info, ancestors):
                props.update({k: v for k, v in rprops.items() if k in ("fill", "stroke")})
        style_map = parse_style_map(elem.attrib.get("style", ""))
        for k, v in style_map.items():
            if k in ("fill", "stroke"):
                props[k] = v
            if k in COLOR_KEYS and bad(v):
                issues.append(f"NON_MONOCHROME elem={eid} style.{k}={v}")

        mm = _mat_mul(m, parse_svg_transform(elem.attrib.get("transform", "")))
        stroked = is_visible_paint(props.get("stroke"))
        filled = is_visible_paint(props.get("fill", "black"))

        try:
            if tag == "rect" and stroked:
                w, h = float(elem.attrib.get("width", "0")), float(elem.attrib.get("height", "0"))
                x, y = float(elem.attrib.get("x", "0")), float(elem.attrib.get("y", "0"))
                if w > 8 and h > 8:
                    boxes.append(Box(eid, *bbox(mm, [(x, y), (x + w, y), (x, y + h), (x + w, y + h)])))
            elif tag in ("circle", "ellipse") and stroked:
                cx, cy = float(elem.attrib.get("cx", "0")), float(elem.attrib.get("cy", "0"))
                rx = float(elem.attrib.get("r", elem.attrib.get("rx", "0")))
                ry = float(elem.attrib.get("r", elem.attrib.get("ry", "0")))
                if rx >= 8 and ry >= 8:
                    boxes.append(Box(eid, *bbox(mm, [(cx - rx, cy - ry), (cx + rx, cy + ry)])))
            elif tag == "polygon" and stroked:
                c = _floats(elem.attrib.get("points", ""))
                pts = list(zip(c[0::2], c[1::2]))
                if len(pts) >= 4:
                    x1, y1, x2, y2 = bbox(mm, pts)
                    if x2 - x1 > 12 and y2 - y1 > 12:
                        boxes.append(Box(eid, x1, y1, x2, y2))
            elif tag == "line" and stroked:
                p1 = _apply(mm, float(elem.attrib.get("x1", "0")), float(elem.attrib.get("y1", "0")))
                p2 = _apply(mm, float(elem.attrib.get("x2", "0")), float(elem.attrib.get("y2", "0")))
                segments.extend(_segments_from_points([p1, p2], eid, min_len=2.0))
            elif tag == "polyline" and stroked:
                c = _floats(elem.attrib.get("points", ""))
                pts = [_apply(mm, x, y) for x, y in zip(c[0::2], c[1::2])]
                segments.extend(_segments_from_points(pts, eid, min_len=2.0))
            elif tag == "path" and stroked and not filled:
                polylines, skipped = parse_svg_path_points(elem.attrib.get("d", ""))
                skipped_curves += skipped
                for poly in polylines:
                    pts = [_apply(mm, x, y) for x, y in poly]
                    segments.extend(_segments_from_points(pts, eid, min_len=2.0))
        except ValueError:
            pass

        if tag in ("text", "tspan"):
            for label in ((elem.text or "").strip(), (elem.tail or "").strip()):
                violation = label_ascii_math(label) if label else None
                if violation:
                    issues.append(f"ASCII_MATH elem={eid} {violation}")
        elif tag == "foreignobject":
            label = " ".join(t.strip() for t in elem.itertext() if t.strip())
            violation = label_ascii_math(label) if label else None
            if violation:
                issues.append(f"ASCII_MATH elem={eid} {violation}")
            for child in elem.iter():
                cstyle = parse_style_map(child.attrib.get("style", ""))
                for k, v in cstyle.items():
                    if k in COLOR_KEYS and bad(v):
                        issues.append(f"NON_MONOCHROME elem={eid} html-style.{k}={v}")
            return

        child_inherited = {k: props[k] for k in ("fill", "stroke") if k in props}
        for child in elem:
            walk(child, mm, child_inherited, ancestors + [info])

    walk(root, IDENTITY, {}, [])

    # Drop the full-canvas background rect if present
    if len(boxes) > 1:
        max_area = max(b.area for b in boxes)
        boxes = [b for b in boxes if not (b.area == max_area and all(b.contains(o) for o in boxes if o is not b))]

    if skipped_curves:
        issues.append(f"WARN: SKIPPED_CURVES {skipped_curves} (curve commands not geometrically verified; inspect visually)")
    if not boxes and not segments:
        issues.append("WARN: NO_GEOMETRY (no stroked boxes/edges recognized; geometry unverified, inspect visually)")
    if any(i.startswith("NON_MONOCHROME") and "light-dark(" in i for i in issues):
        issues.append("WARN: LIGHT_DARK_COLORS (re-export Draw.io SVG with --svg-theme light)")
    return boxes, segments, issues


# --------------------------------------------------------------------------- validation


def validate_geometry(boxes: Sequence[Box], segments: Sequence[Segment]) -> List[str]:
    issues: List[str] = []

    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if boxes_overlap_strict(a, b):
                issues.append(f"OVERLAP_BOX {a.node_id} <-> {b.node_id}")
            elif not (a.is_label or b.is_label) and boxes_clearance_violation(a, b):
                issues.append(f"CLEARANCE_BOX {a.node_id} <-> {b.node_id} (< {CLEARANCE_BOX_PX:.0f}px gap)")

    for seg in segments:
        for box in boxes:
            if box.node_id in (seg.source_id, seg.target_id):
                continue
            ep1_in = box.x1 - 2 <= seg.x1 <= box.x2 + 2 and box.y1 - 2 <= seg.y1 <= box.y2 + 2
            ep2_in = box.x1 - 2 <= seg.x2 <= box.x2 + 2 and box.y1 - 2 <= seg.y2 <= box.y2 + 2
            if ep1_in and ep2_in:
                continue  # container enclosing both endpoints
            if (ep1_in or ep2_in) and seg.source_id is None and seg.target_id is None:
                continue  # SVG edge terminating at the perimeter of an unlinked node
            if segment_intersects_box_interior(seg, box):
                issues.append(
                    f"EDGE_CROSSES_BOX edge={seg.edge_id} box={box.node_id} "
                    f"seg=({seg.x1:.0f},{seg.y1:.0f})->({seg.x2:.0f},{seg.y2:.0f})"
                )

    reported = set()
    for i in range(len(segments)):
        for j in range(i + 1, len(segments)):
            a, b = segments[i], segments[j]
            if a.edge_id == b.edge_id:
                continue
            pair = tuple(sorted((a.edge_id, b.edge_id)))
            if pair in reported:
                continue
            if same_direction_collinear_overlap(a, b):
                reported.add(pair)
                issues.append(f"OVERLAP_EDGE {pair[0]} <-> {pair[1]}")
            elif parallel_edges_too_close(a, b):
                reported.add(pair)
                issues.append(f"CLEARANCE_EDGE {pair[0]} <-> {pair[1]} (< {CLEARANCE_EDGE_PX:.0f}px separation)")
    return issues


def validate_file(path: Path) -> List[str]:
    ext = path.suffix.lower()
    try:
        if ext in (".drawio", ".xml"):
            pages, issues = parse_drawio(path)
            for boxes, segments in pages:
                issues.extend(validate_geometry(boxes, segments))
        elif ext == ".svg":
            boxes, segments, issues = parse_svg(path)
            issues.extend(validate_geometry(boxes, segments))
        else:
            return [f"UNSUPPORTED_FORMAT {path.name}"]
    except ET.ParseError as exc:
        return [f"XML_PARSE_ERROR {exc}"]
    return sorted(set(issues))


def _print_warnings(warnings: List[str]) -> None:
    for warn in warnings[:5]:
        print(f"  WARN: {warn.removeprefix('WARN: ')}")
    if len(warnings) > 5:
        print(f"  ... ({len(warnings) - 5} more warnings)")


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description="Validate .svg / .drawio diagrams for monochrome, geometry, and notation rules.")
    parser.add_argument("files", nargs="+", type=Path, help="Diagram files (.svg or .drawio)")
    args = parser.parse_args(argv)

    overall_rc = 0
    for fpath in args.files:
        if not fpath.exists():
            print(f"FAIL: {fpath} (FILE_NOT_FOUND)")
            overall_rc = 1
            continue
        issues: List[str] = []
        warnings: List[str] = []
        for raw in validate_file(fpath):
            (warnings if raw.startswith("WARN:") else issues).append(raw)
        if not issues:
            print(f"PASS: {fpath}")
        else:
            overall_rc = 1
            print(f"FAIL: {fpath} ({len(issues)} issues)")
            for issue in issues[:30]:
                print(f"  - {issue}")
            if len(issues) > 30:
                print(f"  - ... ({len(issues) - 30} more)")
        _print_warnings(warnings)
    return overall_rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

<a id="scriptsvalidate_docspy"></a>

## `scripts/validate_docs.py`

```python
#!/usr/bin/env python3
"""Deterministic structure, hierarchy, and hyperlink validator for split Markdown codemaps.

Checks:
1. Root hub (README.md) exists and root directory is uncluttered (no extra root .md files).
2. Anti-monolith split compliance (Mode S/M/L split under docs/ with real hierarchy).
3. Zero broken relative links, empty links, non-portable absolute/file:// links,
   invalid external URLs, broken #heading anchors, or out-of-bounds #L<n>-L<m> ranges.
4. Zero orphan Markdown documents or orphan rendered diagrams (.png/.svg) unreachable
   from README.md.
5. Bidirectional hierarchy: every non-root doc has a `> **Up**:` line linking to README.md
   or a higher level (Related links never satisfy this).
6. Mandatory hyperlinked references: deepest leaf level (L<N>) docs, ABI docs, and INC-xx
   sections link to source files; REF-xx sections in docs/references.md contain verified clickable URLs.
7. Concrete integer levels only: rejects literal 'LN' placeholder directories or filenames.
8. Naming: lowercase hyphenated doc names; diagram names `L<k>[.<m>]-<viewpoint>-<entity>.<ext>`
   with prefix level equal to the diagrams/L<k>/ folder; each diagram ships source + .svg + .png.
9. Mode-specific expected files (warnings only).

Outputs ultra-compact PASS/FAIL lines to minimize LLM context token consumption.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from urllib.parse import unquote, urlparse

LINE_RANGE_RE = re.compile(r"^L(\d+)(?:-L(\d+))?$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
HTML_ANCHOR_RE = re.compile(r"""<a\b[^>]*(?:id|name)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
REF_DEF_RE = re.compile(r"^\s*\[([^\]]+)\]:\s*(\S+)")
WINDOWS_ABS_RE = re.compile(r"^[A-Za-z]:[\\/]")
LEVEL_DIR_RE = re.compile(r"^L(\d+)$")
LITERAL_LN_DIR_RE = re.compile(r"^ln$", re.IGNORECASE)
LITERAL_LN_FILE_RE = re.compile(r"^ln[._-]", re.IGNORECASE)
UP_NAV_RE = re.compile(r"^\s*>?\s*\*{0,2}Up:?\*{0,2}\s*:?", re.IGNORECASE)
DOC_NAME_RE = re.compile(r"^(?:README|[a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
DIAGRAM_NAME_RE = re.compile(r"^L(\d+)(?:\.\d+)*-[a-z0-9]+(?:-[a-z0-9]+)*\.(drawio|mmd|tex|svg|png)$")
DIAGRAM_SOURCE_EXTS = (".drawio", ".mmd", ".tex")


@dataclass(frozen=True)
class LinkOccurrence:
    line: int
    raw_target: str
    is_image: bool


def _strip_inline_md(text: str) -> str:
    # Replace inline links/images [label](url) -> label
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    # Code spans keep their literal content; elsewhere drop emphasis markers only
    # (`*`, `~`, and `_` at word edges), keeping intra-word underscores (snake_case).
    out: List[str] = []
    for idx, part in enumerate(re.split(r"(`+[^`]*`+)", text)):
        if idx % 2 == 1:
            out.append(part.strip("`"))
        else:
            part = re.sub(r"[*~]", "", part)
            part = re.sub(r"(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])", "", part)
            out.append(part)
    return "".join(out).strip()


def gfm_slug(heading_text: str) -> str:
    """Compute GitHub-Flavored Markdown heading slug."""
    cleaned = _strip_inline_md(heading_text).lower()
    out_chars: List[str] = []
    for ch in cleaned:
        if ch.isalnum() or ch in (" ", "-", "_"):
            out_chars.append(ch)
    return "".join(out_chars).replace(" ", "-")


def parse_markdown(
    path: Path,
) -> Tuple[List[LinkOccurrence], Set[str], Dict[str, List[LinkOccurrence]], List[LinkOccurrence]]:
    """Parse a Markdown file outside fenced code blocks.

    Returns:
        links: All link/image occurrences in the document.
        anchors: Set of valid GFM heading slugs and HTML anchor IDs.
        h3_sections: Map of exact ### heading text -> links inside that subsection.
        up_links: Links on a `**Up**:` navigation line.
    """
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    links: List[LinkOccurrence] = []
    anchors: Set[str] = set()
    slug_counts: Dict[str, int] = {}
    h3_sections: Dict[str, List[LinkOccurrence]] = {}
    up_links: List[LinkOccurrence] = []

    in_fence = False
    fence_char = ""
    fence_len = 0
    current_h3: Optional[str] = None

    for lineno, line in enumerate(lines, start=1):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            token = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = token[0]
                fence_len = len(token)
                continue
            if token[0] == fence_char and len(token) >= fence_len and line.strip() == token:
                in_fence = False
                fence_char = ""
                fence_len = 0
                continue

        if in_fence:
            continue

        # Collect HTML anchors
        for anchor_match in HTML_ANCHOR_RE.finditer(line):
            anchors.add(anchor_match.group(1).strip().lower())

        # Collect headings & track ### sections
        h_match = HEADING_RE.match(line)
        if h_match:
            hashes, title = h_match.group(1), h_match.group(2).strip()
            base_slug = gfm_slug(title)
            if base_slug:
                count = slug_counts.get(base_slug, 0)
                slug_counts[base_slug] = count + 1
                slug = base_slug if count == 0 else f"{base_slug}-{count}"
                anchors.add(slug)
            if len(hashes) == 3:
                current_h3 = title
                h3_sections.setdefault(current_h3, [])
            elif len(hashes) <= 2:
                current_h3 = None

        # Reference-style link definitions: [id]: target
        ref_match = REF_DEF_RE.match(line)
        if ref_match:
            target = ref_match.group(2).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            occ = LinkOccurrence(line=lineno, raw_target=target, is_image=False)
            links.append(occ)
            if current_h3 is not None:
                h3_sections[current_h3].append(occ)
            continue

        # Scan inline links/images while skipping standalone inline code spans
        line_links = _scan_inline_links(line, lineno)
        links.extend(line_links)
        if UP_NAV_RE.match(line) and re.search(r"\bUp\b", line):
            up_links.extend(line_links)
        if current_h3 is not None:
            h3_sections[current_h3].extend(line_links)

    return links, anchors, h3_sections, up_links


def _scan_inline_links(line: str, lineno: int) -> List[LinkOccurrence]:
    """Extract [text](target) and ![alt](target) occurrences outside inline code spans."""
    results: List[LinkOccurrence] = []
    n = len(line)
    i = 0

    while i < n:
        ch = line[i]
        # Skip escaped chars
        if ch == "\\":
            i += 2
            continue
        # Skip inline code span outside link text
        if ch == "`":
            ticks = 1
            while i + ticks < n and line[i + ticks] == "`":
                ticks += 1
            end = line.find("`" * ticks, i + ticks)
            i = (end + ticks) if end != -1 else (i + ticks)
            continue

        is_image = False
        if ch == "!" and i + 1 < n and line[i + 1] == "[":
            is_image = True
            start_bracket = i + 1
        elif ch == "[":
            start_bracket = i
        else:
            i += 1
            continue

        # Find matching ']' allowing nested brackets and inline code inside [...]
        j = start_bracket + 1
        depth = 1
        while j < n and depth > 0:
            c = line[j]
            if c == "\\":
                j += 2
                continue
            if c == "`":
                ticks = 1
                while j + ticks < n and line[j + ticks] == "`":
                    ticks += 1
                end = line.find("`" * ticks, j + ticks)
                j = (end + ticks) if end != -1 else (j + ticks)
                continue
            if c == "[":
                depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0:
                    break
            j += 1

        if depth != 0 or j + 1 >= n or line[j + 1] != "(":
            i = start_bracket + 1
            continue

        # Parse (target "optional title") allowing balanced parentheses
        k = j + 2
        paren_depth = 1
        while k < n and paren_depth > 0:
            c = line[k]
            if c == "\\":
                k += 2
                continue
            if c == "(":
                paren_depth += 1
            elif c == ")":
                paren_depth -= 1
                if paren_depth == 0:
                    break
            k += 1

        if paren_depth != 0:
            i = start_bracket + 1
            continue

        raw_inner = line[j + 2 : k].strip()
        target = _extract_target_from_parens(raw_inner)
        results.append(LinkOccurrence(line=lineno, raw_target=target, is_image=is_image))
        i = k + 1

    return results


def _extract_target_from_parens(inner: str) -> str:
    if not inner:
        return ""
    if inner.startswith("<"):
        end = inner.find(">")
        if end != -1:
            return inner[1:end].strip()
    # Strip optional link title after whitespace: url "title" or url 'title'
    parts = re.split(r"""\s+(?=["'(])""", inner, maxsplit=1)
    return parts[0].strip()


def _rel_display(path: Path, base: Path) -> str:
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.as_posix()


def _is_inside(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _line_count(path: Path, cache: Dict[Path, int]) -> int:
    resolved = path.resolve()
    if resolved not in cache:
        try:
            with resolved.open("r", encoding="utf-8", errors="replace") as fh:
                cache[resolved] = sum(1 for _ in fh)
        except OSError:
            cache[resolved] = -1
    return cache[resolved]


def validate_codemap(
    output_root: Path,
    mode: str,
    check_sources: bool = True,
) -> Tuple[List[str], List[str], Dict[str, int]]:
    """Validate split Markdown hierarchy, reachability, navigation, and hyperlinks."""
    errors: List[str] = []
    warnings: List[str] = []

    root = output_root.resolve()
    if not root.is_dir():
        return [f"MISSING_ROOT: directory not found ({output_root})"], [], {}

    readme = (root / "README.md").resolve()
    docs_dir = (root / "docs").resolve()
    diagrams_dir = (root / "diagrams").resolve()

    if not readme.is_file():
        errors.append("MISSING_ROOT: README.md not found at output root")

    all_md: List[Path] = sorted(p.resolve() for p in root.rglob("*.md") if p.is_file())
    docs_md: List[Path] = (
        sorted(p.resolve() for p in docs_dir.rglob("*.md") if p.is_file())
        if docs_dir.is_dir()
        else []
    )
    root_extra_md = [p for p in root.glob("*.md") if p.resolve() != readme]

    for extra in root_extra_md:
        errors.append(
            f"ROOT_CLUTTER: {_rel_display(extra, root)} sits at root; split docs must live under docs/"
        )

    # Reject literal 'LN' placeholder dirs/files (must use concrete integer levels: L3, L4, L5, ...)
    for scan_root in (docs_dir, diagrams_dir):
        if not scan_root.is_dir():
            continue
        for item in sorted(scan_root.rglob("*")):
            if item.is_dir() and LITERAL_LN_DIR_RE.match(item.name):
                errors.append(
                    f"LITERAL_LN_PLACEHOLDER: {_rel_display(item, root)} uses literal 'LN'; use a concrete integer level (e.g., L3, L4, L5, L6)"
                )
            elif item.is_file() and LITERAL_LN_FILE_RE.match(item.name):
                errors.append(
                    f"LITERAL_LN_PLACEHOLDER: {_rel_display(item, root)} uses literal 'LN' prefix; use a concrete integer level (e.g., L4.1-...)"
                )

    # Anti-monolith & mode hierarchy checks
    doc_level_nums: List[int] = []
    if docs_dir.is_dir():
        for p in docs_dir.iterdir():
            if p.is_dir():
                m = LEVEL_DIR_RE.match(p.name)
                if m:
                    doc_level_nums.append(int(m.group(1)))

    if not docs_dir.is_dir() or len(docs_md) < 1:
        errors.append(
            "MONOLITH_DOC: docs/ is missing or contains no split Markdown files (never deliver a single monolithic file)"
        )
    else:
        if mode == "M" and len(docs_md) < 2:
            errors.append(
                f"MONOLITH_DOC: Mode M requires >=2 split Markdown files under docs/ (found {len(docs_md)})"
            )
        if mode == "L":
            if len(docs_md) < 3 or len(set(doc_level_nums)) < 2:
                errors.append(
                    f"MONOLITH_DOC: Mode L requires >=3 docs across >=2 numeric level dirs (L0..L<N>); found {len(docs_md)} docs, {len(set(doc_level_nums))} levels"
                )

    if diagrams_dir.is_dir():
        diag_levels = {
            p.name
            for p in diagrams_dir.iterdir()
            if p.is_dir() and LEVEL_DIR_RE.match(p.name)
        }
        if len(diag_levels) >= 2 and len(docs_md) < 2:
            errors.append(
                f"MONOLITH_DOC: diagrams/ spans {len(diag_levels)} levels ({sorted(diag_levels)}) but docs/ has only {len(docs_md)} file(s)"
            )

    # Parse all Markdown files once
    parsed_links: Dict[Path, List[LinkOccurrence]] = {}
    parsed_anchors: Dict[Path, Set[str]] = {}
    parsed_h3: Dict[Path, Dict[str, List[LinkOccurrence]]] = {}
    parsed_up: Dict[Path, List[LinkOccurrence]] = {}

    for md_path in all_md:
        links, anchors, h3_sections, up_links = parse_markdown(md_path)
        parsed_links[md_path] = links
        parsed_anchors[md_path] = anchors
        parsed_h3[md_path] = h3_sections
        parsed_up[md_path] = up_links

    # Validate links and build adjacency graph
    md_edges: Dict[Path, Set[Path]] = {p: set() for p in all_md}
    referenced_diagrams: Dict[Path, Set[Path]] = {p: set() for p in all_md}
    source_links_by_doc: Dict[Path, int] = {p: 0 for p in all_md}
    line_count_cache: Dict[Path, int] = {}
    total_links = 0

    def _classify_and_check_link(
        src_md: Path, occ: LinkOccurrence
    ) -> Tuple[Optional[Path], bool, bool]:
        """Validate one link. Returns (resolved_local_path, is_source_link, is_external_http)."""
        raw = occ.raw_target
        rel_src = _rel_display(src_md, root)

        if not raw:
            errors.append(f"EMPTY_LINK: {rel_src}:{occ.line} has empty link target ()")
            return None, False, False

        lower = raw.lower()
        if lower.startswith("file://"):
            errors.append(
                f"NON_PORTABLE_LINK: {rel_src}:{occ.line} uses file:// URL ({raw}); use relative paths"
            )
            return None, False, False

        if lower.startswith(("http://", "https://")):
            parsed_url = urlparse(raw)
            if not parsed_url.netloc or any(ch.isspace() for ch in raw):
                errors.append(
                    f"INVALID_EXTERNAL_URL: {rel_src}:{occ.line} malformed URL ({raw})"
                )
                return None, False, False
            return None, False, True

        if lower.startswith("mailto:"):
            return None, False, False

        # Pure in-document anchor (#slug)
        if raw.startswith("#"):
            frag = unquote(raw[1:]).strip().lower()
            if not frag or frag not in parsed_anchors.get(src_md, set()):
                errors.append(
                    f"BROKEN_ANCHOR: {rel_src}:{occ.line} anchor #{frag} not found in {rel_src}"
                )
            return src_md, False, False

        # Reject absolute local filesystem paths
        if raw.startswith("/") or WINDOWS_ABS_RE.match(raw):
            errors.append(
                f"NON_PORTABLE_LINK: {rel_src}:{occ.line} uses absolute path ({raw}); use relative paths"
            )
            return None, False, False

        # Split path and optional #fragment (ignore query strings if any)
        path_part, _, frag_part = raw.partition("#")
        path_part = path_part.split("?", 1)[0]
        decoded_path = unquote(path_part)
        target = (src_md.parent / decoded_path).resolve()

        if not target.exists():
            errors.append(
                f"BROKEN_LINK: {rel_src}:{occ.line} target not found ({raw})"
            )
            return None, False, False

        # Check fragment if present
        has_line_anchor = False
        if frag_part:
            frag = unquote(frag_part).strip()
            if target.is_file() and target.suffix.lower() == ".md":
                if target not in parsed_anchors:
                    # External markdown outside output-root: parse anchors on demand
                    _, ext_anchors, _, _ = parse_markdown(target)
                    parsed_anchors[target] = ext_anchors
                if frag.lower() not in parsed_anchors[target]:
                    errors.append(
                        f"BROKEN_ANCHOR: {rel_src}:{occ.line} anchor #{frag} not found in {path_part}"
                    )
            elif target.is_file():
                lm = LINE_RANGE_RE.match(frag)
                if lm:
                    has_line_anchor = True
                    start_l = int(lm.group(1))
                    end_l = int(lm.group(2)) if lm.group(2) else start_l
                    total_l = _line_count(target, line_count_cache)
                    if start_l < 1 or end_l < start_l or (total_l >= 0 and end_l > total_l):
                        errors.append(
                            f"INVALID_LINE_RANGE: {rel_src}:{occ.line} #{frag} out of range (1..{total_l}) for {path_part}"
                        )

        # Classify whether this link points to a source file (outside docs/ and diagrams/)
        in_docs = _is_inside(target, docs_dir) if docs_dir.is_dir() else False
        in_diags = _is_inside(target, diagrams_dir) if diagrams_dir.is_dir() else False
        is_root_readme = target == readme
        is_source = (
            target.is_file()
            and not in_docs
            and not in_diags
            and not is_root_readme
        ) or (has_line_anchor and target.suffix.lower() != ".md")

        return target, is_source, False

    for md_path in all_md:
        for occ in parsed_links[md_path]:
            total_links += 1
            target, is_source, _ = _classify_and_check_link(md_path, occ)
            if target is None:
                continue
            if target in md_edges and target != md_path:
                md_edges[md_path].add(target)
            if diagrams_dir.is_dir() and _is_inside(target, diagrams_dir) and target.is_file():
                referenced_diagrams[md_path].add(target)
            if is_source:
                source_links_by_doc[md_path] += 1

    # Reachability BFS from README.md
    reachable_md: Set[Path] = set()
    if readme.is_file() and readme in md_edges:
        queue: deque[Path] = deque([readme])
        reachable_md.add(readme)
        while queue:
            cur = queue.popleft()
            for nxt in md_edges.get(cur, set()):
                if nxt not in reachable_md:
                    reachable_md.add(nxt)
                    queue.append(nxt)

    for md_path in all_md:
        if md_path not in reachable_md:
            errors.append(
                f"ORPHAN_DOC: {_rel_display(md_path, root)} is not reachable from README.md"
            )

    # Check orphan rendered diagrams (.png, .svg)
    rendered_diagrams: List[Path] = []
    if diagrams_dir.is_dir():
        rendered_diagrams = sorted(
            p.resolve()
            for p in diagrams_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in (".png", ".svg")
        )
        reachable_diagrams: Set[Path] = set()
        for md_path in reachable_md:
            reachable_diagrams.update(referenced_diagrams.get(md_path, set()))
        for diag in rendered_diagrams:
            if diag not in reachable_diagrams:
                errors.append(
                    f"ORPHAN_DIAGRAM: {_rel_display(diag, root)} is not linked from any reachable Markdown doc"
                )

    # Check directional upward navigation on every non-root doc
    def _doc_depth(p: Path) -> int:
        return len(p.relative_to(root).parts) - 1

    def _doc_level(p: Path) -> Optional[int]:
        try:
            rel_parts = p.relative_to(docs_dir).parts
        except ValueError:
            return None
        if rel_parts:
            m = LEVEL_DIR_RE.match(rel_parts[0])
            if m:
                return int(m.group(1))
        return None

    def _is_upward(src: Path, target: Path) -> bool:
        if target == readme:
            return True
        cur_level, tgt_level = _doc_level(src), _doc_level(target)
        if cur_level is not None and tgt_level is not None:
            return tgt_level < cur_level
        return _doc_depth(target) < _doc_depth(src)

    # Only links on the `> **Up**:` navigation line count (Related links never satisfy Up).
    for md_path in docs_md:
        up_targets = []
        for occ in parsed_up.get(md_path, []):
            raw = occ.raw_target
            if not raw or raw.startswith(("#", "http://", "https://", "mailto:", "file://", "/")):
                continue
            path_part = unquote(raw.partition("#")[0].split("?", 1)[0])
            up_targets.append((md_path.parent / path_part).resolve())
        if not up_targets:
            errors.append(
                f"MISSING_UP_NAV: {_rel_display(md_path, root)} has no '> **Up**:' navigation line with links"
            )
        elif not any(_is_upward(md_path, t) for t in up_targets):
            errors.append(
                f"MISSING_UP_NAV: {_rel_display(md_path, root)} '**Up**:' links do not point to README.md or a higher level"
            )

    # Naming rules: lowercase hyphenated docs; diagram prefix level matches its folder level
    for md_path in docs_md:
        if not DOC_NAME_RE.match(md_path.name):
            errors.append(
                f"BAD_FILENAME: {_rel_display(md_path, root)} must be lowercase hyphenated (e.g., alloc-page.md)"
            )
    if diagrams_dir.is_dir():
        for item in sorted(diagrams_dir.rglob("*")):
            if not item.is_file():
                continue
            rel = _rel_display(item, root)
            m = DIAGRAM_NAME_RE.match(item.name)
            if not m:
                errors.append(
                    f"BAD_FILENAME: {rel} must match L<k>[.<m>]-<viewpoint>-<entity>.<drawio|mmd|tex|svg|png>"
                )
                continue
            top = item.resolve().relative_to(diagrams_dir).parts[0]
            lvl = LEVEL_DIR_RE.match(top)
            if lvl and lvl.group(1) != m.group(1):
                errors.append(f"LEVEL_MISMATCH: {rel} prefix L{m.group(1)} sits under diagrams/{top}/")
        # Every rendered diagram ships as a complete set: source + .svg + .png
        stems: Dict[Path, Set[str]] = {}
        for item in diagrams_dir.rglob("*"):
            if item.is_file():
                stems.setdefault(item.with_suffix(""), set()).add(item.suffix.lower())
        for stem, exts in sorted(stems.items()):
            missing = []
            if ".svg" not in exts:
                missing.append(".svg")
            if ".png" not in exts:
                missing.append(".png")
            if not exts & set(DIAGRAM_SOURCE_EXTS):
                missing.append("source (.drawio/.mmd/.tex)")
            if missing:
                errors.append(
                    f"INCOMPLETE_DIAGRAM_SET: {_rel_display(stem, root)} missing {', '.join(missing)}"
                )

    # Mode-specific expected files (warnings: content may legitimately be inapplicable)
    expected: List[str] = []
    if mode in ("M", "L"):
        expected.append("docs/inconsistency-report.md")
    if mode == "L":
        expected += ["docs/L0/system-context.md", "docs/L1/subsystems.md"]
    for rel in expected:
        if not (root / rel).is_file():
            warnings.append(f"EXPECTED_FILE: {rel} not found for mode {mode}")

    # Check mandatory source-code links in deepest concrete leaf level (L<N>) docs and any abi-*.md doc
    if check_sources and docs_dir.is_dir():
        leaf_level_dir: Optional[Path] = (
            (docs_dir / f"L{max(doc_level_nums)}").resolve()
            if doc_level_nums
            else None
        )
        for md_path in docs_md:
            is_leaf_doc = (
                leaf_level_dir is not None
                and _is_inside(md_path, leaf_level_dir)
                and md_path.name != "index.md"
            )
            is_abi_doc = md_path.name.startswith("abi-")
            if (is_leaf_doc or is_abi_doc) and source_links_by_doc.get(md_path, 0) == 0:
                errors.append(
                    f"MISSING_SOURCE_LINK: {_rel_display(md_path, root)} has zero clickable hyperlinks to source files"
                )

    # Check INC-xx source links in docs/inconsistency-report.md
    inc_doc = (docs_dir / "inconsistency-report.md").resolve()
    if check_sources and inc_doc in parsed_h3:
        for h3_title, occs in parsed_h3[inc_doc].items():
            if re.match(r"^INC-\d+", h3_title):
                has_src = False
                for occ in occs:
                    raw = occ.raw_target
                    if not raw or raw.startswith(("#", "http://", "https://", "mailto:", "file://", "/")):
                        continue
                    path_part = unquote(raw.partition("#")[0].split("?", 1)[0])
                    target = (inc_doc.parent / path_part).resolve()
                    in_docs = _is_inside(target, docs_dir)
                    in_diags = _is_inside(target, diagrams_dir) if diagrams_dir.is_dir() else False
                    if target.is_file() and not in_docs and not in_diags and target != readme:
                        has_src = True
                        break
                if not has_src:
                    errors.append(
                        f"MISSING_SOURCE_LINK: docs/inconsistency-report.md section '### {h3_title}' has no clickable source-file hyperlink"
                    )

    # Check REF-xx clickable URLs in docs/references.md
    ref_doc = (docs_dir / "references.md").resolve()
    if ref_doc in parsed_h3:
        for h3_title, occs in parsed_h3[ref_doc].items():
            if re.match(r"^REF-\d+", h3_title):
                has_url = any(
                    occ.raw_target.lower().startswith(("http://", "https://"))
                    for occ in occs
                )
                if not has_url:
                    errors.append(
                        f"UNLINKED_REF: docs/references.md section '### {h3_title}' has no verified clickable http(s) URL/DOI"
                    )

    stats = {
        "docs": len(all_md),
        "diagrams": len(rendered_diagrams),
        "links": total_links,
    }
    return errors, warnings, stats


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate split Markdown codemap hierarchy, reachability, navigation, and hyperlinks."
    )
    parser.add_argument("output_root", type=Path, help="Path to codemap output root directory")
    parser.add_argument(
        "--mode",
        choices=("S", "M", "L"),
        default="M",
        help="Execution Mode (S, M, or L); controls anti-monolith depth checks (default: M)",
    )
    parser.add_argument(
        "--no-source-check",
        action="store_true",
        help="Skip checking that leaf L<N> docs, ABI docs, and INC-xx entries link to external source files",
    )
    args = parser.parse_args(argv)

    errors, warnings, stats = validate_codemap(
        output_root=args.output_root,
        mode=args.mode,
        check_sources=not args.no_source_check,
    )

    for w in warnings:
        print(f"WARN: {w}")

    if errors:
        print(f"FAIL ({len(errors)} issue(s)): {args.output_root}")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"PASS: {args.output_root} "
        f"(mode={args.mode}, docs={stats.get('docs', 0)}, "
        f"diagrams={stats.get('diagrams', 0)}, links={stats.get('links', 0)})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

<a id="teststest_validatorspy"></a>

## `tests/test_validators.py`

```python
#!/usr/bin/env python3
"""Regression tests for scripts/validate_diagram.py and scripts/validate_docs.py.

Run (stdlib only, no pytest required):
    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import base64
import sys
import tempfile
import textwrap
import unittest
import zlib
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))

import validate_diagram as vd  # noqa: E402
import validate_docs as vdoc  # noqa: E402

CELL = (
    '<mxCell id="{id}" value="{value}" style="{style}fillColor=#FFFFFF;strokeColor=#000000;" '
    'vertex="1" parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
)


def model(*cells: str) -> str:
    return '<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel>"


def cell(cid: str, x: int, y: int, w: int = 100, h: int = 50, value: str = "", style: str = "", parent: str = "1") -> str:
    return CELL.format(id=cid, value=value, style=style, parent=parent, x=x, y=y, w=w, h=h)


def compressed_drawio(xml: str) -> str:
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    data = c.compress(quote(xml, safe="").encode()) + c.flush()
    return f'<mxfile><diagram id="p" name="P">{base64.b64encode(data).decode()}</diagram></mxfile>'


class DiagramValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())

    def run_on(self, name: str, content: str) -> list:
        path = self.tmp / name
        path.write_text(content, encoding="utf-8")
        return [i for i in vd.validate_file(path) if not i.startswith("WARN:")]

    def kinds(self, issues: list) -> set:
        return {i.split()[0] for i in issues}

    # --- good fixtures (real Draw.io 29 output) --------------------------------
    def test_good_fixtures_pass(self) -> None:
        for name in ("good.drawio", "good.svg"):
            with self.subTest(name=name):
                self.assertEqual(vd.validate_file(FIXTURES / name), [])

    # --- P0 regressions --------------------------------------------------------
    def test_compressed_drawio_is_inflated(self) -> None:
        xml = model(cell("a", 0, 0), cell("b", 50, 20))
        self.assertIn("OVERLAP_BOX", self.kinds(self.run_on("c.drawio", compressed_drawio(xml))))

    def test_empty_drawio_fails(self) -> None:
        self.assertIn("EMPTY_DIAGRAM", self.kinds(self.run_on("e.drawio", "<mxfile></mxfile>")))

    def test_multipage_pages_are_independent(self) -> None:
        page = model(cell("a", 0, 0))
        xml = f'<mxfile><diagram name="p1">{page}</diagram><diagram name="p2">{page}</diagram></mxfile>'
        self.assertEqual(self.run_on("m.drawio", xml), [])

    def test_html_label_ascii_math_and_color(self) -> None:
        # Draw.io stores HTML labels XML-escaped: tags single-escaped, literal '<' text double-escaped.
        label = "x &amp;lt;= 2 &lt;font color=&quot;#ff0000&quot;&gt;y&lt;/font&gt;"
        issues = self.run_on("h.drawio", model(cell("a", 0, 0, value=label, style="html=1;")))
        self.assertIn("ASCII_MATH", self.kinds(issues))
        self.assertIn("NON_MONOCHROME", self.kinds(issues))

    def test_ascii_stereotype_flagged(self) -> None:
        issues = self.run_on("s.drawio", model(cell("a", 0, 0, value="&lt;&lt;interface&gt;&gt; Foo")))
        self.assertIn("ASCII_MATH", self.kinds(issues))

    def test_container_relative_waypoints(self) -> None:
        # Edge inside container at offset (200,0); waypoint (60,25) is relative -> absolute (260,25),
        # which routes around, not through, box "mid" at absolute (320..360).
        xml = model(
            cell("pkg", 200, 0, 400, 200),
            cell("a", 10, 0, 40, 50, parent="pkg"),
            cell("mid", 120, 0, 40, 50, parent="pkg"),
            cell("b", 120, 130, 40, 50, parent="pkg"),
            '<mxCell id="e" edge="1" parent="pkg" source="a" target="b" '
            'style="exitX=0.5;exitY=1;entryX=0;entryY=0.5;strokeColor=#000000;">'
            '<mxGeometry relative="1" as="geometry"><Array as="points">'
            '<mxPoint x="30" y="155"/></Array></mxGeometry></mxCell>',
        )
        self.assertNotIn("EDGE_CROSSES_BOX", self.kinds(self.run_on("w.drawio", xml)))

    def test_css_styled_svg_geometry(self) -> None:
        svg = textwrap.dedent("""\
            <svg xmlns="http://www.w3.org/2000/svg">
            <style>#m .node rect{stroke:#000;fill:#fff}#m .edge{stroke:#000;fill:none}</style>
            <g id="m"><g class="node"><rect x="0" y="0" width="100" height="50"/></g>
            <g class="node" transform="translate(50,20)"><rect width="100" height="50"/></g>
            <path class="edge" d="M0,200 L300,200"/><path class="edge" d="M0,200 L300,200"/></g></svg>""")
        kinds = self.kinds(self.run_on("m.svg", svg))
        self.assertTrue({"OVERLAP_BOX", "OVERLAP_EDGE"} <= kinds, kinds)

    def test_foreignobject_label_checked(self) -> None:
        svg = '<svg xmlns="http://www.w3.org/2000/svg"><foreignObject><div>x &lt;= 2^32</div></foreignObject></svg>'
        self.assertIn("ASCII_MATH", self.kinds(self.run_on("f.svg", svg)))

    def test_css_color_flagged(self) -> None:
        svg = '<svg xmlns="http://www.w3.org/2000/svg"><style>.a{fill:#ff0000}</style></svg>'
        self.assertIn("NON_MONOCHROME", self.kinds(self.run_on("c.svg", svg)))

    def test_light_dark_requires_light_scheme(self) -> None:
        body = '<rect width="10" height="10" style="fill: light-dark(#fff, #121212)"/></svg>'
        auto = '<svg xmlns="http://www.w3.org/2000/svg">' + body
        light = '<svg xmlns="http://www.w3.org/2000/svg" style="color-scheme: light;">' + body
        self.assertIn("NON_MONOCHROME", self.kinds(self.run_on("auto.svg", auto)))
        self.assertEqual(self.run_on("light.svg", light), [])

    def test_multi_subpath_does_not_bridge(self) -> None:
        # Two separate subpaths must not create a bridging segment through the box.
        svg = textwrap.dedent("""\
            <svg xmlns="http://www.w3.org/2000/svg">
            <rect x="100" y="100" width="100" height="100" stroke="#000" fill="#fff"/>
            <path d="M0,150 L50,150 M250,150 L300,150" stroke="#000" fill="none"/></svg>""")
        self.assertNotIn("EDGE_CROSSES_BOX", self.kinds(self.run_on("p.svg", svg)))

    def test_percent_rgb_white_is_monochrome(self) -> None:
        self.assertTrue(vd.is_monochrome_color("rgb(100%, 100%, 100%)"))
        self.assertTrue(vd.is_monochrome_color("rgba(0 0 0 / 100%)"))
        self.assertFalse(vd.is_monochrome_color("rgb(100%, 0%, 0%)"))

    def test_matrix_transform_applied(self) -> None:
        svg = textwrap.dedent("""\
            <svg xmlns="http://www.w3.org/2000/svg">
            <rect x="0" y="0" width="100" height="50" stroke="#000" fill="#fff"/>
            <g transform="matrix(1 0 0 1 50 20)"><rect width="100" height="50" stroke="#000" fill="#fff"/></g></svg>""")
        self.assertIn("OVERLAP_BOX", self.kinds(self.run_on("t.svg", svg)))


class DocsValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Path(tempfile.mkdtemp())
        (self.repo / "src").mkdir()
        (self.repo / "src" / "page.c").write_text("".join(f"line {i}\n" for i in range(1, 51)))
        self.out = self.repo / "codemap"

    def write(self, rel: str, text: str) -> None:
        p = self.out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(text), encoding="utf-8")

    def base_tree(self) -> None:
        self.write("README.md", """\
            # Demo — Codemap (Mode S)
            - [alloc_page](docs/L2/mm/page/alloc-page.md#alloc_page)
            """)
        self.write("docs/L2/mm/page/alloc-page.md", """\
            # L2: `alloc_page` Walkthrough

            > **Up**: [Codemap Root](../../../../README.md)
            > **Related**: [References](../../../references.md)

            ### alloc_page
            [`src/page.c:10-20`](../../../../../src/page.c#L10-L20)
            """)
        self.write("docs/references.md", """\
            # References
            > **Up**: [Codemap Root](../README.md)
            ### REF-01
            [OMG UML 2.5.1](https://www.omg.org/spec/UML/2.5.1)
            """)

    def validate(self, mode: str = "S") -> tuple:
        errors, warnings, _ = vdoc.validate_codemap(self.out, mode)
        return errors, warnings

    def test_valid_tree_passes(self) -> None:
        self.base_tree()
        errors, _ = self.validate()
        self.assertEqual(errors, [])

    def test_snake_case_anchor_slug(self) -> None:
        self.assertEqual(vdoc.gfm_slug("alloc_page()"), "alloc_page")
        self.assertEqual(vdoc.gfm_slug("`__init__`"), "__init__")
        self.assertEqual(vdoc.gfm_slug("__bold__ text"), "bold-text")

    def test_related_link_does_not_satisfy_up(self) -> None:
        self.base_tree()
        self.write("docs/L2/mm/page/alloc-page.md", """\
            # L2: alloc

            > **Related**: [References](../../../references.md)

            [`src/page.c`](../../../../../src/page.c#L1)
            [root](../../../../README.md)
            """)
        errors, _ = self.validate()
        self.assertTrue(any(e.startswith("MISSING_UP_NAV") for e in errors), errors)

    def test_bad_names_and_incomplete_diagram_set(self) -> None:
        self.base_tree()
        self.write("docs/L2/mm/page/Alloc_Page.md", "# x\n> **Up**: [Root](../../../../README.md)\n")
        (self.out / "diagrams" / "L2").mkdir(parents=True)
        (self.out / "diagrams" / "L2" / "L1.1-cfg-alloc.png").write_bytes(b"")
        errors, _ = self.validate()
        joined = "\n".join(errors)
        for code in ("BAD_FILENAME", "LEVEL_MISMATCH", "INCOMPLETE_DIAGRAM_SET"):
            self.assertIn(code, joined)

    def test_literal_ln_rejected(self) -> None:
        self.base_tree()
        self.write("docs/LN/x.md", "# x\n> **Up**: [Root](../../README.md)\n")
        errors, _ = self.validate()
        self.assertTrue(any(e.startswith("LITERAL_LN_PLACEHOLDER") for e in errors))

    def test_out_of_range_line_anchor(self) -> None:
        self.base_tree()
        self.write("docs/L2/mm/page/alloc-page.md", """\
            # L2: alloc
            > **Up**: [Codemap Root](../../../../README.md)
            ### alloc_page
            [`src/page.c:90`](../../../../../src/page.c#L90)
            """)
        errors, _ = self.validate()
        self.assertTrue(any(e.startswith("INVALID_LINE_RANGE") for e in errors), errors)

    def test_mode_l_expected_files_warn(self) -> None:
        self.base_tree()
        _, warnings = self.validate("L")
        self.assertTrue(any("docs/L0/system-context.md" in w for w in warnings), warnings)


if __name__ == "__main__":
    unittest.main()
```

<a id="testsfixturesgooddrawio"></a>

## `tests/fixtures/good.drawio`

```drawio
<mxfile host="test"><diagram id="p1" name="L1.1"><mxGraphModel><root>
<mxCell id="0"/><mxCell id="1" parent="0"/>
<mxCell id="pkg" value="«package» core" style="rounded=0;fillColor=#FFFFFF;strokeColor=#000000;fontColor=#000000;verticalAlign=top;" vertex="1" parent="1"><mxGeometry x="20" y="20" width="420" height="200" as="geometry"/></mxCell>
<mxCell id="a" value="Parser" style="rounded=0;html=1;fillColor=#FFFFFF;strokeColor=#000000;fontColor=#000000;" vertex="1" parent="pkg"><mxGeometry x="30" y="60" width="120" height="60" as="geometry"/></mxCell>
<mxCell id="b" value="Lexer" style="rounded=0;html=1;fillColor=#FFFFFF;strokeColor=#000000;fontColor=#000000;" vertex="1" parent="pkg"><mxGeometry x="270" y="60" width="120" height="60" as="geometry"/></mxCell>
<mxCell id="e1" value="«use»" style="edgeStyle=orthogonalEdgeStyle;html=1;dashed=1;endArrow=open;endFill=0;strokeColor=#000000;fontColor=#000000;labelBackgroundColor=#FFFFFF;exitX=1;exitY=0.5;entryX=0;entryY=0.5;" edge="1" parent="pkg" source="a" target="b"><mxGeometry relative="1" as="geometry"/></mxCell>
</root></mxGraphModel></diagram></mxfile>
```

<a id="testsfixturesgoodsvg"></a>

## `tests/fixtures/good.svg`

```svg
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<svg xmlns="http://www.w3.org/2000/svg" style="background: transparent; background-color: transparent; color-scheme: light;" xmlns:xlink="http://www.w3.org/1999/xlink" version="1.1" width="482px" height="262px" viewBox="0 0 482 262"><defs/><g><g data-cell-id="0"><g data-cell-id="1"><g data-cell-id="pkg"><g transform="translate(0.5,0.5)"><rect x="20" y="20" width="420" height="200" fill="#ffffff" stroke="#000000" pointer-events="all" style="fill: light-dark(rgb(255, 255, 255), rgb(18, 18, 18)); stroke: light-dark(rgb(0, 0, 0), rgb(237, 237, 237));"/></g><g><g fill="#000000" font-family="Helvetica" text-anchor="middle" font-size="12px" style="fill: light-dark(rgb(0, 0, 0), rgb(237, 237, 237));"><text x="230" y="38">«package» core</text></g></g><g data-cell-id="a"><g transform="translate(0.5,0.5)"><rect x="50" y="80" width="120" height="60" fill="#ffffff" stroke="#000000" pointer-events="all" style="fill: light-dark(rgb(255, 255, 255), rgb(18, 18, 18)); stroke: light-dark(rgb(0, 0, 0), rgb(237, 237, 237));"/></g><g><g><switch><foreignObject style="overflow: visible; text-align: left;" pointer-events="none" width="100%" height="100%" requiredFeatures="http://www.w3.org/TR/SVG11/feature#Extensibility"><div xmlns="http://www.w3.org/1999/xhtml" style="display: flex; align-items: unsafe center; justify-content: unsafe center; width: 1px; height: 1px; padding-top: 110px; margin-left: 110px;"><div style="box-sizing: border-box; font-size: 0; text-align: center; color: #000000; "><div style="display: inline-block; font-size: 12px; font-family: Helvetica; color: light-dark(#000000, #ededed); line-height: 1.2; pointer-events: all; white-space: nowrap; ">Parser</div></div></div></foreignObject><image x="92.5" y="103.5" width="35" height="17" xlink:href="data:image/png;base64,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"/></switch></g></g></g><g data-cell-id="b"><g transform="translate(0.5,0.5)"><rect x="290" y="80" width="120" height="60" fill="#ffffff" stroke="#000000" pointer-events="all" style="fill: light-dark(rgb(255, 255, 255), rgb(18, 18, 18)); stroke: light-dark(rgb(0, 0, 0), rgb(237, 237, 237));"/></g><g><g><switch><foreignObject style="overflow: visible; text-align: left;" pointer-events="none" width="100%" height="100%" requiredFeatures="http://www.w3.org/TR/SVG11/feature#Extensibility"><div xmlns="http://www.w3.org/1999/xhtml" style="display: flex; align-items: unsafe center; justify-content: unsafe center; width: 1px; height: 1px; padding-top: 110px; margin-left: 350px;"><div style="box-sizing: border-box; font-size: 0; text-align: center; color: #000000; "><div style="display: inline-block; font-size: 12px; font-family: Helvetica; color: light-dark(#000000, #ededed); line-height: 1.2; pointer-events: all; white-space: nowrap; ">Lexer</div></div></div></foreignObject><image x="335" y="103.5" width="30" height="17" xlink:href="data:image/png;base64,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"/></switch></g></g></g><g data-cell-id="e1"><g transform="translate(0.5,0.5)"><path d="M 170 110 L 287.76 110" fill="none" stroke="#000000" stroke-miterlimit="10" stroke-dasharray="3 3" pointer-events="stroke" style="stroke: light-dark(rgb(0, 0, 0), rgb(237, 237, 237));"/><path d="M 281.88 113.5 L 288.88 110 L 281.88 106.5" fill="none" stroke="#000000" stroke-miterlimit="10" pointer-events="all" style="stroke: light-dark(rgb(0, 0, 0), rgb(237, 237, 237));"/></g><g><g><switch><foreignObject style="overflow: visible; text-align: left;" pointer-events="none" width="100%" height="100%" requiredFeatures="http://www.w3.org/TR/SVG11/feature#Extensibility"><div xmlns="http://www.w3.org/1999/xhtml" style="display: flex; align-items: unsafe center; justify-content: unsafe center; width: 1px; height: 1px; padding-top: 110px; margin-left: 230px;"><div style="box-sizing: border-box; font-size: 0; text-align: center; color: #000000; background-color: #FFFFFF; "><div style="display: inline-block; font-size: 11px; font-family: Helvetica; color: light-dark(#000000, #ededed); line-height: 1.2; pointer-events: all; background-color: light-dark(#FFFFFF, #121212); white-space: nowrap; ">«use»</div></div></div></foreignObject><image x="215" y="104" width="30" height="15.75" xlink:href="data:image/png;base64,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"/></switch></g></g></g></g></g></g></g><switch><g requiredFeatures="http://www.w3.org/TR/SVG11/feature#Extensibility"/><a transform="translate(0,-5)" xlink:href="https://www.drawio.com/doc/faq/svg-export-text-problems" target="_blank"><text text-anchor="middle" font-size="10px" x="50%" y="100%">Text is not SVG - cannot display</text></a></switch></svg>
```

