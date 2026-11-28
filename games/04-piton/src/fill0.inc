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

; ClampL: A into L_MIN to L_MAX.
        SUBROUTINE
ClampL
        cmp #L_MIN
        bcs .a
        lda #L_MIN
.a
        cmp #L_MAX+1
        bcc .b
        lda #L_MAX
.b
        rts

