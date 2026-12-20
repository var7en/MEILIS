# Stage 07 copied ARMv7/QEMU supervisor lifecycle adapter

`test_slice.py` builds only a copied ARMv7 source tree and checks one bounded 16-byte User/MMU/SVC lifecycle record. It directs bootstrap, current-token ready/fault, bounded restart, stale-token rejection and exhausted restart refusal. It is not a real supervisor, scheduler, process implementation or public ABI.

```sh
python3 system/virt-armv7/experiments/supervisor_service/test_slice.py --out /absolute/new/stage07-output
```
