.syntax unified
.arm
.section .text.entry,"ax",%progbits
.global _start
.type _start,%function
_start:
    cpsid if
    setend le
    cps #0x13
    ldr sp, =stack_top
    mrc p15, 0, r0, c1, c0, 0
    ldr r1, =0x1005
    tst r0, r1
    bne trap
    bic r0, r0, #(1 << 13)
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
    bl guest_main
    b trap
.balign 32
vectors:
    b trap
    b trap
    b trap
    b trap
    b trap
    b trap
    b trap
    b trap
trap:
    mov r0, #2
    bl guest_exit
    b trap
