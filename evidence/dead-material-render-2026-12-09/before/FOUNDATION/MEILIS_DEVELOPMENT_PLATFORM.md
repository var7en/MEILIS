# MEILIS Studio, Builder, SDK and developer platform

**Status:** product/tooling architecture; no SDK, IDE, compiler or store is implemented.

## 1. Developer workflow target

```mermaid
flowchart LR
  IDE[MEILIS Studio: editor / project / tests]
  SDK[MEILIS SDK: language edition / APIs / profiles]
  BUILD[MEILIS Builder: dependency graph / compiler / linker]
  TEST[MEILIS test matrix: host / emulator / device]
  SIGN[Package signer / provenance / permission manifest]
  STORE[MEILIS Store or local repository]
  DEVICE[MEILIS device / emulator]
  IDE --> SDK --> BUILD --> TEST --> SIGN --> STORE --> DEVICE
  TEST --> IDE
  DEVICE --> TEST
```

Studio and Builder are initially host applications (macOS, then other developer hosts) that create MEILIS artifacts. They are not kernel components and must not need a MEILIS OS installation to bootstrap the platform.

## 2. SDK contents (future)

- MEILIS Language edition and compiler cross-targets;
- system/runtime API schemas and component templates;
- hardware-profile and virtual-device definitions;
- package manifest/signing tools and `.meilis` validators/importers;
- compiler diagnostics, formatter, linter, debugger, symbol tools and profile visualization;
- offline reference docs, examples, ABI compatibility checker and migration utilities;
- performance/memory test harnesses and reproducible-build metadata.

The first SDK target must support cross-compiling for ARMv7-A while running on a host. Do not require old 512-MiB phones to compile the OS or run Studio.

## 3. Builder and testing responsibilities

- resolve dependencies from a lock file and verified repository;
- produce deterministic compile actions with an explicit target/profile;
- separate host tools from target libraries and boot image;
- support emulation for functionality, isolation and failure injection;
- produce exact artifact hashes, compiler/build-environment IDs, test result and permission summary;
- allow offline builds and source audit;
- distinguish emulator pass, board bring-up pass and full-device qualification.

Developer tooling must not write a physical bootloader/partition by default. Flashing/install tools are a later, consent-heavy project with exact-device safety checks.

## 4. IDE/UI integration

MEILIS Studio can build on the existing product concept of configurable workspace and magnetic canvas, but its present macOS Rust/egui implementation is only a prototype. Do not infer the final MEILIS Experience toolkit from the current host UI. The host editor, build dashboard and device workspace are separately testable modules.

## 5. Store and ecosystem

The Store needs verified publisher identity, signed metadata, review/malware policy, compatible target/profile filter, user consent, uninstall/data retention and update/revocation. It must not be required for local sideloaded/offline development. Payment, moderation, regional law and governance need separate product/legal work.

## 6. Phasing

1. Language/API/ABI specification and reference docs.
2. Host-side compiler/build CLI and deterministic test runner.
3. Basic editor integration and emulator profile.
4. Package signing/verification and local repository.
5. Studio IDE/debugger and device profile catalog.
6. Public Store only after release governance, security and support lifecycle exist.

## 7. References

- [LLVM test and build guidance](https://llvm.org/docs/GettingStarted.html)
- [Reproducible Builds: recording environment](https://reproducible-builds.org/docs/recording/)
- [Microsoft PE/COFF format](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format): comparator, not MEILIS binary format.
- Existing project status: [`README.md`](../README.md), [`ARCHITECTURE.md`](../ARCHITECTURE.md), [`WORKLOG.md`](../WORKLOG.md).
