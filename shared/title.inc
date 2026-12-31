; title.inc: the series' title card, the same in every game (decision 60).
;
; Black, with the game's name in the middle in Text48's narrow letters, in
; the figure's yellow, between two bands of rainbow. Each band is five
; colours two lines deep, each colour the one before with the hue moved on
; by one and grey left out, so no table is needed. The colours roll: the
; first hue comes from a frame counter, a step every 8 frames.
;
; A game that defines TITLE_HERO also has its figure and its relic stand
; on the top band, side by side, at double width and three lines a row:
;   TITLE_HERO        ten bytes, the figure, the bottom row first
;   TITLE_RELIC       ten bytes, the relic, the bottom row first
;   TITLE_RELIC_COL   the relic's colour
; or, for a game whose relic changes, as Cloudbase's does from the title to
; the ending (decision 86), in place of the last two:
;   TITLE_RELIC_PTR   a pointer in zero page to the relic's ten bytes,
;                     followed by its colour, unless the game names
;                     TITLE_RELIC_COL for both relics, or TITLE_RELIC_COLV,
;                     a byte in zero page that holds the colour
;
;   lines  40 to  42   black: the players placed, if there are figures
;   lines  43 to 101   black
;   lines 102 to 131   the figure and the relic, if the game has them
;   lines 132 to 141   the top band
;   lines 142 to 145   black: the last two are Text48 placing its players
;   lines 146 to 155   the name
;   lines 156 to 159   black
;   lines 160 to 169   the bottom band
;   lines 170 to 230   black
;
; Use: in vertical blank, put the name's six glyph codes in T48Ptr and jsr
; T48Prep, as for the strip. The game names TITLE_COUNT, a byte in zero
; page that counts frames while the card shows. Then VBLANK_END, and
; straight after it jsr TitleCard. It clears the playfield, the players,
; the missiles, the ball and the background first, and returns early in
; line 231, so the game has the rest of that line for anything its own
; kernel does there, then `sta WSYNC` and its overscan from line 232. It
; uses A, X, Y, T48Tmp and one byte of stack more than the call.

TITLE_TOP       = 102           ; the figures' first line: 68 lines in the middle of 40 to 231
TITLE_YELLOW    = $1C           ; the figure's colour in every game, and the name's
TITLE_FIG_X         = 60            ; the figure's x; the relic is 22 to the right

        SUBROUTINE
TitleCard                       ; early in line 40, A = 0
        sta COLUBK
        sta PF0
        sta PF1
        sta PF2
        sta ENAM0
        sta ENAM1
        sta ENABL
        sta VDELP0
        sta VDELP1
        sta GRP0
        sta GRP1
        sta GRP0                ; and the delayed copies, which Text48 needs clear
        IFCONST TITLE_HERO
        lda #TITLE_FIG_X
        ldx #0
        jsr PosObject           ; ends line 40
        lda #TITLE_FIG_X+22
        ldx #1
        jsr PosObject           ; ends line 41
        sta WSYNC               ; 42
        sta HMOVE               ; 3   line 43
        lda #5                  ; both players double width
        sta NUSIZ0
        sta NUSIZ1
        lda #TITLE_YELLOW
        sta COLUP0
        IFCONST TITLE_RELIC_COL
        lda #TITLE_RELIC_COL
        ELSE
        IFCONST TITLE_RELIC_COLV
        lda TITLE_RELIC_COLV
        ELSE
        ldy #10
        lda (TITLE_RELIC_PTR),y ; the relic's colour, after its ten rows
        ENDIF
        ENDIF
        sta COLUP1
        IFNCONST TITLE_NO_REFP  ; a game that never reflects a player names this
        lda #0
        sta REFP0
        sta REFP1
        ENDIF
        sta HMCLR               ; 24 cycles after HMOVE and more
        ldy #TITLE_TOP-43       ; to the start of line 102
        ELSE
        sta WSYNC               ; ends line 40
        ldy #TITLE_TOP-41+30    ; no figures: to the start of line 132
        ENDIF
        lda TITLE_COUNT         ; the first hue: a step every 8 frames
        asl
        and #$F0
        ora #$08
        cmp #$10
        bcs .hue
        lda #$18                ; grey is left out
.hue
        sta T48Tmp
        tax
        jsr Wait
        IFCONST TITLE_HERO
        ldy #9                  ; the top row first
.row
        ldx #3                  ; three lines a row
.line
        lda TITLE_HERO,y        ; by 24: before the figure at x = 60, cycle 42
        sta GRP0
        IFCONST TITLE_RELIC_PTR
        lda (TITLE_RELIC_PTR),y
        ELSE
        lda TITLE_RELIC,y
        ENDIF
        sta GRP1
        sta WSYNC
        dex
        bne .line
        dey
        bpl .row
        ldx T48Tmp              ; line 132
        stx COLUBK              ; 14
        lda #0
        sta GRP0
        sta GRP1
        sta GRP0                ; 17: before the figures at cycle 42
        jsr BandOn              ; lines 132 to 141; early in 142, black
        ELSE
        jsr Band                ; lines 132 to 141; early in 142, black
        ENDIF
        txa
        pha                     ; the next hue, for the bottom band
        sta WSYNC
        sta WSYNC               ; 143
        bit $80                 ; 3   line 144
        lda #TITLE_YELLOW       ; 5
        jsr Text48              ; 11  lines 144 to 155, and early in 156
        pla
        tax
        ldy #4                  ; 156 to 159 black
        jsr Wait
        jsr Band                ; lines 160 to 169; early in 170, black
        ldy #231-170            ; to the start of line 231
                                ; into Wait
; Wait: Y lines, each ended by WSYNC. Keeps X.
Wait
        sta WSYNC
        dey
        bne Wait
        rts

; Band: from the start of a line, five colours two lines each, the first X
; and each the one before with the hue moved on by one, grey left out.
; Black from early in the next line. Leaves X at the hue after the last.
; BandOn: the same, with the first colour already in COLUBK.
Band
        stx COLUBK              ; 19 after Wait
BandOn
        ldy #5
.stripe
        sta WSYNC
        sta WSYNC
        txa
        clc
        adc #$10
        bcc .next
        adc #$0F                ; C set: $10 more, past grey
.next
        tax
        dey
        beq .done
        stx COLUBK              ; by 20: before the picture, at 22.7
        bne .stripe
.done
        sty COLUBK              ; Y = 0: black, by 19
        rts
TitleCardEnd
