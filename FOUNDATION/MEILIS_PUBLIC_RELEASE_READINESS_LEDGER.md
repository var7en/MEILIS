# MEILIS — private public-release readiness ledger

**Date:** 2026-12-10  
**Status:** `PLANNING ONLY — EXTERNAL PUBLICATION NOT AUTHORIZED`  
**Intent source:** [open-source intent](MEILIS_OPEN_SOURCE_INTENT.md)

This ledger converts the open-source intent into a review checklist without creating a repository, account, external CI, public issue tracker, release, license selection or legal conclusion.

| Gate | Minimum exit artifact | State | Explicit blocker |
|---|---|---|---|
| R-01 publication inventory | approved file allowlist plus excluded-path list | not started | public tree boundary is not selected |
| R-02 secrets/personal-data scan | repeatable local scanner policy and human exception review | not started | no authorized candidate tree |
| R-03 IP and third-party inventory | notices, origin and redistribution rights ledger | not started | legal/IP review unavailable |
| R-04 licensing | owner-selected code/docs/assets license and name/logo policy | blocked | explicit owner legal choice required |
| R-05 build provenance | reproducible source/build instructions and dependency manifest | not started | stable public baseline absent |
| R-06 security process | disclosure contact, embargo/triage policy and support boundaries | not started | responsible owner/process not selected |
| R-07 contribution governance | contribution/review/maintainer/DCO-or-CLA policy | blocked | owner governance choice required |
| R-08 platform and release identity | approved repository/account, access roles, signing and rollback policy | blocked | explicit owner platform decision required |
| R-09 final release review | independent legal/security/release approval | blocked | preceding gates and reviewers absent |

## Safety rules while blocked

- Do not copy the local tree, evidence, user data, logs, build outputs or personal paths to an external service.
- Do not infer license permissions, naming rights, contributor terms or redistribution rights.
- Do not create a public repository or issue tracker, enable external CI, upload artifacts, or contact external parties.
- A local checklist, inventory schema or draft policy is not a public-release authorization.

The first allowed action after an explicit publication decision is a separately scoped, disposable read-only inventory plan—not publication itself.
