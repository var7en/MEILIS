# MEILIS Language — language design study

**Status:** design space and candidate semantics; no implementation language for the compiler or kernel selected.

## 1. Why a new language, and what it must prove

MEILIS Language (working name **MEL**) is a proposed language for system software, drivers, services, tools and applications. A custom language can align safety, resource ownership, capabilities, cross-target ABI and tooling. It also creates a very large cost: parser/type-system implementation, code generation, standard library, debugger, documentation, package ecosystem, bootstrap chain and long-term compatibility.

Stage 0 must justify a new language through the requirements below, not by assuming that a custom language is inherently safer or more independent. “We own the compiler” is meaningful only if its source, bootstrapping path, output, runtime and dependencies are auditable.

## 2. Required language properties

| Area | Design requirement / candidate | Open issue and test |
|---|---|---|
| Type system | Strong static types; explicit integer widths; checked conversions; product/sum types; pattern exhaustiveness; generic abstractions only if compile-time cost is bounded. | Design a small kernel/driver subset and error taxonomy; compare complexity and code size. |
| Memory | Safe references by default; deterministic resource lifetime; explicit ownership/borrowing or a region/affine alternative; no hidden garbage collector in interrupt/kernel paths. | Measure metadata/stack/runtime overhead on ARMv7; define cycles and aliasing precisely. |
| Unsafe hardware operations | Explicit, reviewable `unsafe`/hardware boundary for MMIO, raw pointers, DMA, interrupt entry, assembly and FFI; require safety preconditions/postconditions. | Language safety must not pretend to validate device behavior or firmware assumptions. |
| Resource ownership | Linear/affine handle candidate for file/device/IPC/lock capabilities; revocation and transfer are visible in types or checked runtime handles. | Need cross-process lifetime semantics and dynamic ownership for hotplug. |
| Concurrency | Data-race-safe defaults; explicit atomic/shared memory rules; bounded critical-section annotations; async tasks without implicit OS threads. | Define interrupt context and no-blocking rules; test on weakly ordered ARM and SMP later. |
| Errors | Explicit `Result`/sum-type style for recoverable errors; no unwinding across kernel/driver ABI; panic policy is subsystem-specific and observable. | Compare exception-like syntax with binary size, recovery and ABI complexity. |
| Async work | Optional async/task syntax compiled to explicit state machines or runtime calls; no mandatory allocator/executor. | Compare code bloat, stack use and latency on Cortex-A7/A9. |
| Modules/dependencies | Explicit module namespaces, version ranges, reproducible lock data and capability declarations; no hidden global package lookup. | Avoid source macros/procedural plugins in the first language version. |
| ABI | Stable external calling convention and serialized IPC schema, separate from compiler-internal type layout. | Versioning and cross-compiler compatibility need formal spec. |
| Portability | Language semantics independent of ISA; target feature sets explicitly declared: ARMv7-A, AArch64, x86-64. | Floating point, atomics, endian and SIMD availability differ; never assume a CPU family implies an extension. |

## 3. Candidate memory-safety models

1. **Ownership/borrowing model:** catches many aliasing and lifetime mistakes statically and avoids tracing GC. It can be difficult for dynamic driver graphs, self-referential kernel structures and asynchronous lifetimes; escape hatches need rigorous contracts.
2. **Region/arena model:** predictable bulk allocation and simple lifetime control can work for boot and request-scoped tasks. Long-lived mixed-lifetime objects, shared mutable state and fragmentation need explicit treatment.
3. **Reference counting:** useful at service/API boundaries and shared immutable objects but has atomic overhead, cycles and deterministic destruction questions.
4. **Tracing garbage collection:** convenient application model but pause/heap/metadata behavior and root discovery make it a poor default for 512-MiB Lite kernel/driver workloads; could be an optional application runtime later.
5. **Explicit manual memory:** easy to bootstrap and represent hardware, but highest bug risk; not suitable as the general application contract without strong tooling and review.

### Recommendation for a prototype specification

Specify a **safe-by-default, deterministic-lifetime kernel subset** with ownership/borrowing or a formally equivalent affine/region system, explicit bounded allocation, and isolated `unsafe` hardware operations. Do not copy Rust syntax or borrow-checker internals automatically. Compare a minimal formal semantics and diagnostics prototype before selecting language grammar. Apps may later opt into a managed/GC runtime above the same system ABI.

