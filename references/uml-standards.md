# Embedded Diagramming and Architecture Standards

Load this reference before authoring any diagram or architectural viewpoint description. It embeds the mandatory rules of **OMG UML 2.5.1 (ISO/IEC 19505-2)**, **ISO/IEC/IEEE 42010**, and **IEEE Std 1016**.

## 1. Strict Monochrome Visual Specification

- **Ink / Strokes / Text**: Pure black (`#000000`) only.
- **Canvas / Node Fills**: Pure white (`#FFFFFF`) only.
- **Forbidden Visuals**: Zero hue colors, zero grayscale background fills that reduce print contrast, zero gradients, zero drop shadows, zero decorative icons, zero emoticons.
- **Semantic Differentiation**: Encode meaning strictly via line style (solid, dashed, dotted), stroke weight (`1px` standard edges, `1.5px` classifier borders, `2px` system/privilege boundaries), UML stereotypes (`«...»`), and standard UML geometry.
- **Typography**: Sans-serif (`DejaVu Sans`, `Liberation Sans`, `Helvetica`, `Arial`) for identifiers and labels; monospace (`DejaVu Sans Mono`, `Liberation Mono`) for hex addresses, byte offsets, bit ranges, and code signatures. Minimum effective size: `10pt`–`12pt` at 100% scale.
- **Corners**: Sharp right angles (`rounded=0`) for all structural elements (Class, Struct, Package, Component, Deployment Node, Lifeline, Memory Block). Rounded rectangles strictly where required by UML 2.5.1 (Activity Actions and State Machine States).
- **Pure Technical Content**: Allowed inside diagrams: symbol names, signatures, types, stereotypes (`«...»`), visibilities (`+`, `-`, `#`, `~`), multiplicities (`0..1`, `1..*`), guards (`[cond]`), hex addresses, byte offsets, and 1–3 word UML labels. Strictly forbidden: UML Note boxes of any kind (narrative, keyword-only, or otherwise), multi-sentence explanations, tutorial hints, or legends with paragraphs.
- **Notation Fidelity (Global — SKILL.md §2.7)**: The global invariant applies. Diagram delta: exact UML 2.5.1 constructs (`«...»`, `[guard]`, `0..1`) and exact Unicode math symbols (`≤`, `⊕`, `×`) inside diagrams; LaTeX/KaTeX math in all Markdown viewpoint prose per `references/latex-integration.md`. Zero ASCII approximations (`<=`, `xor`, `*` for multiplication, `<-` for mapping).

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
  - Fork / Join: thick solid black bar (`>= 4px`) for parallel concurrency splits/joins.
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

- **Viewpoint Framing (ISO/IEC/IEEE 42010)**: Pair every diagram in its owning Markdown document (`docs/L<k>/...`) with: (1) **Viewpoint Name**, (2) **Technical Concerns Addressed**, and (3) **Cross-View Correspondence** tracing node IDs/symbols via clickable relative Markdown hyperlinks to parent `L<k-1>` docs, child `L<k+1>` docs, and defining source lines (per `references/markdown-architecture.md`).
- **Design Entity Attributes (IEEE Std 1016)**: Cover applicable attributes concisely in Markdown for documented subsystems/entities: Identification, Type, Purpose, Dependencies, Interface Contract, Resources (memory/registers/locks), and Processing/Data invariants.

### Codemap Viewpoint Mapping

| Codemap Dimension | IEEE 1016 / ISO 42010 Viewpoint | UML 2.5.1 / Scientific Diagram Type | Levels |
| :--- | :--- | :--- | :--- |
| **System Workflow** | Context & Behavioral | UML Activity (swimlanes) / Use Case | L0, L1, L2 |
| **Code Execution Flow** | Interaction & Algorithm | UML Sequence / Activity / Control-Flow Graph (CFG) | L1, L2, L3..N |
| **Dependency Graph** | Dependency & Composition | UML Package / Component Dependency Graph | L0, L1, L2, L3 |
| **Structural Relations** | Structure & Interface | UML Class / Composite Structure / Deployment | L0, L1, L2, L3 |
| **State & Lifecycle** | State Dynamics | UML State Machine | L1, L2, L3..L<N> |
| **Low-Level Memory & Address** | Resource & Hardware Interface | Monochrome Address-Space Map / Struct Byte-Offset Grid / Register Bitfield | L0, L1, L2, L3..L<N> |
