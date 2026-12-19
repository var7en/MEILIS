.syntax unified
.cpu cortex-a9
.arm

.section .text
.global _start
.type _start, %function

_start:
    mov     r0, #4                  @ SYS_WRITE0
    adr     r1, message
    svc     #0x123456

    mov     r0, #0x18               @ SYS_EXIT (AArch32: reason is passed directly)
    movw    r1, #0x0026
    movt    r1, #0x0002             @ ADP_Stopped_ApplicationExit
    svc     #0x123456

1:
    b       1b

message:
    .asciz  "MEILIS_LEGACY_FIRST_ARMV7_OK\n"

.size _start, . - _start
