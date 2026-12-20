# ARMv7/QEMU conformance fixture for D-13

**Private copied fixture only.** It exercises a deliberately tiny C representation of selected D-13 behaviours in one privileged ARMv7/QEMU context. It is neither a MEILIS kernel/service integration nor a process, syscall, VM, authority-enforcement or durable-storage implementation.

The fixture checks:

- a sensitive service cannot start until the Security-ready gate is set;
- lifecycle transition order is bounded;
- delegated rights are a subset of their parent and revocation blocks later access;
- IPC copies its bounded control payload before the caller can change its buffer;
- only `COMMITTED` replaces the stored snapshot; `NOT_COMMITTED` and `UNCERTAIN` preserve the previously known committed snapshot.

```sh
python3 system/virt-armv7/experiments/common_contract/test_guest.py --out /absolute/fresh/output
```

The script copies all inputs, compiles/links the fixture with the local ARMv7 toolchain, and executes two independent cold QEMU processes. It does not use a disk, network, main MEILIS image, Builder, installed product, user data or a physical device. Semihosting is restricted to trusted fixture exit.