## 4. Language implementation alternatives

| Option | Benefits | Costs / risk | Stage 0 position |
|---|---|---|---|
| Adopt C for the product language | Simple historical compiler bootstrap and direct machine model. | Manual memory safety; type-system gaps; poor fit for a new ecosystem’s security goal. | Reference and possible temporary bootstrap language, not chosen. |
| Adopt Rust for the product language | Strong existing memory-safety model, `no_std` path and broad library/tooling experience. | Compiler/toolchain provenance, unsafe code, target support and dependency supply chain remain external; the request is to examine a new language. | Study comparator only; Stage 6.6’s Rust-first wording is superseded as a decision. |
| Adopt C++ or another mature systems language | Mature compilers and low-level access; often available tooling. | Large semantics/runtime/ABI surface and legacy compatibility constraints; not full platform independence. | Comparative option, not selected. |
| Adopt a minimal academic/embedded language | Small formal core can be easier to reason about and bootstrap. | Ecosystem and ergonomics gaps; may be too weak for apps or drivers. | Useful as a complexity bound. |
| Design MEL | Semantic/ABI/tooling can reflect MEILIS needs; long-term ownership. | Language and compiler become a major product with multi-architecture maintenance, adoption and compatibility costs. | Strategic research goal; success criteria and bootstrap must precede implementation. |

## 5. MEILIS Language versioning

Propose language editions separately from target profiles:

- **Kernel subset:** no hidden allocation, no exceptions/unwinding, no implicit threads, deterministic layout only where declared, and explicit hardware/unsafe interfaces.
- **Service subset:** richer collections, async task support and service ABI, still no cross-process Rust-like raw type assumptions.
- **Application subset:** high-level libraries, accessibility and UI bindings, potentially optional managed runtime.
- **Language edition:** grammar/type-system/library compatibility version; compiler version and target triple are separate metadata.

No syntax or type rule becomes final before a short design RFC and executable conformance tests exist. ABI stability must be specified for exported functions, objects, exceptions/errors, callbacks, debug information and package metadata.

## 6. Compiler bootstrap interaction

The language design is constrained by compiler implementability. The first accepted subset must be small enough to compile with a trustworthy Stage 0 compiler, while later stages can add generics, optimization and self-hosted tools. See [`MEILIS_COMPILER_DESIGN.md`](MEILIS_COMPILER_DESIGN.md) for seed choices and a no-language-assumption bootstrap sequence.

```mermaid
flowchart LR
  SPEC[MEILIS Language specification + tests] --> S0[Stage 0 compiler in a temporary host implementation language]
  S0 --> S1[MEL compiler source compiled by Stage 0]
  S1 --> S2[Self-host build: Stage 1 compiles Stage 2]
  S2 --> TARGET[ARMv7-A / ARM64 / x86-64 backends]
  TARGET --> KERNEL[MEILIS Kernel and services]
  TARGET --> APPS[MEILIS applications and SDK]
```

The temporary implementation language and any assembler/linker used during bootstrap remain an open choice. This graph is a dependency model, not an authorization to write the compiler now.

## 7. Evaluation gates

Before deciding MEL semantics, produce a written comparison against at least three alternatives and prototype only after approval:

- tiny boot/allocator/exception use case;
- safe concurrent queue and capability handle;
- one device-service protocol schema;
- binary size and stack use on AArch32, AArch64 and x86-64;
- static error quality, compile time, deterministic output, debugability and dependency count;
- source compatibility and package ABI migration.

## 8. Sources

- [Rust Embedded — `no_std` and `core`](https://docs.rust-embedded.org/book/intro/no-std.html): reference facts on hosted vs bare-metal runtime, not a Rust selection.
- [GCC native compiler bootstrap and cross-compiler limits](https://gcc.gnu.org/install/build.html)
- [LLVM Getting Started](https://llvm.org/docs/GettingStarted.html), [language frontend tutorial](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/index.html)
- [Reproducible Builds definition](https://reproducible-builds.org/docs/definition/).
- [Diverse Double-Compiling, David A. Wheeler](https://dwheeler.com/trusting-trust/): a technique with explicit assumptions/limits, not an absolute supply-chain proof.
- [GNU Mes bootstrap project](https://www.gnu.org/software/mes/): reference for bootstrap-chain research, not a selected MEILIS dependency.
