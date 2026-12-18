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
