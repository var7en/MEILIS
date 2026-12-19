ENTRY(program_start)
SECTIONS {
    . = 0x10000000;
    .text : { *(.text.entry) *(.text*) *(.rodata*) }
    ASSERT(program_start == ADDR(.text), "program entry must be byte zero")
    ASSERT(SIZEOF(.text) <= 4096, "program exceeds a user page")
    /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
