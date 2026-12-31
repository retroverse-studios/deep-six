; fill1.inc: helpers with no page rule, in the space the kernel's second
; page leaves. main.asm checks that they fit.

; WrapIf: A = x. Past a side, out of it and in at the other, the way
; vx goes; the room there is built next frame. WrapN: the same, out of the
; left if N is set and out of the right if not.
WrapIf
        cmp #160
        bcc WrapRts
        bit vxHi
WrapN
        bpl .sub
        ldx #$FF                ; out of the left, in at the right
        lda #WIDTH_HI
        bne .wrap
.sub
        ldx #1                  ; out of the right
        lda #256-WIDTH_HI
.wrap
        clc
        adc cxHi
        sta cxHi
        stx roomChange
WrapRts
        rts

; Shr16: the 16 bits at X shifted right Y times, Y at least 1. Returns
; them in A, the low byte, and Y, the high, with Z set if that is 0.
Shr16
        lsr 1,x
        ror 0,x
        dey
        bne Shr16
        lda 0,x
        ldy 1,x
        rts

; Bits: bit n's mask. For PFLook and RelicHere.
Bits    .byte $01, $02, $04, $08, $10, $20, $40, $80
