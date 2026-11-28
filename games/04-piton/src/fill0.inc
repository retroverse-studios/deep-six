; fill0.inc: physics helpers with no page rule, in the space the kernel's
; first page leaves. main.asm checks that they fit.

; Add16: the 16 bits at X += Y:A.
Add16
        clc
        adc 0,x
        sta 0,x
        tya
        adc 1,x
        sta 1,x
        rts

; Neg16: the 16 bits at X = minus themselves.
Neg16
        lda #0
        sec
        sbc 0,x
        sta 0,x
        lda #0
        sbc 1,x
        sta 1,x
        rts

; NegAY: Y:A = -Y:A.
NegAY
        eor #$FF
        clc
        adc #1
        pha
        tya
        eor #$FF
        adc #0
        tay
        pla
        rts

; WrapAdd: out of the left side, in at the right; the room to the left is
; built next frame. WrapSub: out of the right.
WrapAdd
        ldx #$FF
        lda #WIDTH_HI
        bne Wrap
WrapSub
        ldx #1
        lda #256-WIDTH_HI
Wrap
        clc
        adc cxHi
        sta cxHi
        stx roomChange
        rts

