# Private startup logs — bounded local reads

`VirtualMachine::start` uses launch/serial files to wait for a private bundled workflow. These logs are **not** managed `project.json`, generated screen art, a resume receipt, guest data or an authenticated boot protocol. This stage changes startup reads only; writer/log format, 25-second deadline and 100ms polling interval stay unchanged.

## Read contract

- Each file read accepts at most **2,000,000 bytes** and consumes at most **2,000,001 bytes** to distinguish overflow. Both launch diagnostics after child exit and serial/portrait-frame polling use this bound. It bounds input bytes, not total allocator overhead, combined allocations, total repeated I/O, elapsed read time or log disk growth.
- A missing path produces empty bytes while a child may still be creating its log. Other metadata/open/read errors fail the startup operation. A static symlink (including dangling), directory or special file is refused; the opened descriptor is also checked as regular.
- Oversized data is rejected, not truncated or tail-scanned. A valid boot marker in an oversized prefix is insufficient. This intentionally changes acceptance of excessive logs and changes some previously ignored I/O failures into explicit errors.
- Serial readiness still requires a fully UTF-8-decodable file containing both `MEILIS VIRTUAL BOOT OK` and `meilis> `. Portrait additionally requires a fully UTF-8-decodable launch file containing `MEILIS FRAME`. Desktop/headless polling does not read or require the launch log. Marker matching is the existing substring policy, not a new authenticated/structured parser.
- After early child exit, launch diagnostics still use lossy UTF-8, trim whitespace, fall back when empty and emit at most 4,000 Unicode characters. The whole input is now bounded before that formatting.
- A polling read error exits the loop through the **existing** owned `Child::kill` then `Child::wait` cleanup before returning an error. It does not terminate unrelated user apps or change normal successful ownership. Cleanup calls still ignore OS errors as before; success of every kill/wait is not newly guaranteed.

The chosen bound matches the already accepted preview-import log bound, not the 64 KiB manifest/receipt limits. Historical observation found 457 prior evidence log files, maximum 143,061 bytes; this is supporting local evidence, not a guarantee for every future launch. No screen/art/database record limit is introduced.

## Evidence and limits

[Stage evidence](../../evidence/startup-log-guards-2026-12-09/README.md) distinguishes the baseline's extracted original expressions, generic reader shim, direct private helper tests and source structural integration checks. Baseline skips the FIFO fixture because the original unguarded open would block; the accepted reader executes that fixture and refuses it before opening. Structural cleanup/ordering tests are not runtime startup/process/QEMU acceptance. No actual `start`, SourceDirectory, workflow, GUI or QEMU was launched by this stage; only compiler/tests and fixture creation tools run.

Trusted quiescent filesystem scope only. Static checks/regular descriptor do not solve path substitution/FIFO races, hard-link ownership, concurrent edits or crash durability. There is no streaming supervisor, disk quota/rotation policy, authority enforcement, artifact authenticity, physical-device/package qualification or independent review. Installed Builder/shortcut/as-built Preview/canonical ELF/production profile remain untouched. U-36 remains IN_PROGRESS; architecture/storage/hardware gates and optional Mind-last remain in force.
