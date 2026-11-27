; pos.inc: horizontal positioning.
;
; PosObject: A = x, 0 to 159. X = object: 0 P0, 1 P1, 2 M0, 3 M1, 4 BL.
;   Starts with its own sta WSYNC, so it takes one scanline, and writes
;   the fine shift to the object's HM register. The caller strobes HMOVE
;   straight after the next WSYNC, then leaves the HM registers alone
;   for 24 cycles before HMCLR.
;
;   The loop subtracts 15 in 5 cycles, the time the beam takes to draw 15
;   pixels. `sta.wx` is 5 cycles on purpose: with it the RESP strobe lands
;   at cycle 23 plus 5 per loop, which puts a player exactly at x. Missiles
;   and the ball are drawn one pixel further left than players by the TIA,
;   so add 1 to their x. Gate 6 measures both from screenshots.
;
;   The divide loop must not cross a page, or every turn costs 6 cycles.
;
; The packed form used between bands by the Band kernel will be added
; with the first Band game, Soundings.

        SUBROUTINE
PosObject
        sec
        sta WSYNC
.div
        sbc #15
        bcs .div
        IF ((.div) / 256) != ((.div+4) / 256)
            ECHO "PosObject's loop crosses a page"
            ERR
        ENDIF
        eor #7
        asl
        asl
        asl
        asl
        sta.wx HMP0,x
        sta RESP0,x
        rts
