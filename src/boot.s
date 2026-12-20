| CONSOLAME - arranque Mega Drive
 .section .vectors,"ax"
 .long 0x00FFFFF0, _start
 .rept 26
 .long _err
 .endr
 .long _rte, _rte, _vint, _rte
 .rept 32
 .long _rte
 .endr
 .ascii "SEGA MEGA DRIVE "
 .ascii "(C)TIPI 2026.DIC"
 .ascii "CONSOLAME                                       "
 .ascii "CONSOLAME                                       "
 .ascii "GM CONSOLAM-00"
 .word 0
 .ascii "J               "
 .long 0, ROM_END
 .long 0x00FF0000, 0x00FFFFFF
 .ascii "            "
 .ascii "            "
 .ascii "FELICES FIESTAS! UN ASADO ENTRE AMIGOS  "
 .ascii "JUE             "
 .text
 .globl _start
_start:
 move.w #0x2700,%sr
 tst.l 0xA10008
 move.b 0xA10001,%d0
 andi.b #0x0F,%d0
 beq.s 1f
 move.l #0x53454741,0xA14000
1: lea 0x00FFFFF0,%sp
 tst.w 0xC00004
 | Z80: bus tomado de forma permanente, el 68000 maneja el sonido
 move.w #0x100,0xA11100
 move.w #0x100,0xA11200
2: btst #0,0xA11100
 bne.s 2b
 | limpiar RAM
 lea 0x00FF0000,%a0
 move.w #0x3FF0,%d0
 moveq #0,%d1
3: move.l %d1,(%a0)+
 dbra %d0,3b
 lea _sdata,%a0
 lea 0x00FF0000,%a1
 move.l #_edata_,%d0
 sub.l %a1,%d0
 lsr.l #1,%d0
 beq.s 5f
 subq.w #1,%d0
4: move.w (%a0)+,(%a1)+
 dbra %d0,4b
5: jsr main
 bra.w 5b
_err:
 .ifdef DEBUG
 move.l %sp,0x00FFEF00
9: bra.s 9b
 .endif
 bra.w _start
_rte: rte
_vint:
 movem.l %d0-%d7/%a0-%a6,-(%sp)
 jsr vint
 movem.l (%sp)+,%d0-%d7/%a0-%a6
 rte
 .globl __mulsi3
__mulsi3:
 move.w 4(%sp),%d0
 mulu.w 10(%sp),%d0
 move.w 6(%sp),%d1
 mulu.w 8(%sp),%d1
 add.w %d1,%d0
 swap %d0
 clr.w %d0
 move.w 6(%sp),%d1
 mulu.w 10(%sp),%d1
 add.l %d1,%d0
 rts
