; fill0.inc: helpers with no page rule, in the space the kernel's first
; page leaves. main.asm checks that they fit.

; Add16: the 16 bits at X += Y:A.
Add16
        clc
        adc 0,x
        sta 0,x
        tya
        adc 1,x
        sta 1,x
        rts

; Abs16: the 16 bits at X made positive, with their old high byte in t2:
; its bit 7 is their sign. NegIf: Neg16 if bit 7 of t2 is set.
Abs16
        lda 1,x
        sta t2
NegIf
        bit t2
        bpl NegRts16
; Neg16: the 16 bits at X = minus themselves.
Neg16
        lda #0
        sec
        sbc 0,x
        sta 0,x
        lda #0
        sbc 1,x
        sta 1,x
NegRts16
        rts
