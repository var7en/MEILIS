ENTRY(_start)
PHDRS {
    rx PT_LOAD FLAGS(5);
    ro PT_LOAD FLAGS(4);
    rw PT_LOAD FLAGS(6);
}
SECTIONS {
    . = 0x40200000;
    image_start = .;
    .text : { KEEP(*(.text.entry)) *(.text*) *(.rodata*) } :rx
    . = ALIGN(4096);
    .usertext : {
        user_image_start = .;
        KEEP(*(.usertext))
        ASSERT(. <= user_image_start + 4096, "user code exceeds its dedicated page")
        . = user_image_start + 4096;
    } :rx
    .init_image : {
        init_image_start = .;
        KEEP(*(.init_payload))
        init_image_end = .;
    } :ro
    ASSERT(init_image_end - init_image_start <= 16384, "initial image exceeds 16 KiB")
    . = ALIGN(4096);
    .data : { *(.data*) } :rw
    .bss (NOLOAD) : {
        . = ALIGN(8);
        bss_start = .;
        *(.bss*) *(COMMON)
        . = ALIGN(8);
        bss_end = .;
    } :rw
    .handoff (NOLOAD) : {
        . = ALIGN(8);
        handoff_start = .;
        . += 256;
        handoff_end = .;
    } :rw
    .stacks (NOLOAD) : {
        . = ALIGN(8);
        . += 4096;
        svc_stack_top = .;
        . += 1024;
        irq_stack_top = .;
        . += 256;
        und_stack_top = .;
        . += 256;
        abt_stack_top = .;
    } :rw
    image_end = ALIGN(4096);
    ASSERT(image_end <= 0x40300000, "image exceeds the MMU probe's identity section")
    /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) }
}
