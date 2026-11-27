; switches.inc: the console switches, read once per frame.
;
; Needs one byte of RAM, `swPrev`, that the reset routine leaves at 0.
;
; ReadSwitches returns, in A, the switches pressed since last frame:
;   bit 0  RESET
;   bit 1  SELECT
; A held switch counts once. Z is set when neither was pressed.
;
; The difficulty switches are read where they are used:
;   bit SWCHB  ->  V set when the left switch is at A (bit 6)
;                  N set when the right switch is at A (bit 7)

        SUBROUTINE
ReadSwitches
        lda SWCHB
        and #%00000011
        eor #%00000011          ; 1 = held
        tay
        eor swPrev              ; 1 = changed since last frame
        sty swPrev
        and swPrev              ; changed and held: pressed this frame
        rts
