#include "../task_defs.h"

.syntax unified
.arm
.section .text.entry,"ax",%progbits
.global program_start
.type program_start,%function
program_start:
    /* Sum the bytes of a local string; use the mapped user stack to return it. */
    adr r1, message
    mov r0, #0
1:
    ldrb r2, [r1], #1
    cmp r2, #0
    addne r0, r0, r2
    bne 1b
    push {r0}
    pop {r0}
    mov r7, #TASK_EXIT_CALL
    svc #0
    udf #0
message:
    .asciz "MEILIS"
    .balign 4
