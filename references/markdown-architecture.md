# Modular Markdown Architecture, KISS Narrative, and Hyperlink Contract

Load this reference before structuring, splitting, or authoring any Markdown deliverable. Diagrams are never standalone (`SKILL.md` §2.8), and analyses are **never** dumped into a single monolithic Markdown file when delivering documentation files.

## 1. Anti-Monolith and Splitting Policy

Every file-based delivery must split documentation into focused, single-responsibility Markdown files organized in a directed hierarchy rooted at `<output-root>/README.md`.

### 1.1 Hard Split Rules

1. **One File = One Level + One Scope**: Never merge multiple abstraction levels (`L0` + `L1` + `L2` + ... + `L<N>`) or multiple distinct codebase domains/subsystems into a single file.
2. **Concrete Integer Levels Only (`L0`, `L1`, `L2`, `L3`, `L4`, `L5`, `L6`, `L7`, ...)**: `N` means the codebase's actual deepest numeric level down to its smallest component (function, basic block, struct/register layout). **Never create a literal `LN/` directory or literal `LN.*` filename.** Shallow libraries may terminate at `L3`; deeply nested kernels/OSes/services continue numerically through `L4`, `L5`, `L6`, `L7`, etc.
3. **Root Hub Separation**: `<output-root>/README.md` is strictly the entry point, reading-path guide, and master index. Never place deep walkthroughs, ABI tables, or full audit findings in `README.md`.
4. **Cross-Cutting Separation**: Keep the Inconsistency Detection Report in `docs/inconsistency-report.md` and verified external citations in `docs/references.md` (omit either file if empty/inapplicable). Cross-link to their `INC-xx` and `REF-xx` anchors instead of duplicating them across pages.
5. **Leaf Walkthrough Granularity**: At the deepest concrete integer level `docs/L<N>/<domain>/<module>/` (e.g., `L3/`, `L4/`, `L5/`, `L6/`, `L7/`), create one `<symbol>.md` per complex function or cohesive symbol group (at most 3 tightly coupled helpers); place low-level ABI/memory/MMIO layouts in a sibling `abi-<entity>.md`.
6. **No Empty Shells (KISS)**: Populate only the levels and files applicable to the selected Execution Mode. Never create placeholder files or empty directories.

### 1.2 Scaling by Execution Mode

| Mode | Required Markdown Structure under `<output-root>/` |
| :--- | :--- |
| **Mode S (Targeted)** | `README.md` + `docs/L<N>/<domain>/<module>/<symbol>.md` at its real numeric depth (e.g., `L3/`, `L4/`, or `L1/` for a standalone single-file script) (+ optional `abi-<entity>.md`, `docs/inconsistency-report.md` if defects found, `docs/references.md` if external citations used) |
| **Mode M (Module)** | `README.md` + `docs/L1/<domain>.md` + `docs/L2/<domain>/<submodule>.md` + intermediate `docs/L3/`..`docs/L<N-1>/` as needed + leaf `docs/L<N>/<domain>/<module>/<symbol>.md` (+ optional `abi-*.md`) + `docs/inconsistency-report.md` + optional `docs/references.md` |
| **Mode L (Full Codemap)** | Full numeric tree: `README.md` + `docs/L0/system-context.md` + `docs/L1/subsystems.md` + `docs/L1/<domain>.md` + `docs/L2/<domain>/<submodule>.md` + `docs/L3/`..`docs/L<N-1>/` + leaf `docs/L<N>/<domain>/<module>/<symbol>.md` (e.g., `L4`, `L5`, `L6`, `L7` down to smallest components) (+ optional `abi-*.md`) + `docs/inconsistency-report.md` + optional `docs/references.md` |

## 2. Directed Directory Hierarchy

Documentation (`docs/`) and visual assets (`diagrams/`) mirror each other in a **level-first, domain-mirrored** tree using real codebase package/subsystem/module names and concrete numeric levels (strictly lowercase hyphenated filenames; no spaces, no `v2`/`final` suffixes, **never literal `LN`**):

