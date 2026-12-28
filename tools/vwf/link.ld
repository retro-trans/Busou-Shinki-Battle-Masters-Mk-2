SECTIONS {
  . = LAB1; .lab1 : { *(.lab1) }
  . = LAB2; .lab2 : { *(.lab2) }
  . = BASE; .text : { *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.sdata*) . = ALIGN(4); }
  . = BSS; .bss (NOLOAD) : { *(.bss .bss.* .sbss* COMMON) }
  /DISCARD/ : { *(.reginfo .MIPS* .comment .note* .pdr .eh_frame* .gnu*) }
}
