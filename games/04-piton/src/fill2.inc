; fill2.inc: physics helpers with no page rule, in the space Text48's page
; leaves. main.asm checks that they fit.

; AbsU: A = min(|angle unit|, 64). SinMag: A = 127 |sin|. CosMag: A = 127
; cos. Both leave the table index in Y.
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
CosMag
        jsr AbsU
        eor #$FF
        sec
        adc #64                 ; 64 - |u|
        lsr
        tay
        lda SinTab,y
        rts

