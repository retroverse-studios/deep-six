; kernel2.inc: the Band kernel's way in, with the oxygen gauge, its
; reposition pair, and its way out to the status strip. See kernel.inc. Starts a page, so that the gauge's
; timed loop cannot cross one.

; ---- the way in: lines 40 to 50 -----------------------------------------
        SUBROUTINE
BandKernel                      ; line 40: black. The playfield registers are clear
        sta CXCLR               ; this frame's collisions start from nothing
        lda gaugeCol
        sta COLUPF
        ldx #GAUGE_LINES

; The oxygen gauge, lines 41 to 45: a bar from x = 16, 4 pixels for every
; 2 units, 128 pixels when the tank is full. The playfield is in repeat
; mode here, and its two halves differ: each line writes the left half's
; PF1 and PF2, then the right half's PF0, PF1 and PF2 as the beam reaches
; them, then clears PF0 for the next line's left edge.
.gauge
        sta WSYNC
        lda gaugeA              ; 3
        sta PF1                 ; 6   left PF1: by 27
        lda gaugeB              ; 9
        sta PF2                 ; 12  left PF2: by 37
        lda gaugeC              ; 15
        nop
        nop
        nop
        nop                     ; 23
        bit gaugeC              ; 26
        sta PF0                 ; 29  right PF0: 29 to 48
        lda gaugeD              ; 32
        nop                     ; 34
        bit gaugeC              ; 37
        sta PF1                 ; 40  right PF1: 40 to 53
        lda gaugeE              ; 43
        nop                     ; 45
        bit gaugeC              ; 48
        sta PF2                 ; 51  right PF2: 51 to 64
        lda #0                  ; 53
        sta PF0                 ; 56  clear before the next line's left edge, after 54
        dex                     ; 58
        bne .gauge              ; 61, and WSYNC by 64
GaugeEnd
        IF (.gauge / 256) != ((GaugeEnd - 1) / 256)
            ECHO "the gauge's loop crosses a page"
            ERR
        ENDIF

; Lines 46 to 49, black: the trench's playfield and the first pair's state.
; The gauge's five bytes are the kernel's own, used here before they are set.
        sta WSYNC               ; line 46
        sta PF1                 ; 3   A is 0
        sta PF2                 ; 6
        sta COLUPF              ; 9
        sta g0                  ; no submarine on the top pair
        sta bandIdx
        lda #1
        sta CTRLPF              ; reflected from here down
        lda pf0                 ; the top row, in black until line 50
        sta PF0
        lda pf1
        sta PF1
        lda pf2
        sta PF2
        lda #11
        sec
        sbc scroll
        sta pairsLeft
        ldy #PAIRS
        lda (gfx1),y
        sta g1                  ; the first pair's picture of band 0's thing, or a blank row
        sta WSYNC               ; line 47
        sta WSYNC               ; line 48
        sta WSYNC               ; line 49
        sta WSYNC
        sta HMOVE               ; 3   line 50: the top row's walls, one line early,
        lda pfCol               ;     so that the first pair's line A is not black
        sta COLUPF              ; 9
        lda pairsLeft
        cmp #9
        beq .repos
        jmp PairW
.repos
        nop                     ; the trench starts on band 0's reposition pair.
        nop                     ; Its fine shift waits 24 cycles after HMOVE
        lda bandPos
        sta HMP1                ; 27
        and #$0F
        tax
        jmp ReposW

        SUBROUTINE
; ---- the reposition pair ---------------------------------------------
ReposW
        sta WSYNC               ; by 68
        sta HMOVE               ; 3   it moves the old place: the thing is blank
        lda g0
        sta GRP0                ; 9
.wait
        dex
        bpl .wait               ; 5 cycles a turn, less 1
.waitEnd
        IF (.wait / 256) != (.waitEnd / 256)
            ECHO "the reposition's wait crosses a page"
            ERR
        ENDIF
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
        beq .end                ; 34
        lda SubRow,y            ; 38
        sta g0                  ; 41
        lda #0                  ; 43
        sta g1                  ; 46  nothing shows on pair 3
        dec pairsLeft           ; 51
        jmp PairW               ; 54
.end
        jmp Footer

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
        lda CXPPMM              ; what the submarine touched in the trench, before
        asl                     ; the strip puts the players side by side:
        lda CXP0FB              ; bit 7 the band's thing, bit 6 the wall
        ror
        and #$C0
        sta hit
        sta WSYNC
        bit $80                 ; 3
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  lines 220-231
        jmp KernelDone          ; early in line 232: overscan starts there
BandEnd
