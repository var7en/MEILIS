.syntax unified
.arm
#include "task_defs.h"
.section .text.entry,"ax",%progbits
.global _start
.type _start,%function
_start:
    /* QEMU secure=off, virtualization=off: privileged A32 reset context. */
    cpsid if
    setend le
    cps #0x12
    ldr sp, =irq_stack_top
    cps #0x1b
    ldr sp, =und_stack_top
    cps #0x17
    ldr sp, =abt_stack_top
    cps #0x13
    ldr sp, =svc_stack_top

    /* The direct-loader reset context must already have MMU and caches off. */
    mrc p15, 0, r0, c1, c0, 0
    ldr r1, =0x1005
    tst r0, r1
    bne unexpected_vector
    bic r0, r0, #(1 << 13)  /* select VBAR over high vectors */
    mcr p15, 0, r0, c1, c0, 0
    isb

    ldr r0, =vectors
    mcr p15, 0, r0, c12, c0, 0
    isb
    ldr r0, =bss_start
    ldr r1, =bss_end
    mov r2, #0
1:
    cmp r0, r1
    strlo r2, [r0], #4
    blo 1b
    bl boot_main
    b stop

.balign 32
vectors:
    b unexpected_vector
    b undefined_vector
    b task_svc_vector
    b other_task_vector
    b data_abort_vector
    b unexpected_vector
    b irq_vector
    b unexpected_vector

undefined_vector:
    /* Only the explicit bring-up probe may resume. Return 1 in its r0. */
    push {r1}
    mrs r1, spsr
    and r1, r1, #31
    cmp r1, #0x10
    popeq {r1}
    beq task_other_exception
    ldr r1, =probe_resume
    cmp lr, r1
    bne unexpected_vector
    pop {r1}
    mov r0, #1
    movs pc, lr

.global probe_undefined
.type probe_undefined,%function
probe_undefined:
    mov r0, #0
    udf #0
probe_resume:
    bx lr

data_abort_vector:
    push {r1-r3}
    mrs r1, spsr
    and r1, r1, #31
    cmp r1, #0x10
    popeq {r1-r3}
    beq task_data_abort
    ldr r1, =translation_access + 8
    mov r2, #5                       /* section translation fault on a load */
    cmp lr, r1
    beq verify_abort
    ldr r1, =write_access + 8
    ldr r2, =0x80d                   /* section permission fault on a store */
    cmp lr, r1
    bne unexpected_vector
verify_abort:
    mrc p15, 0, r1, c6, c0, 0
    cmp r1, r0
    bne unexpected_vector
    mrc p15, 0, r1, c5, c0, 0
    ldr r3, =0xc0f                  /* DFSR status bits and WnR */
    and r1, r1, r3
    cmp r1, r2
    bne unexpected_vector
    pop {r1-r3}
    mov r0, #1
    movs pc, lr                     /* skip access and its normal zero return */

.global probe_translation
.type probe_translation,%function
probe_translation:
translation_access:
    ldr r1, [r0]
    mov r0, #0
    bx lr

.global probe_write_permission
.type probe_write_permission,%function
probe_write_permission:
write_access:
    str r1, [r0]
    mov r0, #0
    bx lr

irq_vector:
    sub lr, lr, #4
    push {r0-r12, lr}
    bl platform_irq
    cmp r0, #0
    beq 3f
    cmp r0, #TASK_PAUSED
    beq task_timer_pause
    add sp, sp, #56
    b task_timer_expired
3:
    pop {r0-r12, lr}
    movs pc, lr

other_task_vector:
    mrs r12, spsr
    and r12, r12, #31
    cmp r12, #0x10
    beq task_other_exception
    b unexpected_vector

.global unexpected_vector
unexpected_vector:
    b stop

.global stop
.type stop,%function
stop:
    cpsid if
2:
    wfi
    b 2b
