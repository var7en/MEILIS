# Managed Builder project manifests

This is a private Builder host-storage guard for existing managed `projects/<positive id>/project.json`. It is **not** the guest app-data API, `.meilis` executable format, a general importer, a signature, or a new schema.

## Supported input

- Existing JSON `schemaVersion` must be the integer **1**. Missing/malformed/negative/fractional/out-of-range versions fail deserialization; well-formed other u32 versions are rejected explicitly. There is no fallback, automatic downgrade or migration.
- The manifest is a regular file, not a static symlink/directory. Existing managed root/directory/canonical-parent/positive-ID/manifest-ID checks remain. `open` also retains the existing database name comparison.
- At most **65,536 bytes** of JSON including whitespace/unknown fields/UTF-8 encoding are accepted. A reader observes at most **65,537 bytes** to distinguish an exact-boundary file from a longer one. This is not only a pre-read metadata length check; later growth cannot make the reader unbounded.
- Existing serde tolerance of unknown JSON fields is retained. Existing update behavior rewrites the defined version-1 fields; it does **not** promise to preserve arbitrary extensions. This guard does not impose new name/description/target semantic checks on existing manifests.

The 64 KiB limit is a private implementation bound. Current creation/update validate 80 Unicode scalars for name, 2,000 for description and one of three short target strings. Even worst-case six-byte JSON control escaping plus numeric/fixed field overhead is substantially below 32 KiB; actual writer roundtrips cover control, four-byte Unicode, Cyrillic, quote and backslash maxima. Manually expanded/unknown-field manifests beyond the bound are intentionally refused rather than rewritten or deleted. They are left unchanged for an explicit future migration/recovery decision.

## Operation ordering

`safe_project_dir` returns both the validated directory and its parsed manifest. Managed `open`, `update` and confirmed `delete` all pass the common bounded/version-aware loader **before** their operation log, file write or deletion staging. `open` reuses that parsed value instead of reading the path again. An unconfirmed delete still rejects before requiring a manifest. Creation writes version 1 exactly as before; SQLite schema remains v2 and `config.toml` format is unchanged.

On a rejected manifest, the tests require unchanged complete synthetic directory contents, database rows/schema/version/sequence/cascade fixtures, `total_changes()` and integrity. They do not assert unchanged access timestamps or identical in-memory SQLite allocator/page state.

## Boundaries

This is a trusted, quiescent local-storage guard, not descriptor-relative hostile-filesystem race enforcement. Path checks and `File::open` are separate system calls; concurrent substitution, hard-link ownership, FIFO substitution races, concurrent edits and durability/crash atomicity remain outside its guarantee. Open descriptor metadata is also checked, but that does not erase these limitations. No signatures, encryption, package trust, backup or storage transactions are introduced.

The separately generated `virtual-armv7` snapshot also has a file named `project.json`; it contains screen configuration and is **not** this managed project manifest. Existing screen/build/preview commands and list/get database queries are not newly routed through this loader. No claim is made that every possible Builder action now validates an on-disk managed manifest.

## Verification and recovery

[Versioned evidence](../../evidence/project-manifest-guards-2026-12-09/README.md) preserves the original six compiled assertion failures, expanded final tests, compiled mutants, repeated locked/offline actual-crate tests and source/preservation receipts. The old installed Builder, canonical guest ELF, as-built Preview and production profile are not changed or opened through the new code.

The guard deliberately makes no recovery writes. Do not change a rejected future version to 1, truncate it, restore source snapshots over newer work, or run frozen one-shot evidence scripts. Use a separately authorized copy/migration when the actual format and ownership are known. All U-15/U-18/U-32/U-36 and package/device gates remain scoped separately.
