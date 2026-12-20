OUTPUT_FORMAT("elf32-m68k")
OUTPUT_ARCH(m68k)
ENTRY(_start)
MEMORY {
 rom (rx) : ORIGIN = 0, LENGTH = 4M
 ram (rwx) : ORIGIN = 0x00FF0000, LENGTH = 60K
}
SECTIONS {
 .text : { KEEP(*(.vectors)) *(.text*) . = ALIGN(4); *(.rodata*) . = ALIGN(4); } >rom
 _sdata = .;
 .data : AT(_sdata) { *(.data*) . = ALIGN(4); } >ram
 _edata_ = ADDR(.data)+SIZEOF(.data);
 .bss (NOLOAD) : { *(.bss*) *(COMMON) . = ALIGN(4); _end = .; } >ram
 ROM_END = _sdata + SIZEOF(.data) - 1;
 /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) *(.gnu*) }
}
