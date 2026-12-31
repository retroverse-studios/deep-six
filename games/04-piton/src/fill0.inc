; fill0.inc: helpers with no page rule, in the space the kernel's first
; page leaves. main.asm checks that they fit.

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

; RopeHeld: C clear if the rope is held: on it, or standing tied on.
; Uses Y.
        SUBROUTINE
        IF ROPE != 2 || TIED != 3
            ECHO "RopeHeld assumes ROPE is 2 and TIED 3"
            ERR
        ENDIF
RopeHeld
        ldy pMode               ; ROPE 2 and TIED 3 less 2 are under 2
        dey
        dey
        cpy #2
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
