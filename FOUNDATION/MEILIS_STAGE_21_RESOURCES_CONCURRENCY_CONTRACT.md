# Stage 21 — G-08 resources and concurrency contract

**Date:** 2026-12-10  
**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`  
**Authority:** D-13; D-15; Stage 13 G-08; Stages 14–20.

## 1. Boundary

This contract defines a future Storage operation's bounded admission and serialization semantics after G-01–G-07 validation. It selects no threads, processes, scheduler, IPC transport, timer source, queue implementation, lock primitive, resource accounting, Storage API/service or Kernel enforcement.

A bounded fixture request has a scoped object identity, request identity, byte cost and caller cancellation state. Admission reserves one bounded queue slot and byte budget before dispatch. Object mutations are serial: a later mutation for the same object cannot pass an earlier admitted mutation.

## 2. Required rules

1. Invalid scope/size, cancellation observed before admission, exhausted queue capacity or byte budget refuse without reservation or dispatch.
2. Admission either reserves exactly one slot/cost or refuses; no partial reservation, unbounded waiting or implicit eviction is permitted.
3. A cancellation observed while waiting removes that request, releases its reservation exactly once and dispatches no mutation.
4. Dispatch completion releases its reservation exactly once. A post-dispatch interruption has G-04/G-05 truthful outcome rules; this contract does not assign its commit result.
5. Per-object FIFO order is required among admitted mutations. Cross-object fairness, scheduling and priority require a later concrete contract.
6. One object/request may not consume another object's reservation, and diagnostics omit object IDs, payloads, authority and raw queue locations.

## 3. Mandatory private acceptance boundary

A disposable host-only fixture must show bounded admission, independent object queues, same-object FIFO, queue/byte exhaustion without mutation, pre-admission and waiting cancellation with exact release, no double release, completion release, bounded diagnostics, generated over-budget cases and an assertion-detected reservation-release bypass.

## 4. Non-claims

This creates no concurrent runtime, threads, processes, scheduler, fairness guarantee, real clock/cancellation signal, IPC, lock-free algorithm, resource policy, Storage service/API, Kernel enforcement, QEMU integration, filesystem, device behavior or production isolation. U-11/U-15/U-12…U-18 remain blocked.
