#include "task_defs.h"

.syntax unified
.arm
.section .usertext,"ax",%progbits
.global user_demo
user_demo:
    sub sp, sp, #4
    ldr r1, [sp]                   /* new owner must see a zeroed stack */
    cmp r1, #0
    mvnne r0, #0
    bne finish
    add r0, r0, #7
    str r0, [sp]
    ldr r0, [sp]
finish:
    mov r7, #TASK_EXIT_CALL
    svc #0
    udf #0

.global user_bad_call
user_bad_call:
    mov r7, #2
    svc #0
    udf #0

.global user_guard_read
user_guard_read:
    ldr r1, =TASK_GUARD_VA
    ldr r0, [r1]
    b finish

.global user_code_write
user_code_write:
    ldr r1, =TASK_CODE_VA
    str r0, [r1]                  /* controlled write to this test's RX alias */
    b finish

.global user_kernel_read
user_kernel_read:
    ldr r1, =0x40200000           /* controlled probe of the privileged image mapping */
    ldr r0, [r1]
    b finish
.ltorg
