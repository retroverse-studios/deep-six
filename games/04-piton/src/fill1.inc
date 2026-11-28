; fill1.inc: physics helpers with no page rule, in the space the kernel's
; second page leaves. main.asm checks that they fit.

; Walk: left or right one pixel, facing and vx saying which.
        SUBROUTINE
Walk
        lda #0
        sta vxLo
        sta vxHi
        lda stick
        and #STICK_L
        beq .notL
        dec cxHi
        lda #$FF
        bne .set
.notL
        bit stick
        bpl .rts
        inc cxHi
        lda #1
.set
        sta facing
        sta vxHi
.rts
        rts

WrapAdd
        lda cxHi
        clc
        adc #WIDTH_HI
        sta cxHi
        rts
WrapSub
        lda cxHi
        sec
        sbc #WIDTH_HI
        sta cxHi
        rts

