# Zero-Skip Exhaustive Code Walkthrough and Reference Policy

Load this reference when performing line-by-line, per-function, or non-obvious code explanations, or when citing external sources.

## 1. Zero-Skip Rule

- Never abbreviate requested walkthroughs with ellipses (`...`), "remaining lines follow the same pattern", or "standard boilerplate omitted".
- Cover every branch (`if`/`else`, `match`/`switch` arms, early returns, error propagation, cleanup/drop/defer handlers, interrupt exits, and loop termination conditions).

## 2. Granularity Modes

### 2.1 Line-by-Line Analysis
Walk every executable line in strict sequential order, anchoring each line or contiguous span with a clickable relative source hyperlink (e.g., `` [`src/mm/page.c:42`](../../../../../src/mm/page.c#L42) `` per `references/markdown-architecture.md` §4.1), stating:
1. Syntactic, runtime, or machine-level operation performed.
2. Variable, register, or memory state mutation.
3. Control-flow effect.
4. Interaction with enclosing invariants.

### 2.2 Per-Function / Per-Method Analysis
For every function in scope (placed in the deepest concrete integer level `docs/L<N>/<domain>/<module>/<symbol>.md` — e.g., `L3`, `L4`, `L5`, `L6`, never literal `LN` — per `references/markdown-architecture.md`), document:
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

## 3. Notation Fidelity (Global — SKILL.md §2.7)

The global invariant applies; Markdown walkthrough prose always uses KaTeX `$...$` (never Unicode-bare or ASCII math): `$O(n \log n)$`, `$2^{32} - 1$`, `$x \leq y$` — never `O(n log n)`, `2^32 - 1`, `x <= y`, `a*b`. Exact source constructs stay inline code (identifiers, hex literals, assembly mnemonics); derived mathematical claims become math. KaTeX-subset and table-escaping rules per `references/latex-integration.md` §3.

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
