SECTIONS { . = 0x3be000; .text : { *(.text.0anchor) *(.text .text.*) *(.rodata .rodata.*) } 
 .bad : { *(.data .data.* .bss .bss.* .got .got.* .data.rel.ro*) } /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) } }