```text
<output-root>/
├── README.md                                        # Root hub: scope, reading direction, master linked index
├── docs/
│   ├── L0/
│   │   └── system-context.md                        # L0: actors, external protocols, privilege/hardware boundaries
│   ├── L1/
│   │   ├── subsystems.md                            # L1 index: subsystem topology, cross-domain flow, address/linker map
│   │   ├── <domain-a>.md                            # Domain A responsibilities, contracts, L2 drill-downs
│   │   └── <domain-b>.md                            # Domain B responsibilities, contracts, L2 drill-downs
│   ├── L2/
│   │   └── <domain-a>/
│   │       ├── index.md                             # Optional: only when <domain-a> has 3+ L2 files
│   │       ├── <submodule-x>.md                     # Classifiers, interfaces, state machine, primary sequences
│   │       └── <submodule-y>.md
│   ├── L3/                                          # Continue numerically (L3, L4, L5, L6, L7...) to actual leaf depth
│   │   └── <domain-a>/<submodule-x>/
│   │       └── <component>.md                       # Intra-module call chains, sub-components, lock/DMA pipelines
│   ├── L4/                                          # Example concrete leaf level L<N> (use real depth; NEVER 'LN')
│   │   └── <domain-a>/<module>/
│   │       ├── <symbol>.md                          # Zero-skip walkthrough, 4-part justifications, CFG mapping
│   │       └── abi-<entity>.md                      # Optional (low-level): struct offsets, padding, MMIO, compiler effects
│   ├── inconsistency-report.md                      # Optional (Mode M/L or defects found): INC-xx table + evidence
│   └── references.md                                # Optional (when external sources cited): REF-xx registry
└── diagrams/
    ├── L0/
    │   └── L0-1-context-<system>.{drawio,svg,png}
    ├── L1/
    │   ├── <domain-a>/
    │   │   └── L1.1-<viewpoint>-<entity>.{drawio,svg,png}
    │   └── <domain-b>/
    │       └── L1.2-<viewpoint>-<entity>.{drawio,svg,png}
    ├── L2/<domain-a>/<submodule-x>/
    │   └── L2.1-<viewpoint>-<entity>.{drawio,svg,png}
    ├── L3/<domain-a>/<submodule-x>/
    │   └── L3.1-<viewpoint>-<entity>.{drawio,svg,png}
    └── L4/<domain-a>/<module>/                      # Mirrors concrete leaf level L<N> (L3, L4, L5, L6, L7...)
        └── L4.1-<artifact>-<entity>.{drawio,svg,png}
```

## 3. KISS Narrative Discipline (Exact — Neither Missing Nor Polluted)

Prose obeys `SKILL.md` §2.4 (objective, concise, third-person, zero emoticons), §2.7 (true KaTeX math), and §2.9 (language compliance).

**Technical-Completeness Precedence (Anti-Truncation Rule)**:
KISS eliminates *fluff, filler, diagram restatement, and cross-file duplication* — **never** technical substance. Whenever brevity conflicts with technical completeness (invariants, edge cases, error/cleanup paths, state transitions, lock/memory/concurrency semantics, ABI/compiler effects, or rationale for non-obvious code), **technical completeness always wins**. Keep prose dense with factual engineering signal, not truncated into shallow summaries.

### 3.1 What MUST Be Included (Zero Loss of Technical Information)
- **Full Technical Mechanics at the Owning Level**: Explain *what* each subsystem/module/component/function does, *how* control and data flow across boundaries, *which* preconditions/postconditions/invariants/locks/memory-orderings govern it, *how* errors and edge cases propagate or recover, and *why* non-obvious mechanisms exist.
- **Viewpoint Framing (ISO/IEC/IEEE 42010)**: Every doc containing diagrams states its Viewpoint Name, Technical Concerns Addressed, and hyperlinked Cross-View Correspondence (`L<k-1>` ↔ `L<k>` ↔ `L<k+1>`).
- **Design Entity Attributes (IEEE Std 1016)**: Cover all applicable attributes with exact technical precision (Identification, Type, Purpose, Dependencies, Interface Contract, Resources [memory/registers/locks/FDs], Processing/Data Invariants, Failure Modes) at the owning level.
- **Zero-Skip Detail at Leaf Level (`L<N>`)**: Follow `references/zero-skip-walkthrough.md` completely; never elide branches, error/cleanup paths, boundary conditions, or four-part justifications.

### 3.2 What MUST Be Omitted (Zero Pollution)
- **Zero Redundant Narration**: Never restate every box, field, or arrow already visually legible in an embedded diagram; analyze semantics, contracts, failure modes, and runtime behavior instead.
- **Zero Cross-File Duplication (DRY via Hyperlinks)**: Explain each architecture decision, ABI layout, or defect completely **once** in its owning file; everywhere else, hyperlink to it with a concise contextual pointer instead of copy-pasting paragraphs.
- **Zero Filler**: No introductory fluff ("In this document we explore..."), no transitional padding ("As shown above..."), no promotional adjectives, no redundant end-of-file summary sections.

## 4. Mandatory Hyperlink and Referencing Contract

