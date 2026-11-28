; selftest.asm: a ROM for shared/tools/selftest.py.
;
; Built four ways. Plain, it keeps the frame and every window, and the
; gates must pass it. Each define breaks one rule, and the gates must
; catch it:
;   -DLATE_WRITE    one kernel line writes GRP0 at cycle 30, outside its window
;   -DLONG_FRAME    one extra line before overscan: 263 lines
;   -DOVERRUN       vertical-blank logic runs past its timer
;
; It also holds the shared routines that the M0 ROM does not use, so that
; the self-test can call them directly: rand.inc and pos.inc.

        processor 6502
        include "vcs.h"
        include "frame.inc"

        SEG.U ram
        ORG $80
randLo          ds 1
randHi          ds 1
roomSeed        ds 1
swPrev          ds 1
xpos            ds 1
mulLo           ds 1            ; math.inc
mulHi           ds 1
mulTmp          ds 1
divisor         ds 1
RamEnd

        SEG code
        ORG $F000
Reset
        COLD_START
        lda #1
        sta randLo
        sta roomSeed

MainLoop
        FRAME_START
        IFCONST OVERRUN
        ldy #3
.burnOuter
        ldx #0
.burn
        dex
        bne .burn
        dey
        bne .burnOuter
        ENDIF
        inc xpos
        lda xpos
        cmp #160
        bcc .xok
        lda #0
        sta xpos
.xok
        ldx #0
        jsr PosObject
        sta WSYNC
        sta HMOVE
        VBLANK_END

        ldx #192
Kernel
        sta WSYNC
        lda #$FF
        IFCONST LATE_WRITE
        cpx #100
        bne .onTime
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
.onTime
        ENDIF
        sta GRP0
        dex
        bne Kernel
KernelEnd
        IFCONST LONG_FRAME
        sta WSYNC
        ENDIF
        OVERSCAN_START
        lda #0
        sta GRP0
        sta HMCLR
        OVERSCAN_END
        jmp MainLoop

Sentinel                        ; the self-test returns subroutines here
        jmp Sentinel

        include "rand.inc"
        include "pos.inc"
        include "switches.inc"
        include "math.inc"
CodeEnd

        ORG $FFFA
        .word Reset, Reset, Reset
