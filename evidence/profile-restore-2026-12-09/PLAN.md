# Private profile restore rehearsal · 2026-12-09

## Scope and stop conditions

U-01/U-36 remain IN_PROGRESS. Full profile **file-copy** restore into new private paths, not live backup, production restore or full application rollback. Preserve installed app/shortcuts, production, canonical guest, source decisions and frozen stages. Do not launch any original installed binary against production.

1. Checkpoint 267 source/461 keyboard evidence hashes plus production and installed bundle file inventory before any edits/copies.
2. Use only preceding frozen `migration-copies/new-version` as snapshot input, verify expected hashes, reject symlinks and nonempty WAL. Copy entire profile into a new private backup and restore, verify all non-DB bytes and SQLite semantic rows/integrity on writable private analysis clones only. Do not open frozen SQLite, including read-only sidecar creation.
3. Determine old-binary GUI path resolution using source/config; do not assume Info.plist alone changes embedded Tauri identifier. If sandbox is available, test deny rules against a disposable sentinel first. Copy old bundle with unique test-only bundle identifier and ad-hoc sign copy only; binary must remain identical. HOME points to restored private profile. macOS sandbox denies access to production and writes to real home except this stage. No GUI launch if isolation guard cannot be established.
4. Limited UI acceptance via Computer Use when reachable; no network/guest/hardware launch. If unavailable, record blocker and stop bounded UI attempts. File-copy restore PASS is not old-GUI or full rollback PASS.
5. Add repeatable private restore regression as appropriate; update status/component roadmaps, append-only logs, evidence/readback. No automatic install, publication, data overwrite or architecture gate bypass.
