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
        sta ropeDy
        tax
        inx
        stx ropeSpan            ; pairs from top to bottom, both included
        lda #88
        sec
        sbc ropeBotP
        sta ropeBot             ; Y of the bottom pair

        ldx #0                  ; ropeLeft: 0 when the rope leans right going down
        lda ropeBotX
        sec
        sbc ropeTopX
        bcs .right
        eor #$FF
        adc #1                  ; C is clear: |dx|
        inx
.right
        stx ropeLeft

        sta divLo               ; whole = |dx| / dy
        lda #0
        sta divHi
        lda ropeDy
        sta divisor
        jsr Div16
        ldx divLo
        stx ropeWhole
        sta divHi               ; frac = remainder * 256 / dy
        lda #0
        sta divLo
        jsr Div16
        lda divLo
        sta ropeFrac
        lda ropeWhole
        cmp #7
        bcc .notSteep
        lda #6
        sta ropeWhole
        lda #255
        sta ropeFrac
.notSteep

        lda ropeWhole           ; the two HM values
        asl
        asl
        asl
        asl
        ldx ropeLeft
        bne .hmLeft
        eor #$FF                ; right: the negative of whole * 16
        clc
        adc #1
        sta ropeHmA
        sec
        sbc #$10
        sta ropeHmB
        jmp .hmDone
.hmLeft
        sta ropeHmA
        clc
        adc #$10
        sta ropeHmB
.hmDone

        ldx ropeWhole           ; width by slope, and half of it
        lda BallSizeTab,x
        sta ballSize
        lda BallHalfTab,x
        sta ropeHalf

        ldx ropeTopP            ; (p+1) * frac
        inx
        lda ropeFrac
        jsr Mul8
        lda #128
        sec
        sbc mulLo
        sta ropeAcc             ; (128 - (p+1)*frac) mod 256
        lda mulLo
        clc
        adc #127
        lda mulHi
        adc #0
        sta ropeOffLo           ; floor(((p+1)*frac + 127) / 256)
        ldx ropeTopP            ; plus (p+1) * whole
        inx
        lda ropeWhole
        jsr Mul8
        lda mulLo
        clc
        adc ropeOffLo
        sta ropeOffLo
        lda mulHi
        adc #0
        sta ropeOffHi

        ldx ropeLeft            ; ballX = topX -+ offset - half, mod 160
        bne .left
        lda #0                  ; right: minus the offset, plus 640 to stay
        sec                     ; above zero (the offset is at most
        sbc ropeOffLo           ; 89 * 6 + 89 = 623)
        sta ropeOffLo
        lda #0
        sbc ropeOffHi
        sta ropeOffHi
        ldx #>640
        lda #<640
        bne .base
.left
        ldx #0                  ; left: plus the offset, plus 160
        lda #160
.base                           ; X:A = the base, + topX - half + offset
        clc
        adc ropeTopX
        bcc .noCarry
        inx
.noCarry
        sec
        sbc ropeHalf
        bcs .noBorrow
        dex
.noBorrow
        clc
        adc ropeOffLo
        pha
        txa
        adc ropeOffHi
        tax
        pla
.mod                            ; at most 800: subtract 160 until under it
        cpx #0
        bne .sub
        cmp #160
        bcc .done
.sub
        sec
        sbc #160
        bcs .mod
        dex
        jmp .mod
.done
        sta ballX
        rts

BallSizeTab     .byte $00, $10, $20, $20, $30, $30, $30   ; 1, 2, 4, 4, 8, 8, 8 pixels
BallHalfTab     .byte 0, 1, 2, 2, 4, 4, 4
