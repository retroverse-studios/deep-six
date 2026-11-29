; kernel.inc: the scrolling Band kernel. Soundings' trench, lines 40 to 231.
;
; A two-line kernel. The trench is 84 pairs of lines, 51 to 218, and line
; 50, which shows the top row's walls a line early. Above it are 10 black
; lines, and below it line 219 and the status strip.
;
; A band is 12 pairs and holds one thing, drawn with player 1. A wall row
; is 6 pairs: a band is two rows. Within a band:
;
;   pair 0        the band's first row begins
;   pair 1        the thing's fine shift is written, its count loaded
;   pair 2        the reposition pair: RESP1, then HMOVE moves it
;   pair 3        the thing's picture pointer and colour
;   pairs 4-11    the thing, 8 rows
;   pair 6        the band's second row begins
;
; So a row never begins on a reposition pair. The trench always shows 7
; bands' worth: the last 12 - scroll pairs of band 0, bands 1 to 6 whole,
; and the first `scroll` pairs of band 7. Band 0's thing is placed in
; vertical blank.
;
; Each pair:
;   line A   HMOVE; store both players' pictures, looked up on the line
;            before; then one event, chosen by the pair within the band
;   line B   HMOVE; store the row's colour and playfield; look up both
;            players' pictures for the next pair; count
;
; HMOVE is strobed on every line, so the left edge has an even black bar
; 8 pixels wide. All HM registers are clear except player 1's between
; pair 1 and the reposition pair's second line.
;
; A row's playfield comes from its one byte: the wall's width in its top
; five bits and a pillar code in the bottom three. The event at pairs 5
; and 11 reads the next row's byte; the one at pairs 6 and 0 looks up its
; three playfield values, and line B of that pair shows them.
;
; Y counts pairs, 84 down to 1. `pairsLeft` counts the pairs left in the
; band, 11 down to 0. X is free except from pair 1's event to the
; reposition, when it holds the count.
;
; Entered straight after VBLANK_END, at cycle 3 of line 40, with: CTRLPF
; reflect; the top row's PF0, PF1 and PF2 on screen and in pf0, pf1 and
; pf2, its colour in pfCol and COLUPF black; rowW and rowPil those of the row rowNext - 1; both
; players placed and the HM registers clear; g0 and g1 the first pair's
; pictures; gfx1 and COLUP1 band 0's; pairsLeft 11 - scroll; bandIdx 0;
; ev + 1 the events' page. Leaves by `jmp KernelDone` early in line 232.
;
; Landing cycles are in the comments, and tools/timing.py holds gate 5 to
; them. The events, line B and the reposition sit in one page, for the
; jump through `ev` and so that no branch crosses a page. The way in is
; after them, outside that page.

PAIRS           = 84

        SUBROUTINE
; ---- line A ----------------------------------------------------------
PairW
        sta WSYNC
PairA
        sta HMOVE               ; 3
        lda g0
        sta GRP0                ; 9
        lda g1
        sta GRP1                ; 15
        ldx pairsLeft           ; 18
        lda EventLo,x           ; 22
        sta ev                  ; 25
        jmp (ev)                ; 30

; pair 1: the thing's fine shift, and its count in X until the reposition
EvArm
        ldx bandIdx             ; 33
        lda bandPos,x           ; 37
        sta HMP1                ; 40  24 cycles and more after HMOVE
        and #$0F                ; 42
        tax                     ; 44
        jmp LineB               ; 47

; pair 3: the thing's picture and colour. Its first row shows on pair 4,
; where Y is one less than here: gfx1 = shape + 8 - Y.
EvThing
        ldx bandIdx             ; 33
        lda bandKind,x          ; 37
        tax                     ; 39
        lda KindCol,x           ; 43
        sta COLUP1              ; 46
        sty tmp                 ; 49
        lda ShapeTop,x          ; 53
        sec                     ; 55
        sbc tmp                 ; 58
        sta gfx1                ; 61
        lda #>ShapePage         ; 63
        sbc #0                  ; 65
        sta gfx1+1              ; 68
        jmp LineB               ; 71

; pairs 5 and 11: the next row's byte: its pillar and its wall's width
EvRow
        ldx rowNext             ; 33
        inc rowNext             ; 38
        lda rowByte,x           ; 42
        sta tmp                 ; 45
        and #7                  ; 47
        tax                     ; 49
        lda PillarPF2,x         ; 53
        sta rowPil              ; 56
        lda tmp                 ; 59
        lsr
        lsr
        lsr                     ; 65
        sta rowW                ; 68
        jmp LineB               ; 71

