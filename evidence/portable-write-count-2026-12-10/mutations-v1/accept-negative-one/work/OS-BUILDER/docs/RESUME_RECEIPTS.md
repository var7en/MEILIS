# Private resume receipt — bounded local guard

`virtual-armv7/last-screen.json` is an **unversioned host resume receipt**, not the managed project manifest, generated screen configuration, guest volume format or signed executable manifest. This stage changes its reader, not its writer or schema. U-36 remains IN_PROGRESS.

## Accepted content

- At most **65,536 bytes**, including trailing whitespace; the reader consumes at most **65,537 bytes** to distinguish an oversized input from a valid prefix. This bounds input consumption, not total allocator overhead.
- A normal file at the static path, not a symlink/directory/special file, with a regular opened descriptor.
- A JSON object containing four string fields:
  - `sha256`: exactly 64 lowercase ASCII hexadecimal characters;
  - `session` and `bank`: `meilis-builder` followed by 1…80 ASCII characters from `[.A-Za-z0-9_-]`;
  - `tag`: `MEILUI01` followed by 64 lowercase ASCII hexadecimal characters.
- Unused/unknown metadata remains ordinary JSON data. `artifact`, `bundle` and `pid` are not resolved or used as authority by this reader. A metadata field named `schemaVersion` does not version this unversioned receipt. Existing serde_json recursion/duplicate-key behavior is unchanged; this is not a new duplicate-key policy.
- **`bank` need not equal `session`.** On resume, `open_saved` replaces the session while retaining the original bank. Unicode/path punctuation in unused metadata remains accepted within the size bound.

The bank/tag grammar matches the existing Python workflow. Session grammar is intentionally limited to the same private Builder session namespace; it is not a general imported-session format. The existing writer's return dictionary was AST-evaluated without running prepare/build/QEMU; synthetic ordinary and 1,024-byte ASCII/escaping path cases serialize to 467/2,401/12,631 bytes. These scenarios support the bound for the current compact receipt; they are not proof for arbitrary future metadata or platform paths. A previously accepted receipt enlarged above 64 KiB is now rejected without truncation or migration.

## Ordering and retained checks

`resume` still calls `managed_directory` first: it may create/canonicalize the app-data and virtual installation directories. Receipt validation then precedes source unpacking, `open_saved`, launch-log rotation, workflow launch and `AppState::open`/session updates. Do not claim that invoking resume is universally filesystem-write-free. Synthetic loader tests compare receipt and neighboring sentinel bytes; a structural source test and mutation check protect the integration order. **No actual resume, SourceDirectory, GUI or child launch is executed by these tests.**

Existing downstream ELF size/hash/inspection and volume tag/size/regularity/single-link checks remain in Python. SHA-256 here is byte identity, not publisher authenticity, authorization or compatibility. There is no fallback to another receipt after rejection.

## Limits

Trusted quiescent storage only. Static symlink/type checks and descriptor regularity do not establish race-free directory/descriptor ownership, hard-link rejection, FIFO substitution safety, hostile concurrent-edit protection, crash atomicity, durability, rollback or backup. This does not bound every workflow file/log read, implement guest persistence/delivery/security, or qualify installed/package/physical-device behavior. No dependencies/toolchain components were installed; independent review did not occur.

[Evidence and exact results](../../evidence/resume-receipt-guards-2026-12-09/README.md): original read expression extracted only in the copied actual crate gives six assertion failures; accepted final actual crate gives **58 passed/1 ignored ×3**, 15 new tests, 12 compiled assertion mutants and locked/offline library check PASS. `real_projects` is explicitly ignored; no new QEMU result is claimed.
