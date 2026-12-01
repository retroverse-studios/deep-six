; fill2.inc: helpers with no page rule, in the space Text48's page leaves.
; main.asm checks that they fit.

; Walk: left or right one pixel, facing and vx saying which.
        SUBROUTINE
Walk
        lda #0
        sta vxLo
        sta vxHi
        bit stick               ; V: left
        bvc .notL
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

; AbsU: A = min(|angle unit|, 64). SinMag: A = 127 |sin|, and the table
; index in Y. CosMag, in physics.inc, is its partner.
        SUBROUTINE
AbsU
        lda angHi
        bpl .p
        eor #$FF
        clc
        adc #1
.p
        cmp #65
        bcc .r
        lda #64
.r
        rts
SinMag
        jsr AbsU
        lsr
        tay
        lda SinTab,y
        rts
