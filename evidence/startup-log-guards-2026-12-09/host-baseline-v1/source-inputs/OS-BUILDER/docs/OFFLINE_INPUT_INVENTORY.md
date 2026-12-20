# Offline Builder source-input inventory

**Developer-only, opt-in, POSIX local helper.** This inventories the existing literal 57-file list in `src-tauri/build.rs`; it does not implement repositories, hardware discovery, component resolution or package verification. It is not invoked by Cargo, Tauri, the GUI or the guest.

## Usage

From the MEILIS source root, with a trusted, quiescent checkout and trusted root/baseline parent directories:

```bash
python3 -B OS-BUILDER/scripts/offline_input_inventory.py --root "$PWD" snapshot
python3 -B OS-BUILDER/tests/test_offline_input_inventory.py
```

`snapshot` emits deterministic JSON to stdout, with sorted paths, byte counts, SHA-256 and explicit `authenticity=not-verified`, `compatibility=not-tested`, `licensing=not-assessed`. There are no timestamps or machine-specific paths. Save stdout only to an explicitly chosen **new** local file, outside the input tree; the helper never writes it itself. Record its SHA-256 independently and supply that exact lowercase pin:

```bash
python3 -B OS-BUILDER/scripts/offline_input_inventory.py --root "$PWD" check \
  --baseline /absolute/path/to/chosen-local-snapshot.json \
  --baseline-sha256 YOUR_RECORDED_64_CHARACTER_LOWERCASE_SHA256
```

Exit codes: `0` snapshot/MATCH; `1` valid but MISMATCH; `2` rejected input/read failure. CLI argument errors also return `2` through argparse. `MATCH` means equality to the **explicit local byte pin**, not verified origin or a trusted publisher. Do not obtain both a baseline and its pin from an untrusted source and call that authentication.

## Accepted format and limits

- Exactly one current `let files = [` literal list; quoted ASCII normalized relative paths with trailing commas, at most 128 files. The surrounding current `build.rs` generator shape is locally pinned in the reader. Any generator change requires explicit review/update; no Rust/Python input is evaluated or imported.
- Duplicate/case-colliding paths, absolute/traversal/empty segments, unknown JSON claims/schema/fields, duplicate JSON keys, wrong types, malformed/truncated data and pin mismatches fail closed.
- Directory-relative no-follow opens below the explicit root; final root/file/directory symlinks, hardlinked input/baseline files and non-regular files (including FIFO) are rejected. Per-file size/identity/change checks before/after reading; index is reread at the end.
- 240-character paths, 128 KiB index/baseline, 8 MiB per input, 32 MiB total input bytes. Reads are bounded and FIFO opens are nonblocking. These are local tool limits, not approved package budgets or Lite measurements.
- Requires Python 3.9+ and POSIX directory-relative `O_NOFOLLOW`/`O_DIRECTORY`/`O_NONBLOCK` opens. Tested on this macOS host only; Windows/Linux support is not qualified.

## Exclusions and trust boundary

The list is **not a complete Builder/build closure**. It excludes `virtual_workflow.py`, `start_os.py`, `android_pack.py`, `Main.java`, `Vault.java`, `android.c`, `AndroidManifest.xml`, `mind.swift`, `preview.m`, `phone_project.py`, frontend/Rust/native dependencies, toolchains, generated project headers, project settings/disks, ELF/signatures and all unindexed files. `build.rs` itself is separately hashed as the index. Unindexed extras do not change this snapshot; additions/removals **in the list** do.

The profile string describes declared ARMv7 sources only. It is not measured CPU/board/firmware/ISA/ABI, compatible-device selection, dependency validation, permission grant, licence clearance, signature/revocation verification, health test or authority enforcement. No network, discovery/tool execution, download, build, install, hot reload or guest activation occurs. Mind is not started.

Use a trusted **quiescent** local root and parent directories. No-follow is applied to root's final component and input components below it, not all ancestors of an arbitrary root/baseline parent path. The reader does not provide an atomic multi-file filesystem snapshot, defend against hostile concurrent mutation/namespace replacement, or establish an immutable root of trust. Reads can affect access-time metadata; “read-only” means no intended content writes. Caller-directed stdout redirection and Python bytecode caching are outside that promise; use `-B` as shown.

## Acceptance

[2026-12-09 evidence](../../evidence/offline-input-inventory-2026-12-09/README.md): final isolated `host-v3`, 43 tests twice, deterministic CLI snapshots/MATCH, 8/8 parsed assertion mutants. Earlier `host-v1/v2` are retained as test-development failures, not final PASS. No new QEMU/GUI/package/device result is claimed; runtime, bundle list and production data were unchanged. Independent review was not obtained.
