# MEILIS Compiler, toolchain and bootstrap design

**Status:** architecture study; no compiler source, project or build is created in Stage 0.

## 1. Compiler system boundary

MEILIS owns the eventual compiler, object generation, assembler/linker, build graph, debug metadata and release provenance. A host operating system and temporary bootstrap tool may be used for development only if the choice is explicit, isolated and replaceable. LLVM, GCC, assemblers and linkers are reference/temporary candidates, not an assumed shipped dependency.

```mermaid
flowchart LR
  SRC[MEILIS source + package manifest] --> FRONT[Lexer / parser / module resolver]
  FRONT --> CHECK[Type, effect, ownership and capability checks]
  CHECK --> MIR[MEILIS typed intermediate representation]
  MIR --> OPT[Deterministic IR passes]
  OPT --> BACK[ARMv7-A / AArch64 / x86-64 code generators]
  BACK --> OBJ[MEILIS object format / relocation records]
  OBJ --> LINK[MEILIS linker + image layout]
  LINK --> SIGN[Signed artifact manifest + debug symbols]
  SIGN --> ARTIFACT[Kernel / driver / runtime / app package]
  HOST[Stage 0 host compiler / reference toolchain] -.temporary bootstrap and cross-check .-> FRONT
```

## 2. Compiler stages

1. **Front end:** stable UTF-8 lexical rules, syntax parsing, module imports, name resolution and diagnostics.
2. **Semantic checking:** type inference within bounded rules, memory/resource ownership, effects (I/O, allocation, interrupts), concurrency safety and target feature requirements.
3. **Typed IR:** MEILIS-owned, versioned enough to test and optimize; source types and capability/effect metadata survive into debug/audit output.
4. **Optimization:** begin with simple, verifiable passes (constant folding, dead code, inlining bounds); collect correctness tests per pass; never make unpredictable optimization a prerequisite for correctness.
5. **Backends:** separate AArch32/ARMv7-A, AArch64 and x86-64 instruction selection, register allocation, calling convention and relocation handling.
6. **Assembler/object writer:** instruction encoding, relocations, sections, symbols, alignment, debug data and architecture metadata.
7. **Linker/loader contract:** static/PIE layout, symbol resolution, relocations, page protections, entry points and signature/hash metadata.
8. **Debug/test tools:** source maps, symbol reader, disassembler, debugger protocol, coverage and profiling data.
9. **Package/build tools:** dependency lock, target profile, reproducible graph, artifact signing and software bill of materials.

## 3. Code-generation alternatives

| Backend route | Advantage | Risk and permanence |
|---|---|---|
| Emit machine code directly | Full codegen ownership and minimal external product dependency. | Highest ISA implementation/test cost; relocation, ABI and debug correctness must be built and audited. |
| Own MEILIS IR then emit assembly | Readable bootstrap output and easier debugging on first targets. | Requires an assembler/object writer; temporary external assembler may be used only as a documented bridge. |
| Use an existing backend (e.g. LLVM) | Accelerates architecture breadth and optimization experimentation. | Creates a large toolchain dependency; frontend alone is not an independent compiler foundation. It can be a temporary oracle or optional backend, not a default permanent dependency. |
| Emit host C or another existing language | Can bootstrap a small compiler quickly with host tooling. | Semantics and safety can leak through the host compiler; generated code is not an independent MEILIS toolchain. Temporary only, with differential tests and removal path. |
| MEILIS bytecode + interpreter | Portable and potentially easy to sandbox. | Interpreter overhead and runtime RAM are risky on 512 MiB; native system/kernel code still needs target code generation. |

**Recommended research direction:** own typed IR and language semantics; a simple assembly/object path first; eventually own code generation and linking for each supported target. Preserve ability to use an external backend as a differential reference during development. This is a staged ownership goal, not a final implementation choice.

## 4. Bootstrap problem and candidate paths

The first compiler cannot compile itself until there is a compiler. A credible process distinguishes **language bootstrap**, **native code generation** and **trust verification**.

### Candidate seed paths

| Seed path | How it starts | Trade-off |
|---|---|---|
| **Hosted compiler in a temporary implementation language** | Implement a small MEL front end on the development host; emit a small MEILIS IR, C-like output or assembly; use a documented host compiler/linker initially. | Fastest path to an executable but temporary language/compiler are part of the trust chain. No host language is chosen here. |
| **Reference interpreter/VM** | Implement lexer/parser/type checker and MEL bytecode interpreter on the host; compile Stage 1 compiler source to that bytecode. | Portable semantic oracle; requires a VM and does not directly produce a bootable native kernel. |
| **Compiler generator or existing IR backend** | Express front end/IR and use a mature code generator during early ports. | Useful test/reference path; cannot be misrepresented as fully self-owned code generation. |
| **Handwritten assembly seed** | A minimal assembler/compiler emits a tiny fixed target subset. | Small trusted seed but difficult to maintain and extend; architecture-specific and unsuitable as the full compiler. |