Every structural relationship, code location, diagram, defect, and external authority must be a **clickable relative Markdown hyperlink** (except external URLs/DOIs, which use `https://`). Plain-text references such as "see L2", "see `foo.c:42`", or "see INC-01" without a hyperlink are violations.

### 4.1 Five Mandatory Link Classes

1. **Directional Navigation Header (Every Non-Root Doc)**:
   Place a compact navigation block directly beneath `# Title` showing upward lineage, downward drill-downs, and lateral cross-links:
   ```markdown
   > **Up**: [Codemap Root](../../README.md) / [L1: Subsystems](../L1/subsystems.md) / [L1: `<domain>`](../L1/<domain>.md)
   > **Drill-Down**: [`<symbol_a>`](../L4/<domain>/<module>/<symbol-a>.md) · [`<symbol_b>`](../L4/<domain>/<module>/<symbol-b>.md)
   > **Related**: [ABI Layout](../L4/<domain>/<module>/abi-<entity>.md) · [INC-01](../inconsistency-report.md#inc-01) · [References](../references.md)
   ```
   Omit `Drill-Down` on leaf `L<N>` documents and omit any `Related` item that does not apply.

2. **Source Code Hyperlinks (Every Code Reference)**:
   Link every file, symbol, function, type, constant, or line range using a relative path from the current `.md` file to the source file with `#L<n>` or `#L<start>-L<end>` anchors:
   - File: `` [`src/mm/page.c`](../../../src/mm/page.c) ``
   - Symbol/line: `` [`alloc_page()` (`src/mm/page.c:42`)](../../../src/mm/page.c#L42) ``
   - Span: `` [`src/mm/page.c:42-98`](../../../src/mm/page.c#L42-L98) ``
   Never emit machine-specific absolute paths (`file:///...` or `/home/...`) inside delivered Markdown files.

3. **Diagram Hyperlinks**:
   Embed the validated `.png` and link its `.svg` and source file right below:
   ```markdown
   ![L1.1 Kernel Dependencies](../../diagrams/L1/kernel/L1.1-dependency-kernel.png)
   *Assets: [SVG](../../diagrams/L1/kernel/L1.1-dependency-kernel.svg) · [Source](../../diagrams/L1/kernel/L1.1-dependency-kernel.drawio)*
   ```

4. **Cross-View & Cross-Level Hyperlinks**:
   Every Cross-View Correspondence table links each entity to its parent doc (`L<k-1>`), child doc (`L<k+1>`), and defining source location.

5. **Inconsistency (`INC-xx`) and External Reference (`REF-xx`) Hyperlinks**:
   - Use exact GFM-safe headings `### INC-01` in `docs/inconsistency-report.md` and `### REF-01` in `docs/references.md`, guaranteeing stable `#inc-01` and `#ref-01` anchors across renderers.
   - Link every inline defect mention to `[INC-01](../inconsistency-report.md#inc-01)` and every inline external citation to `[REF-01](../references.md#ref-01)`.
   - In `docs/references.md`, every `REF-xx` entry must include its verified clickable URL/DOI (per `references/zero-skip-walkthrough.md` §4) and back-links (`Used In`) to the citing docs.

### 4.2 Graph Integrity Invariants
- **Single Root Reachability**: Every `.md` file in `docs/` and every rendered `.png`/`.svg` in `diagrams/` must be reachable by traversing relative links starting from `README.md` (zero orphan files).
- **Bidirectional Hierarchy**: Every non-root `.md` file must link upward (`Up`) to its parent or `README.md` (zero dead-end islands).
- **Zero Broken Targets**: Every relative file path, `#heading-anchor`, and `#L<n>-L<m>` source line range must resolve cleanly.

## 5. Per-Document Minimal Skeletons

Keep each document strictly scoped to its skeleton; omit optional blocks when inapplicable.

### 5.1 Root Entry Hub (`README.md`)
```markdown
# <System / Entity> — Codemap (<Mode>)

- **Target Scope**: [`<repo-or-target-path>`](relative/path)
- **Execution Mode**: Mode `<S|M|L>`
- **Target ABI / Toolchain**: `<ISA, endianness, ABI, compiler flags>` <!-- low-level only -->

## 1. Reading Direction
Ordered top-down path linking each concrete integer stage (`L0` → `L1` → `L2` → `L3` → ... → `L<N>` → `Audit` → `References`) with a one-line scope note per link.

## 2. Documentation Map
| Level | Scope | Document | Key Source Entry Points |
| :--- | :--- | :--- | :--- |
| `L0` | System Context | [System Context](docs/L0/system-context.md) | [`main.c`](../src/main.c) |

## 3. Diagram Index
| ID | Viewpoint | Rendered Asset | Analyzed In |
| :--- | :--- | :--- | :--- |
| `L0-1` | System Context | [PNG](diagrams/L0/L0-1-context-sys.png) · [SVG](diagrams/L0/L0-1-context-sys.svg) | [System Context](docs/L0/system-context.md#2-diagrams-and-analysis) |
```

### 5.2 Level / Domain / Module Document (`docs/L0`..`docs/L(N-1)`)
```markdown
# <Level>: <Entity Name>

> **Up**: [Codemap Root](../../README.md) / ...
> **Drill-Down**: ...
> **Related**: ...

## 1. Viewpoint Framing
Viewpoint (ISO/IEC/IEEE 42010), concerns addressed, and hyperlinked Cross-View Correspondence table (`L<k-1>` ↔ `L<k>` ↔ `L<k+1>` + source links).

## 2. Diagrams and Analysis
One subsection per diagram: embedded `.png` + `.svg`/source links, followed by concise analysis of contracts, control/data flow, and invariants (zero restatement of visible labels).

## 3. Component and Interface Responsibilities
Exact IEEE 1016 attributes, failure modes, invariants, and source-linked symbol breakdown, with drill-down links to child docs (`L<k+1>` down to leaf `L<N>`).
```

### 5.3 Leaf-Level Walkthrough (`docs/L<N>/<domain>/<module>/<symbol>.md`, e.g., `L4/`, `L5/`, `L6/`, `L7/`)
```markdown
# L<N>: `<symbol>` Walkthrough

> **Up**: [Codemap Root](../../../../README.md) / [L<N-1>: `<parent>`](../../../L<N-1>/<domain>/<parent>.md)
> **Related**: [ABI Layout](abi-<entity>.md) · [INC-01](../../../inconsistency-report.md#inc-01) · [References](../../../references.md)

- **Definition**: [`<file>:<start>-<end>`](../../../../../path/to/file#L<start>-L<end>)
- **Signature & Contract**: Exact signature, preconditions, postconditions, side effects, callers/callees (all hyperlinked).

## 1. Control-Flow Diagram               <!-- optional: when CFG drawn -->
Embedded validated `.png` + `.svg`/source links + block-to-line correspondence table.

## 2. Zero-Skip Walkthrough
Line-by-line or per-function analysis per `references/zero-skip-walkthrough.md` with `#L<n>` source links and explicit four-part justifications for every non-obvious construct.
```

### 5.4 Leaf-Level ABI & Memory Layout (`docs/L<N>/<domain>/<module>/abi-<entity>.md`)
```markdown
# L<N>: `<entity>` ABI and Memory Layout

> **Up**: [Codemap Root](../../../../README.md) / [L<N-1>: `<parent>`](../../../L<N-1>/<domain>/<parent>.md)
> **Related**: [`<symbol>` Walkthrough](<symbol>.md) · [INC-01](../../../inconsistency-report.md#inc-01)

- **Target ABI**: ISA, pointer width, endianness, ABI spec ([REF-xx](../../../references.md#ref-xx)), optimization flags.
- **Type Definitions**: Source links to structs, linker scripts, or register headers.

## 1. Layout Diagrams                  <!-- optional: when byte/bitfield grid drawn -->
## 2. Composite Type & Register Tables
Exact offset/size/alignment/padding tables and compiler optimization effects per `references/low-level-abi.md`.
```

### 5.5 Cross-Cutting Docs (`docs/inconsistency-report.md` & `docs/references.md`)
- `docs/inconsistency-report.md`: Navigation header (`Up: [Codemap Root](../README.md)`) + Summary Table with `[INC-xx](#inc-xx)` and source code links + `### INC-xx` evidence blocks per `references/inconsistency-audit.md`.
- `docs/references.md`: Navigation header (`Up: [Codemap Root](../README.md)`) + `### REF-xx` entries formatted per `references/zero-skip-walkthrough.md` §4 with clickable URLs/DOIs and `Used In` back-links.

## 6. Automated Validation Gate

Before delivery, run the deterministic documentation validator on `<output-root>`:

```bash
python3 scripts/validate_docs.py <output-root> --mode <S|M|L>
```

Remediate every reported violation (monolith output, literal `LN` placeholder, broken relative paths, invalid `#anchor` or `#L<n>` ranges, orphan docs/diagrams, missing upward navigation, or unlinked citations) until the script reports `PASS`.
