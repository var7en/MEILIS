# MEILIS Profiles — layered configuration proposal

**Status:** model proposed for approval. Profile names are user-provided; semantics and defaults remain proposed.

## 1. Separate three axes

Do not treat “Lite”, “Minimal” and “Kids” as interchangeable profiles. Store them as separate typed fields:

| Axis | User-facing choices | What it controls | What it must not control |
|---|---|---|---|
| **System resource tier** | Lite / Standard / Advanced | Hardware capability envelope, memory/graphics policy, required feature levels and optional service budgets. | User identity, app permissions or UI persona restrictions. |
| **Installation preset** | Minimal / Standard / Personal | Initial set of system/user apps, setup prompts, local account and first-run defaults. | Future ability to install/remove apps or change settings. |
| **User template/persona** | Simple / Kids / Creator / Developer | Editable presentation defaults: layout, shortcuts, accessibility and suggested apps. | Kernel authority, device support, filesystem access or irreversible feature blocks. |
| **Per-user settings** | User-defined | Theme, canvas, windows, app choices, input and accessibility settings. | System trust policy, boot signing or capability escalation. |

`Standard` appears in two axes. It is safe only if the stored schema and UI show `systemTier=Standard` separately from `installPreset=Standard`.

## 2. Composition examples

```mermaid
flowchart LR
  T[Hardware tier: Lite / Standard / Advanced]
  I[Installation preset: Minimal / Standard / Personal]
  P[Persona template: Simple / Kids / Creator / Developer]
  U[User overrides: apps / theme / canvas / accessibility]
  RES[Validated configuration]
  T --> RES
  I --> RES
  P --> RES
  U --> RES
```

Supported combinations should include examples such as:

- `Lite + Minimal + Simple`;
- `Lite + Personal + Kids`;
- `Standard + Standard + Simple`;
- `Standard + Personal + Creator`;
- `Advanced + Personal + Developer`.

Hardware tier establishes a **capability ceiling**, not a user lock: a user can choose a lighter configuration on strong hardware or customize apps/UI. They cannot select hardware capabilities that discovery has not validated.

## 3. Merge precedence and mutability

Proposed resolution order:

1. Hardware facts and boot/security policy (non-overridable by persona).
2. User-confirmed system resource tier (may choose a lower tier; higher tier only if qualified).
3. Installation preset initial defaults.
4. Persona template presentation/app suggestions.
5. Per-user explicit overrides, including later add/remove and visual customization.

All changes remain editable after installation. “Kids” is not a security sandbox or parental-control feature unless a separate, explicit Security/guardian policy is configured. “Minimal” removes initial optional apps; it does not prevent later install. “Personal” means user-driven setup, not an elevated privilege.

## 4. Migration from prototype and existing terminology

- `Simple/Kids/Creator/Developer` are current prototype display presets only; they are not yet saved system personas.
- Current prototype settings/layout are in-memory; no existing persisted layout migration is known.
- Do not migrate old names silently. If user approves the layered model, map old UI presets to the new `personaTemplate` field only through explicit import/version rules.
- Resource tiers remain Lite/Standard/Advanced as prior product direction. A separate `installPreset` field prevents collision with `Standard`.

## 5. Compatibility with Adaptive Core

Adaptive Core reports `qualifiedTierMax`, features and evidence. Installer proposes an initial tier based on measured hardware but asks user to confirm; it does not silently choose an unsupported tier. Runtime usage may recommend a lighter configuration, but users retain control. The policy changes settings/services only through Core/Security and logs the reason.

## 6. Open decisions

1. Confirm `Minimal/Standard/Personal` as installation presets and `Simple/Kids/Creator/Developer` as templates.
2. Decide whether user selects the system resource tier, Adaptive Core recommends it, or both.
3. Define default apps per installation preset and whether app list is region/profile dependent.
4. Define child/guardian permissions separately from the Kids appearance template.
5. Define sync/export behavior for profiles and `.meilis` workspaces.

## 7. Sources

- [`WORKLOG.md`](../WORKLOG.md) project components/profile history.
- [`README.md`](../README.md) records prototype profiles and explicitly says Kids is not parental control.
- [`MEILIS_HARDWARE_FOUNDATION.md`](MEILIS_HARDWARE_FOUNDATION.md) resource tiers and hardware ceilings.
- [`MEILIS_ADAPTIVE_SYSTEM.md`](MEILIS_ADAPTIVE_SYSTEM.md) compatibility status/fallback.
