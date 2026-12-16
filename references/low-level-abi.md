# Low-Level Systems, Kernel, OS, Memory Layout, and ABI Analysis

Load this reference whenever analyzing **any** low-level, systems, hardware-adjacent, or ABI-sensitive codebase.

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

For every critical `struct`, `union`, `enum`/tagged union, `class`, GPU buffer block, or FFI/wire/MMIO type (documented in the leaf numeric level `docs/L<N>/<domain>/<module>/abi-<entity>.md` — e.g., `L3`, `L4`, `L5`, never literal `LN` — per `references/markdown-architecture.md`, with clickable hyperlinks to source declarations, rendered byte-offset diagrams, and any related `INC-xx` findings), compute and report:
- Explicit representation modifiers (`#[repr(C)]`, `#[repr(Rust)]`, `#[repr(packed)]`, `#[repr(align(N))]`, `extern struct`, `packed struct`, `__attribute__((packed/aligned))`, `#pragma pack`, `alignas(N)`, `[StructLayout(LayoutKind.Explicit)]`, `layout(std430)`).
- Per-field **hex & decimal offset**, **size**, **alignment**, and **explicit internal padding** (`[PAD: N B]`).
- **Tail padding**, **total `sizeof`**, **total `alignof`**, hidden metadata (`vptr`, discriminant tag, fat pointer `(ptr, len/vtable)`, GC/object header), and **cache-line footprint** (e.g., 64B cache lines and false-sharing boundaries).
- **Notation Fidelity (Global — SKILL.md §2.7)**: The global invariant applies; all computed quantities — offset arithmetic, padding sums, alignment derivations, cache-line indices, capacity formulas — are typeset as KaTeX math (`$...$` per `references/latex-integration.md` §3; e.g., `$\texttt{sizeof}(\texttt{S}) = 24\,\text{bytes}$`, `$\text{align}(f) = 2^k$`). Hex addresses and field names stay in `code` spans.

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
