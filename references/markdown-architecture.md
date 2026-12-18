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
