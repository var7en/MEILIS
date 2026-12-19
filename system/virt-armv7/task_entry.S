#include "task_defs.h"

.syntax unified
.arm
.text
.global enter_user_task
.type enter_user_task,%function
enter_user_task:
    /* r0 = entry, r1 = user SP, r2 = argument. Keep an SVC return frame
       separate from untrusted registers, the user stack and exception LR. */
    push {r4-r11, r12, lr}
    cps #0x1f
    mov sp, r1
    mov lr, #0
    cps #0x13
    mov lr, r0
    ldr r3, =0x150                  /* A32 User, little-endian, A/F masked, IRQ enabled */
    msr spsr_cxsf, r3
    mov r0, r2
    mov r1, #0
    mov r2, #0
    mov r3, #0
    mov r4, #0
    mov r5, #0
    mov r6, #0
    mov r7, #0
    mov r8, #0
    mov r9, #0
    mov r10, #0
    mov r11, #0
    mov r12, #0
    movs pc, lr

.global task_svc_vector
task_svc_vector:
    mrs r12, spsr
    and r12, r12, #31
    cmp r12, #0x10
    bne unexpected_vector
    ldr r12, =TASK_CODE_VA + 4
    cmp lr, r12
    blo bad_call
    ldr r12, =TASK_CODE_VA + 4096
    cmp lr, r12
    bhi bad_call
    cmp r7, #TASK_EXIT_CALL
    bne bad_call
    mov r1, r0
    mov r0, #TASK_OK
    b task_resume
bad_call:
    mov r0, #TASK_BAD_CALL
    mov r1, #0
    b task_resume

.global task_data_abort
task_data_abort:
    mrc p15, 0, r1, c6, c0, 0      /* return fault address as diagnostic data */
    mrc p15, 0, r2, c5, c0, 0
    ldr r3, =0xc0f
    and r2, r2, r3
    cmp r2, #7
    moveq r0, #TASK_UNMAPPED_READ
    beq task_resume
    ldr r3, =0x80f
    cmp r2, r3
    moveq r0, #TASK_EXECUTABLE_WRITE
    beq task_resume
    cmp r2, #13
    moveq r0, #TASK_KERNEL_READ
    beq task_resume

.global task_other_exception
task_other_exception:
    mov r0, #TASK_OTHER_EXCEPTION
    mov r1, #0
    b task_resume

/* Context words: r0-r12, user SP/LR, resume PC, CPSR. */
.global resume_user_task
resume_user_task:
    push {r4-r11, r12, lr}
    ldr lr, =launcher_context
    ldr r1, [lr, #64]
    msr spsr_cxsf, r1
    ldmia lr, {r0-r14}^
    nop
    ldr lr, [lr, #60]
    movs pc, lr

.global task_timer_pause
task_timer_pause:
    mrs r2, spsr
    and r3, r2, #31
    cmp r3, #0x10
    bne unexpected_vector
    ldr r0, =launcher_context
    str r2, [r0, #64]
    ldr r2, [sp, #52]
    str r2, [r0, #60]
    add r2, r0, #52
    stmia r2, {sp, lr}^
    mov r3, #13
1:
    pop {r2}
    str r2, [r0], #4
    subs r3, r3, #1
    bne 1b
    add sp, sp, #4
    mov r0, #TASK_PAUSED
    mov r1, #0
    b task_resume

.global task_timer_expired
task_timer_expired:
    mrs r12, spsr
    and r12, r12, #31
    cmp r12, #0x10
    bne unexpected_vector
    mov r0, #TASK_TIMEOUT
    mov r1, #0
task_resume:
    /* Return (r0=status, r1=value) using the previously saved SVC frame.
       Never resume the faulting user instruction or use its stack here. */
    cpsid i, #0x13
    pop {r4-r11, r12, pc}
