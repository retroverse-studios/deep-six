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

; Bits: bit n's mask. For PFLook and RelicHere.
Bits    .byte $01, $02, $04, $08, $10, $20, $40, $80
