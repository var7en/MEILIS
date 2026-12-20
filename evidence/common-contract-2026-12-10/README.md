# D-13 common-contract private conformance evidence

**Date:** 2026-12-10  
**Scope:** copied/disposable D-13 contract fixture only. It is not kernel/service integration, process isolation, syscall IPC, capability enforcement, durable storage, Security qualification, production acceptance or physical-device evidence.

## Authoritative guest result

`guest-v2/` is the successful ARMv7/QEMU run. It built from copied source inputs and executed two independent cold QEMU processes in one privileged fixture context. `guest-v2/result.json` records:

- result: `PASS`;
- copied guest ELF SHA-256: `f20b74794dc4edd5a7d7b9dbe692fe4cf4103d4ff04db06c41364e0a7600b130`;
- checks: fail-closed sensitive start; ordered lifecycle; attenuated/revoked test rights; bounded copied message; only `COMMITTED` publishes the test snapshot;
- no disk, network, main MEILIS image, Builder, user data or physical device.

Run command:

```sh
python3 system/virt-armv7/experiments/common_contract/test_guest.py --out /absolute/fresh/output
```

The host targeted model also passed 4/4 tests, and Python compilation passed:

```sh
python3 system/virt-armv7/experiments/common_contract/test_model.py
python3 -m py_compile system/virt-armv7/experiments/common_contract/model.py system/virt-armv7/experiments/common_contract/test_model.py system/virt-armv7/experiments/common_contract/test_guest.py
```

## Retained failed attempt

`attempt-v1/` is retained. Its initial guest build stopped at a strict C error: `puts` had no declaration in `guest_contract.c`. No QEMU run occurred. The source-only fixture header was corrected by declaring `puts`, then a new output path (`guest-v2/`) was used. `attempt-v1` was not overwritten.

## Boundaries

- C handles and policy flags in this fixture are trusted test data, not unforgeable capabilities.
- The fixture runs in a single privileged context with MMU/caches off; it does not create MEILIS user processes, address spaces, scheduling or Kernel IPC.
- The snapshot is in fixture RAM. `NOT_COMMITTED`/`UNCERTAIN` semantics demonstrate no-false-success control flow only; they do not prove persistent recovery, FLUSH behavior or power-loss safety.
- Existing private authority, IPC, supervisor, N-01 and namespace-commit experiments remain distinct and unmodified.
- U-11…U-18 stay `BLOCKED`; no canonical ELF, installed Builder/launcher, production/user data, physical device or frozen evidence was modified.
