; title.inc: the series' title card, the same in every game (decision 60).
;
; Black, with the game's name in the middle in Text48's narrow letters and
; five lines of rainbow above it and five below. Each stripe's colour is
; the one before it with the hue moved on by one, so no table is needed:
; $18 gold at the top, through orange, red, purple and blue, to $A8 at the
; bottom.
;
;   lines  40 to 122   black
;   lines 123 to 127   stripes, $18 to $58
;   lines 128 to 131   black: the last two are Text48 placing the players
;   lines 132 to 141   the name
;   lines 142 to 145   black
;   lines 146 to 150   stripes, $68 to $A8
;   lines 151 to 230   black
;
; Use: in vertical blank, put the name's six glyph codes in T48Ptr and jsr
; T48Prep, as for the strip. Then VBLANK_END, and straight after it jsr
; TitleCard. It clears the playfield, the players, the missiles, the ball
; and the background first, and returns early in line 231, so the game has
; the rest of that line for anything its own kernel does there, then
; `sta WSYNC` and its overscan from line 232. It uses A, X and Y.

TITLE_TOP       = 123           ; the first stripe: 28 lines, in the middle of 40 to 231
TITLE_HUE       = $18           ; the first stripe's colour, the hue moving on by $10 a line

        SUBROUTINE
TitleCard                       ; early in line 40, A = 0
        sta COLUBK
        sta PF0
        sta PF1
        sta PF2
        sta GRP0
        sta GRP1
        sta GRP0                ; and the delayed copies, which Text48 needs clear
        sta ENAM0
        sta ENAM1
        sta ENABL
        ldy #TITLE_TOP-40       ; to the start of line 123
        ldx #TITLE_HUE
        jsr Band                ; lines 123 to 127; early in 128, black
        sta WSYNC
        sta WSYNC               ; 129
        bit $80                 ; 3   line 130
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  lines 130 to 141, and early in 142
        ldy #4                  ; 142 to 145 black
        ldx #TITLE_HUE+$50
        jsr Band                ; lines 146 to 150; early in 151, black
        ldy #231-151            ; to the start of line 231
.end
        sta WSYNC
        dey
        bne .end
        rts

; Band: Y lines each ended by WSYNC, then five lines of stripes coloured X,
; X + $10 and so on, then black from early in the next line.
Band
        sta WSYNC
        dey
        bne Band
        ldy #5
.stripe
        stx COLUBK              ; 9 on the first line, 8 after: before the picture, at 22.7
        txa
        clc
        adc #$10
        tax
        sta WSYNC
        dey
        bne .stripe
        sty COLUBK              ; Y = 0: black
        rts
TitleCardEnd
