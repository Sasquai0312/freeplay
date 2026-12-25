ENTRY(_start)

MEMORY
{
    FLASH (rx)  : ORIGIN = 0x00010000, LENGTH = 256K
    RAM (rwx)   : ORIGIN = 0x20000000, LENGTH = 64K
    SDRAM (rwx) : ORIGIN = 0x80000000, LENGTH = 8M
}

SECTIONS
{
    .text : {
        *(.text*)
        *(.rodata*)
    } > FLASH

    .mail 0x20000000 : {
        __mail = .;
        . += 64;
    } > RAM

    .bss : {
        *(.bss*)
        *(COMMON)
    } > RAM

    .data : {
        *(.data*)
    } > RAM

    .stack (NOLOAD) : {
        __stack_limit = .;
        . += 8192;
        __stack_top = .;
    } > RAM

    .pcm (NOLOAD) : {
        __pcm = .;
        . += 6M;
    } > SDRAM
}
