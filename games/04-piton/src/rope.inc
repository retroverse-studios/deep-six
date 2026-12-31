; rope.inc: work out, in vertical blank, how the kernel draws the rope.
;
; In:   ropeTopX, ropeTopP   the top point: x 0-159, pair 0-88 from the top
;       ropeBotX, ropeBotP   the bottom point. ropeBotP > ropeTopP
; Out:  ropeBot, ropeSpan    the rope's pairs in kernel Y units (Y = 88 - pair)
;       ropeFrac, ropeAcc    the slope's fraction and the accumulator's start
;       ropeHmA, ropeHmB     HMBL for a step of whole and whole + 1 pixels
;       ballX                where to place the ball before the kernel
;       ballSize             CTRLPF bits 4-5
;
; The kernel steps the ball on every pair, from pair 0, whether or not the
; rope is there, and only turns it on between the two points. So the ball
; starts where the rope's line would cross pair 0, and the TIA's positions
; wrap round the 160 pixels of the line, so that point may be off screen.
;
; With slope s = whole + frac/256 pixels a pair and p = ropeTopP:
;   after pair k the ball has moved (k+1)*whole + carries, where the carries
;   so far are floor((acc + (k+1)*frac) / 256).
;   Starting acc at (128 - (p+1)*frac) mod 256 makes the carries at the top
;   pair a whole number plus a half, so every pair below rounds to the
;   nearest pixel of the true line, and the top pair is exactly on it.
;   The ball must then start at ropeTopX - (p+1)*whole - floor(((p+1)*frac
;   + 127) / 256), moved the other way for a rope that leans left.
;   p is 4 or 8, the underside of the solid rock an anchor is in, so the
;   products are shifts and the offset is under 64 pixels.
;
; Steep ropes: HMOVE moves the ball at most 7 pixels left, so the whole part
; is held to 6 pixels a pair. A steeper rope is drawn at 6 + 255/256 and does
; not reach its bottom point. Piton's swing limit keeps ropes shallower than
; that. The ball is 1, 2, 4 or 8 pixels wide as the slope grows, so the rope
; never breaks into dots, and it is centred on the line.

        SUBROUTINE
RopeSetup
        lda ropeBotP
        sec
        sbc ropeTopP
        beq .none
        bcs .some
.none
        lda #0                  ; no rope: an empty span never turns the ball on
        sta ropeSpan
        sta ropeHmA
        sta ropeHmB
        rts
.some
        sta divisor             ; dy, for the divide below
        tax
        inx
        stx ropeSpan            ; pairs from top to bottom, both included
        lda #88                 ; C is set: bcs .some
        sbc ropeBotP
        sta ropeBot             ; Y of the bottom pair

        ldx #0                  ; ropeLeft: 0 when the rope leans right going
        lda ropeBotX            ; down, $FF when it leans left
        sec
        sbc ropeTopX
        bcs .right
        eor #$FF
        adc #1                  ; C is clear: |dx|
        dex
.right
        stx ropeLeft

        sta divLo               ; whole = |dx| / dy
        lda #0
        sta divHi
        jsr Div16
        ldx divLo
        stx ropeWhole
        lda #0                  ; frac = remainder * 256 / dy: Div16 left the
        sta divLo               ; remainder in divHi
        jsr Div16
        lda divLo
        sta ropeFrac
        lda ropeWhole
        cmp #7
        bcc .notSteep
        lda #255
        sta ropeFrac
        lda #6
        sta ropeWhole
.notSteep
                                ; A = whole: the two HM values, 16 apart. Leaning left,
        ldx ropeLeft            ; whole * 16 in ropeHmA and 16 more in ropeHmB.
        bne .hm                 ; Leaning right, their negatives: -whole * 16
        eor #$FF                ; in ropeHmA and 16 less, -(whole + 1) * 16,
.hm                             ; in ropeHmB. Both take the larger, then the
        asl                     ; smaller goes to ropeHmB + X: X is $FF to
        asl                     ; the left, 0 to the right
        asl
        asl
        tay
        clc
        adc #$10
        sta ropeHmA
        sta ropeHmB
        sty ropeHmB,x

        ldx ropeWhole           ; width by slope
        lda BallSizeTab,x
        sta ballSize

        lda ropeTopP            ; the slope, 8.8, times p + 1. The top is an
        lsr                     ; anchor, the underside of solid rock, so p
        lsr                     ; is 4 or 8: shift twice or three times, and
        tax                     ; add once. The high byte stays in A
        inx
        lda ropeFrac
        sta ropeOffLo
        lda ropeWhole
.shift
        asl ropeOffLo
        rol
        dex
        bne .shift
        tay
        lda ropeOffLo
        clc
        adc ropeFrac
        sta ropeOffLo
        tya
        adc ropeWhole
        tay                     ; at most 9 * 7 = 63 pixels: C is clear
        lda #129                ; less the carry's 1
        sbc ropeOffLo
        sta ropeAcc             ; (128 - (p+1)*frac) mod 256
        lda ropeOffLo           ; C = the fraction + 127 carries
        cmp #129
        tya
        adc #0
        sta ropeOffLo           ; the offset, rounded: floor((p+1)*slope + 127/256)

        lda ropeTopX            ; ballX = topX -+ offset - half, mod 160
        ldx ropeLeft
        bne .left
        sec
        sbc ropeOffLo
        bcs .half
        adc #160                ; under 0: + 160, and C comes out set
        bcs .half
.left
        clc
        adc ropeOffLo           ; at most 222
.half
        ldx ropeWhole           ; less half the ball's width
        sec
        sbc BallHalfTab,x
        bcs .mod
        adc #160
.mod
        cmp #160
        bcc .done
        sbc #160
.done
        sta ballX
        rts

; BallSizeTab and BallHalfTab are in main.asm, after the title's Lantern,
; which shares a byte with them.
