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
