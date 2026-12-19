#include "../task_defs.h"

.syntax unified
.arm
.section .text.entry,"ax",%progbits
.global program_start
.type program_start,%function
program_start:
    /* Finite diagnostic workload. Its result is not used by the timeout test. */
    mov r0, #1
    mov r1, #0x40000000
    mov r4, #0x73
    mov r5, #0x29
    mov lr, #0x58
    push {r4, r5, lr}
1:
    /* A disturbed register, stack pointer or stack value ends the watchdog
       exercise early and makes the expected QEMU timeout fail. */
    cmp r4, #0x73
    cmpeq r5, #0x29
    cmpeq lr, #0x58
    bne 2f
    ldm sp, {r2, r3, r6}
    cmp r2, r4
    cmpeq r3, r5
    cmpeq r6, lr
    bne 2f
    eor r0, r0, r0, lsl #7
    add r0, r0, r1
    subs r1, r1, #1
    bne 1b
    mov r7, #TASK_EXIT_CALL
    svc #0
2:  udf #0
