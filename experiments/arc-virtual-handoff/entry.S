.syntax unified
.arm
.section .text.entry,"ax",%progbits
.global _start
.type _start,%function
_start:
    cpsid if
    ldr sp, =stack_top
    ldr r0, =fixture_mailbox
    ldr r0, [r0]
    bl fixture_entry
1:
    wfi
    b 1b
.size _start, . - _start