### Proposed bootstrap sequence, language implementation undecided

1. **Stage 0 specification:** freeze a small, testable MEL subset and its binary/IR semantics; write golden parser/type/code-generation tests by hand.
2. **Stage 0 seed:** implement the compiler in a temporary host language chosen by a separate decision. Keep this seed small, deterministic, auditable and isolated from application dependencies. It compiles only the agreed subset.
3. **Stage 1 compiler:** write the same subset compiler in MEL; use Stage 0 to compile it for the development host. Differentially compare diagnostics/IR and run the test suite.
4. **Stage 2 self-host:** Stage 1 compiles Stage 1 source to a new Stage 2 binary; compare behavior, source maps and deterministic outputs. A self-hosting compiler is a milestone, not proof it is correct or trustworthy.
5. **Target backends:** add ARMv7-A, AArch64 and x86-64 independently; use QEMU for functional bring-up. External assembler/linker or backend can be a temporary verification oracle if disclosed.
6. **Owned assembler/linker/build engine:** replace bootstrap dependencies only after tests cover object format, relocations, debug info, linker scripts/layout, deterministic archive ordering and multi-target builds.
7. **Trust hardening:** reproducible builds and independent rebuilds; later consider Diverse Double-Compiling or independently implemented parsers/backends. Such checks increase assurance under their assumptions; they do not prove the compiler is bug-free or the hardware trustworthy.

## 5. Build-system architecture

Proposed build manifest declares sources, language edition, compiler identity, target triple/CPU features, board profile, dependencies, generated inputs, environment allow-list, output artifacts and signatures. Build graph is content-addressable and cycle-checked; artifacts carry provenance and can be rebuilt offline from pinned source archives.

Stage 0 need not begin with a custom build daemon. A temporary script/build tool may orchestrate the seed as long as it is recorded and later replaceable. The eventual MEILIS build engine should support:

- host/target/board separation and cross compilation;
- clean-room, deterministic environment and no network during compilation;
- dependency lock and verified source identity;
- incremental content-addressed cache without trusting unverified cache entries;
- parallel work with memory/disk limits appropriate to development hosts;
- build manifest, debug symbols, test logs and signed release artifacts;
- self-hosting build descriptions only once the language/compiler is stable.

## 6. Independent verification and provenance

- Pin source revisions and record compiler executable hash, host tool versions, flags, locale/time inputs and build graph.
- Require deterministic output where feasible and compare bit-for-bit artifacts under a defined environment.
- Cross-check the MEILIS backend against an independent assembler/disassembler or a temporary LLVM/GCC toolchain for instruction/relocation tests; disagreement blocks release until explained.
- Keep Stage 0 seed, source and binary hashes. Rebuild compiler from its own source through multiple stages; review stage-to-stage differences.
- Consider DDC only when parent compiler, trusted compiler, source and output assumptions are documented; DDC is not an absolute supply-chain proof.

## 7. Target/ABI boundaries

Never use the internal Rust or MEL in-memory type layout as an undocumented cross-target ABI. Define versioned calling convention, object format, symbol names, stack alignment, register usage, exception/error return, TLS, unwind/debug policy and syscall/service interface separately for AArch32, AArch64 and x86-64.

The kernel subset can be `no-runtime`: no standard library, heap, unwinder or implicit thread model until initialized. Services and apps may use a richer Runtime after Core has supplied memory, process, clock, file, IPC and permission services.

## 8. References

- [GCC native three-stage bootstrap and cross-compiler constraints](https://gcc.gnu.org/install/build.html)
- [LLVM Getting Started](https://llvm.org/docs/GettingStarted.html), [language frontend tutorial](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/index.html)
- [Reproducible Builds: definition](https://reproducible-builds.org/docs/definition/)
- [Diverse Double-Compiling, David A. Wheeler](https://dwheeler.com/trusting-trust/)
- [GNU Mes bootstrap project](https://www.gnu.org/software/mes/): reference for bootstrap-chain research, not a selected MEILIS dependency.
- Project evidence: [`experiments/legacy-first/README.md`](../experiments/legacy-first/README.md); the prior Clang test was only a tiny ARMv7 assembly marker, not a compiler or general linker test.
