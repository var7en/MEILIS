# A05-07 — Bluetooth profile-neutral data-transfer feasibility

**Date:** 2026-12-03  
**Status:** `COMPLETED` as bounded public-source feasibility research; no implementation or Bluetooth test was performed.  
**Decision authority:** D-03 in `MEILIS_USER_DECISIONS.md` remains unchanged and `USER_APPROVED` (option 2). This note does not select a profile, transport, service, peer, device, implementation, or ABI.

## Finding

**Verdict: no reproducible, interoperable Bluetooth data-transfer contract can be derived from the reviewed generic Core-layer specifications alone without adding a mutually specified application protocol/service or selecting an existing service/profile.** Generic layers provide ways to establish channels and exchange data, but do not define one universal byte-transfer service, discovery identity, application framing, transfer-completion oracle, or reconnection semantics for arbitrary peers.

A profile-neutral *abstract* acceptance statement can be written (two expressly compatible peers exchange a predetermined synthetic byte sequence; the receiver verifies exact length and digest; interrupted transfer is not credited; reconnection and post-wake transfer are checked). However, that statement is not executable or reproducible between independently implemented peers until both sides share a defined service/protocol, transport mapping, role/discovery rules, and lifecycle semantics. Inventing those now would create a new protocol/implementation contract rather than show that Bluetooth already provides a profile-neutral one.

**T-P-08 remains `BLOCKED`; outcome remains `NOT TESTED`.** This is not a failure of a Bluetooth device and is not evidence that Bluetooth lacks data-transfer capability. It is a test-contract/interoperability blocker. The future user-approved profile-neutral option has not been proven feasible from generic specifications alone. No profile is inferred.

## Scope and method

Reviewed the current A05-07 roadmap card, D-03, V4 T-P-08 and its current status, plus public primary specifications hosted by the Bluetooth SIG. The review is document-only. It did not access a Bluetooth controller, pair devices, transmit RF, or run a test.

## Source-backed layer map

| Layer/specification | What the source establishes | What it does not establish for this test |
|---|---|---|
| Bluetooth Core 5.4, Vol. 3, Part A, L2CAP | L2CAP supports connection-oriented/connectionless data services, multiplexing and segmentation/reassembly; connection-oriented channels are established using specified signaling and channel parameters. | A universal application-level “send this test object” service, service identity/roles, common peer behavior, or application-level success/reconnect oracle. Choosing a particular L2CAP channel type/PSM and its service contract would be an additional protocol decision. |
| Bluetooth Core 5.4, Vol. 3, Part C, GAP | GAP describes common discovery, connection, security and role procedures. Its foreword states that cross-vendor interoperability for a specific service/use case is provided when devices conform to the relevant SIG profile; a profile selects messages/procedures for that use case. | GAP by itself does not define a general application data-transfer service. Generic device discovery/connection is not proof of an interoperable application data path. |
| Bluetooth Core 5.4, Vol. 3, Part G, GATT | GATT defines service/characteristic organization and ATT procedures for exchanging attribute data, including reads, writes, notifications and indications. | GATT’s generic machinery does not specify the application meaning, payload framing, transfer protocol, or peer behavior of an arbitrary test object. Those depend on a service definition and its requirements. |
| Bluetooth SIG Object Transfer Service (OTS) v1.0 | A concrete example of a specified object-transfer service: management/control via GATT and bulk contents via an L2CAP connection-oriented Object Transfer Channel; the spec defines object/control procedures and relevant behavior. | It is a separately specified service with dependencies and its own conformance requirements, not a profile-neutral contract implicitly supplied by Core. Selecting OTS would be an unapproved service choice. It is cited as an example, not as the proposed MEILIS baseline. |

The Core 5.4 source is used as a fixed, publicly accessible reference release, not as a decision that MEILIS must target 5.4. The OTS page identifies version 1.0 and adoption date 2015-11-17; it is used only to illustrate what an explicit service contract looks like.

## Contract feasibility matrix

| Candidate statement | Profile-neutral? | Reproducible without adding a shared protocol? | Conclusion |
|---|---:|---:|---|
| “Bluetooth is detected / devices connect” | Yes, at a generic capability level | No data-transfer oracle | Insufficient for A-04/D-03. |
| “Send bytes over an L2CAP channel” | Not enough to tell; channel parameters and service agreement matter | No: channel/service identification and application exchange are unspecified | Not a complete test contract. |
| “Read/write attributes over GATT” | GATT is a generic framework, but an interoperable data service still needs a service/characteristic contract | No: generic GATT does not define an arbitrary object-transfer application | Not a complete test contract. |
| “Use a defined object-transfer service” | Could avoid audio/HID profiles, but still names/selects a service and its dependencies | Yes only after that service and compatible peers are explicitly selected | Requires a separate decision; not adopted here. |
| Abstract synthetic-payload integrity oracle | Yes as a technology-independent acceptance condition | No, not end-to-end: endpoints still need a common transfer interface and lifecycle contract | Useful future requirement text only; cannot make T-P-08 executable by itself. |

