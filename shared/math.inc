; math.inc: an 8 by 8 multiply and a 16 by 8 divide, for vertical blank.
;
; RAM, 4 bytes: mulLo, mulHi, mulTmp, divisor. Div16 uses mulLo and
; mulHi as its dividend, so the two share bytes:
;   divLo = mulLo, divHi = mulHi.
;
; Mul8: A * X -> mulHi:mulLo. About 140 cycles, a loop of eight. Uses A
;   and X.
;
; Div16: mulHi:mulLo / divisor -> quotient in mulLo, remainder in A and
;   mulHi. mulHi must be less than divisor, so the quotient fits a byte.
;   About 150 cycles. Uses A and X.
;

divLo           = mulLo
divHi           = mulHi

        SUBROUTINE
Mul8
        stx mulLo               ; the multiplier, shifted out a bit at a time
        tax
        beq .zero
        dex
        stx mulTmp              ; the multiplicand less one: each add comes
        lda #0                  ; with the carry set, so it adds the whole
        lsr mulLo
        ldx #8
.bit
        bcc .skip
        adc mulTmp
.skip
        ror
        ror mulLo
        dex
        bne .bit
        sta mulHi
        rts
.zero
        sta mulLo
        sta mulHi
        rts

        SUBROUTINE
Div16
        ldx #8
        lda divHi
.bit
        asl divLo
        rol
        bcs .take               ; nine bits: certainly at least the divisor
        cmp divisor
        bcc .next
.take
        sbc divisor             ; C is set on both paths here
        inc divLo
.next
        dex
        bne .bit
        sta divHi
        rts
