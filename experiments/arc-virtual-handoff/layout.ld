ENTRY(_start)
PHDRS {
    code PT_LOAD FLAGS(5);
    scratch PT_LOAD FLAGS(6);
}
SECTIONS {
    . = 0x40200000;
    .text : { KEEP(*(.text.entry)) *(.text*) *(.rodata*) } :code
    ASSERT(. <= 0x40210000, "fixture exceeds its image reservation")
    . = 0x40210000;
    .stack (NOLOAD) : {
        . += 0x1000;
        stack_top = .;
    } :scratch
    /* QEMU injects the mailbox and record beyond the ELF's load segments. */
    fixture_mailbox = 0x40211000;
    /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) }
}