## Minimal neutral acceptance shell (not an executable test)

The following constraints are technology-neutral and may be retained as an abstract acceptance shell, but they do **not** close T-P-08:

1. Declare two peers as compatible for one explicitly specified data-transfer service; identify the service/protocol and version before a campaign.
2. Use a versioned synthetic payload whose expected byte length and cryptographic digest are recorded independently at sender and receiver.
3. Require complete payload receipt and exact length/digest equality before crediting transfer; partial, unknown, or unverified results receive no PASS.
4. After a separately declared disconnect/reconnect or sleep/wake transition, verify service availability and repeat the same integrity oracle.
5. Record service/protocol version, transport mapping, peer capability evidence, ordered operations, errors, and privacy-safe evidence.

Items 1 and 4 expose the missing contract: the Bluetooth specifications do not make a generic peer support the same application service or prescribe a universal reconnect/wake restoration policy. Setting these details would be a further technical/product contract, not a harmless textual clarification.

## Reviewer checklist

An independent reviewer can apply this checklist without selecting a profile:

- [ ] Does the proposed contract name any SIG profile, service, UUID/PSM, transport, role, or proprietary protocol? If yes, it is not established as profile-neutral; treat that as an explicit unresolved choice, not as an implied approval.
- [ ] Can two separately implemented peers discover the same service and agree on direction, framing, completion, integrity evidence, error handling, reconnect, and wake restoration from cited normative text alone?
- [ ] Are all compatibility assumptions and version dependencies explicit, with no inference from controller detection or link establishment to application transfer?
- [ ] Is every stated PASS oracle independently observable and repeatable without an unspecified peer implementation?
- [ ] Does the write-up preserve `NOT TESTED` and `BLOCKED` separately and avoid treating either as success?
- [ ] Are A-03/A-04 and D-01…D-12, especially D-03, unchanged?

On the reviewed generic Core specifications, checklist item 2 is not satisfied. The conclusion is falsifiable: a future reviewer may identify a current primary SIG specification that normatively supplies the missing generic application-transfer contract; any such claim must be checked against the same checklist and must not silently introduce a service/profile selection.

## Source list (primary sources)

1. Bluetooth SIG, **Bluetooth Core Specification v5.4, Vol. 3, Part A — Logical Link Control and Adaptation Protocol (L2CAP)**: <https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core-54/out/en/host/logical-link-control-and-adaptation-protocol-specification.html>
2. Bluetooth SIG, **Bluetooth Core Specification v5.4, Vol. 3, Part C — Generic Access Profile (GAP)**: <https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core-54/out/en/host/generic-access-profile.html>
3. Bluetooth SIG, **Bluetooth Core Specification v5.4, Vol. 3, Part G — Generic Attribute Profile (GATT)**: <https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core-54/out/en/host/generic-attribute-profile--gatt-.html>
4. Bluetooth SIG, **Object Transfer Service Specification v1.0 (adopted 2015-11-17)**: <https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/ots_v1-0_1767056716/OTS_v1.0/out/en/index-en.html>
5. Project source: [`MEILIS_USER_DECISIONS.md` — D-03](MEILIS_USER_DECISIONS.md); [`MEILIS_LITE_QUALIFICATION_SPECIFICATION_V4_PROPOSAL.md` — T-P-08](MEILIS_LITE_QUALIFICATION_SPECIFICATION_V4_PROPOSAL.md#t-p-08--bluetooth); [`MEILIS_LITE_QUALIFICATION_V4_INTERNAL_AUDIT.md` — V3-AUD-H02](MEILIS_LITE_QUALIFICATION_V4_INTERNAL_AUDIT.md).

## Boundaries and next gate

- No profile, service, peer, device, radio implementation, ABI, test threshold, or architecture was selected.
- No pairing, RF/device action, installation, build, or test was performed.
- D-02 remains `USER_DECISION — DEFERRED`; this finding does not depend on network context.
- **T-P-08:** `BLOCKED` / `NOT TESTED`; a future explicit service/protocol contract and independent review are prerequisites. Any selection beyond the already approved abstract D-03 intent requires the appropriate user decision.
- **AI Delegation:** remains a separate optional architecture proposal; it was not reviewed, implemented, or used to reprioritize this work.