; pairs 6 and 0: that row's playfield, which line B of this pair shows
EvWalls
        ldx rowW                ; 33
        lda WallPF0,x           ; 37
        sta pf0                 ; 40
        lda WallPF1,x           ; 44
        sta pf1                 ; 47
        lda WallPF2,x           ; 51
        ora rowPil              ; 54
        sta pf2                 ; 57
                                ; and into line B

; ---- line B ----------------------------------------------------------
LineB
        sta WSYNC
        sta HMOVE               ; 3
        lda pfCol
        sta COLUPF              ; 9   by 25: the bar hides pixels 0 to 7
        lda pf0
        sta PF0                 ; 15  by 25
        lda pf1
        sta PF1                 ; 21  by 28
        lda pf2
        sta PF2                 ; 27  by 33
        dey                     ; 29
        beq TrenchEnd           ; 31
        lda SubRow,y            ; 35
        sta g0                  ; 38
        lda (gfx1),y            ; 43, or 44 across a page
        sta g1                  ; 47
        dec pairsLeft           ; 52
        bmi .newBand            ; 54
        lda pairsLeft           ; 57
        cmp #9                  ; 59
        beq ReposW              ; 62: pair 2 is next, the reposition pair
        jmp PairW               ; 64, and WSYNC by 67

; ---- the reposition pair ---------------------------------------------
ReposW
        sta WSYNC               ; by 65
        sta HMOVE               ; 3   it moves the old place: the thing is blank
        lda g0
        sta GRP0                ; 9
.wait
        dex
        bpl .wait               ; 5 cycles a turn, less 1
        sta RESP1               ; 16 + 5 * count
        sta WSYNC               ; by 74
        sta HMOVE               ; 3   and this one moves it into place
        lda pfCol
        sta COLUPF              ; 9
        lda pf0
        sta PF0                 ; 15
        lda pf1
        sta PF1                 ; 21
        lda pf2
        sta PF2                 ; 27
        sta HMCLR               ; 30  24 cycles after HMOVE
        dey                     ; 32
        beq TrenchEnd           ; 34
        lda SubRow,y            ; 38
        sta g0                  ; 41
        lda #0                  ; 43
        sta g1                  ; 46  nothing shows on pair 3
        dec pairsLeft           ; 51
        jmp PairW               ; 54

.newBand                        ; 55
        lda #11                 ; 57
        sta pairsLeft           ; 60
        inc bandIdx             ; 65
        jmp PairW               ; 68, and WSYNC by 71

TrenchEnd
        jmp Footer

EventLo                         ; by pairsLeft, 0 to 11, which is pair 11 down to pair 0.
        .byte <EvRow, <LineB, <LineB, <LineB, <LineB, <EvWalls  ; Pair 2 never comes here
        .byte <EvRow, <LineB, <EvThing, <LineB, <EvArm, <EvWalls
BandPageEnd

        IF (PairW / 256) != ((BandPageEnd - 1) / 256)
            ECHO "the Band kernel's lines and events cross a page"
            ERR
        ENDIF

; ---- the way in: lines 40 to 50 -----------------------------------------
        SUBROUTINE
BandKernel                      ; line 40: black. The playfield's colour is 0
        ldx #10
.margin
        sta WSYNC
        dex
        bne .margin
        sta HMOVE               ; 3   line 50: the top row's walls, one line early,
        lda pfCol               ;     so that the first pair's line A is not black
        sta COLUPF              ; 9
        ldy #PAIRS
        lda pairsLeft
        cmp #9
        beq .repos
        jmp PairW
.repos
        lda bandPos             ; the trench starts on band 0's reposition pair
        sta HMP1
        and #$0F
        tax
        jmp ReposW

; ---- line 219: everything off, then the strip -------------------------
Footer
        sta WSYNC
        sta HMOVE               ; 3   the bar stays even to the last line
        lda #0
        sta COLUPF              ; 8
        sta GRP0
        sta GRP1
        sta GRP0                ; and player 1's delayed copy, which Text48 will show
        sta PF0
        sta PF1
        sta PF2
        sta CTRLPF
        sta WSYNC
        bit $80                 ; 3
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  lines 220-231
        jmp KernelDone          ; early in line 232: overscan starts there
BandEnd
