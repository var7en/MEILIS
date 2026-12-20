# A-05.3 V2 audit — count reconciliation

**Date:** 2026-12-01  
**Purpose:** reconcile the stated count of functional cards, Q-00, and the 14/8 reproducibility totals.  
**Status:** documentary correction note; the historical A-05.3 audit is not modified.

## Finding

There is **no arithmetic error** in the stated 14 partial + 8 blocked = 22 checks. The ambiguity is that the prose can be read as if 14 and 8 were counts of the **21 functional cards**. They are counts of **all 22 assessed checks**, including Q-00.

The precise result is:

- **21 functional test cards:** `T-L-01…T-L-11` (11) and `T-P-01…T-P-10` (10).
- **1 policy-consistency check:** `Q-00`, which is not a functional card.
- **22 checks total:** 21 functional cards plus Q-00.
- **14 partial checks:** 13 functional cards plus Q-00.
- **8 blocked checks:** all 8 are functional cards.

## Evidence from the source documents

The V2 document defines:

- Q-00 in §2.2.
- Eleven local cards, T-L-01…T-L-11, in §§4 and 6.
- Ten phone cards, T-P-01…T-P-10, in §5.

The A-05.3 audit §4, lines 52–61, explicitly says it assessed “21 functional test cards … plus Q-00, for 22 checks,” and enumerates the groups:

| Class | IDs in A-05.3 audit | Calculation |
|---|---|---:|
| Partial functional cards | T-L-01…T-L-05 (5), T-P-01…T-P-07 (7), T-P-09 (1) | 13 |
| Partial policy check | Q-00 | 1 |
| **Partial checks total** | Functional 13 + Q-00 1 | **14** |
| Blocked functional cards | T-L-06…T-L-11 (6), T-P-08 (1), T-P-10 (1) | **8** |
| **All assessed checks** | 14 partial + 8 blocked | **22** |

Thus the functional-card-only distribution is **13 partial, 8 blocked, 0 fully reproducible**; adding partially reproducible Q-00 yields the audit’s totals of **14 partial and 8 blocked checks**.

## Correction to terminology

When quoting A-05.3, describe the result as:

> “22 assessed checks: 21 functional cards plus Q-00. Of these, 14 checks were partial (13 functional cards plus Q-00), 8 functional cards were blocked, and none was fully reproducible.”

Do not restate it as “14 partial and 8 blocked functional cards.” This note clarifies the counting unit without changing the historical audit’s wording, findings, or status.

## Source identity and preservation

- V2 source reviewed: `FOUNDATION/MEILIS_LITE_QUALIFICATION_SPECIFICATION_V2_PROPOSAL.md`, SHA-256 `b67bb6a960da46c29c8d5a08f421bf58ef78be6deb3dfbbb5b707f30045a094c`.
- Historical A-05.3 audit: `FOUNDATION/MEILIS_LITE_QUALIFICATION_V2_INDEPENDENT_AUDIT.md`, SHA-256 `f239595396f1d0e84fa6e136b0b861f764e57803a4c379088981744b8e189094`.

Neither source was edited to add this clarification. No test result or qualification claim follows from the count reconciliation.
