# SPIC-H1 — private host-only semantic candidate

Этот каталог реализует только ограниченную доверенную C11-модель профиля [Stage 09](../../../../FOUNDATION/MEILIS_STAGE_09_SPIC_H1_IMPLEMENTATION_PROFILE.md). Это не процесс, IPC transport, kernel enforcement, публичный ABI или service implementation.

`test_h1.py` всегда создаёт новый output, копирует фактически использованные исходники в него, компилирует **копию** с strict C11 + ASan/UBSan и запускает directed tests, два детерминированных корпуса, независимый Python event-oracle и mutation checks. Результаты не должны записываться в этот каталог.

```sh
python3 system/virt-armv7/experiments/service_process/test_h1.py \
  --out /absolute/fresh/h1-output
```

Ограничения и non-claims профиля остаются обязательными. Никакой ARMv7/QEMU runtime из этой модели не следует.
