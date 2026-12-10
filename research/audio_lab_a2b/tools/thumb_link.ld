/* Isolated offline link script — NOT a Play+ image layout. Size measurement only. */
ENTRY(al_analyze)
SECTIONS
{
  .text 0x10000000 : {
    *(.text*)
    *(.rodata*)
  }
  .data : {
    *(.data*)
  }
  .bss : {
    *(.bss*)
    *(COMMON)
  }
}
