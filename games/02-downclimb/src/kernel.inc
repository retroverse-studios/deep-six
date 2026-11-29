; kernel.inc: Downclimb's cave kernel. 176 lines, 41 to 216.
;
; The cave is five ledges and the four levels between them. A band is a
; ledge and the open space under it, 21 pairs of lines, and the fifth band
; is the floor's ledge alone. Y counts a band's pairs down:
;
;   20        the reposition pair. Line A has walls and nothing else, and
;             strobes RESP1 for this band's object. Line B is the ledge's
;             first line.
;   19 to 17  the ledge
;   16 to 0   open space. On the last two the next band is made ready.
;
; So a ledge shows on 7 lines and the open space on 35.
;
; Every line strobes HMOVE at cycle 3, which blanks pixels 0 to 7. The walls
; are pixels 8 to 15 and 144 to 151, and nothing is drawn right of 151, so
; the picture is the same on both sides.
;
; Line A writes GRP1 and line B writes GRP0. The object's row is the pair's
; two lines. The climber's row is line B and the next pair's line A: his
; boots end on a reposition pair's line A, the line above a ledge.
;
; The playfield
;   open space     reflected. PF1 and PF2 are 0. PF0 is the band's `info`
;                  byte for the left wall, written by cycle 25, and the same
;                  byte shifted left twice for the right wall, written after
;                  cycle 28. Bits 7 and 6 are the left wall and 5 and 4 the
;                  right: clear both of a pair for a doorway.
;   a ledge        repeated, and each half written as the beam reaches it:
;                  PF1 by 27 and PF2 by 37 for the left half, then PF0 in 29
;                  to 48, PF1 in 40 to 53 and PF2 in 51 to 64 for the right,
;                  then PF0 back to the wall after 54.
;
; The rope is the ball, in the playfield's colour, and is on or off for a
; whole band: bit 1 of `info`, written to ENABL on the ledge's lines.
;
; The climber is `lda (gptr),y / and (mptr),y`, as in Piton. Both pointers
; lose 21 at each band, so one table of 104 zeros, ten $FF and 87 zeros masks
; him at any height, and part of the way off the top or the bottom.
;
; Entered on line 40 with X = band 0's RESP count, HMP1 set, g0 the
; climber's row for pair 20, the ledge bytes those of ledge 0, band 0, and
; the playfield as open space leaves it.

CT_REFLECT      = %00010001     ; reflected; the ball 2 pixels wide
CT_REPEAT       = %00010000
WALL            = $C0           ; PF0: pixels 8 to 15

        SUBROUTINE
CaveKernel
ReposA
        sta WSYNC
        sta HMOVE               ; 3   it moves the old place: the object is blank
        lda #0                  ; 5
        sta.w GRP1              ; 9
.wait
        dex
        bpl .wait               ; 5 cycles a turn, less 1
.waitEnd
        IF (.wait / 256) != (.waitEnd / 256)
            ECHO "the reposition's wait crosses a page"
            ERR
        ENDIF
        sta RESP1               ; 16 + 5 * count
        sta WSYNC               ; line B: the ledge's first line
        sta HMOVE               ; 3   and this one moves it into place
        lda g0                  ; 6
        sta GRP0                ; 9
        lda #CT_REPEAT          ; 11
        sta CTRLPF              ; 14
        lda l1                  ; 17
        sta PF1                 ; 20
        lda l2                  ; 23
        sta PF2                 ; 26
        lda r0                  ; 29
        sta PF0                 ; 32
        sta HMCLR               ; 35  24 cycles after HMOVE
        lda r1                  ; 38
        sta PF1                 ; 41
        ldx band                ; 44
        ldy kind,x              ; 48
        lda r2                  ; 51
        sta PF2                 ; 54
        lda KindCol,y           ; 58
        sta COLUP1              ; 61
        lda #WALL               ; 63
        sta PF0                 ; 66
        ldy #19                 ; 68

LedgeA
        sta WSYNC               ; by 71
        sta HMOVE               ; 3
        lda (p1ptr),y           ; 8
        sta GRP1                ; 11
        lda l1                  ; 14
        sta PF1                 ; 17
        lda l2                  ; 20
        sta PF2                 ; 23
        lda r0                  ; 26
        nop                     ; 28
        sta PF0                 ; 31
        lda (gptr),y            ; 36  a cycle more where the climber is not, and the
        and (mptr),y            ; 41  pointer runs off its page
        sta g0                  ; 44
        lda r1                  ; 47
        sta PF1                 ; 50
        lda r2                  ; 53
        sta PF2                 ; 56
        lda #WALL               ; 58
        sta PF0                 ; 61
        sta WSYNC               ; line B
        sta HMOVE               ; 3
        lda g0                  ; 6
        sta GRP0                ; 9
        lda l1                  ; 12
        sta PF1                 ; 15
        lda l2                  ; 18
        sta PF2                 ; 21
        lda r0                  ; 24
        nop                     ; 26
        nop                     ; 28
        sta PF0                 ; 31
        lda r1                  ; 34
        bit band                ; 37
        sta PF1                 ; 40
        lda r2                  ; 43
        dey                     ; 45
        bit band                ; 48
        sta PF2                 ; 51
        lda #WALL               ; 53
        sta PF0                 ; 56
        lda info,x              ; 60  the rope, for this band
        sta ENABL               ; 63
        cpy #16                 ; 65
        bne LedgeA              ; 68, or 67

; The first open pair, Y = 16: the playfield goes back to walls. After the
; floor's ledge this is line 217 instead, and the cave is done.
        sta WSYNC               ; by 70
        sta HMOVE               ; 3
        cpx #BANDS              ; 5
        beq ToFooter            ; 7
        lda info,x              ; 11
        sta PF0                 ; 14
        lda (p1ptr),y           ; 19
        sta GRP1                ; 22
        lda #0                  ; 24
        sta PF1                 ; 27
        sta PF2                 ; 30
        lda #CT_REFLECT         ; 32
        sta CTRLPF              ; 35
        lda info,x              ; 39
        asl                     ; 41
        asl                     ; 43
        sta PF0                 ; 46
        lda (gptr),y            ; 51
        and (mptr),y            ; 56
        sta g0                  ; 59
        jmp OpenB               ; 62
ToFooter
        jmp Footer              ; 11

OpenA
        sta WSYNC
        sta HMOVE               ; 3
        lda (p1ptr),y           ; 8
        sta GRP1                ; 11
        lda info,x              ; 15
        sta PF0                 ; 18
        lda (gptr),y            ; 23
        and (mptr),y            ; 28
        sta g0                  ; 31
        lda info,x              ; 35
        asl                     ; 37
        asl                     ; 39
        sta PF0                 ; 42
OpenB
        sta WSYNC
        sta HMOVE               ; 3
        lda g0                  ; 6
        sta GRP0                ; 9
        lda info,x              ; 13
        sta PF0                 ; 16
        lda info,x              ; 20
        asl                     ; 22
        asl                     ; 24
        nop                     ; 26
        sta PF0                 ; 29
        dey                     ; 31
        cpy #1                  ; 33
        bne OpenA               ; 36

; Pair 1: the next ledge's five bytes. X is still this band.
        sta WSYNC
        sta HMOVE               ; 3
        lda (p1ptr),y           ; 8
        sta GRP1                ; 11
        lda info,x              ; 15
        sta PF0                 ; 18
        lda (gptr),y            ; 23
        and (mptr),y            ; 28
        sta g0                  ; 31
        lda info,x              ; 35
        asl                     ; 37
        asl                     ; 39
        sta PF0                 ; 42
        lda ledge+1,x           ; 46
        and #7                  ; 48
        tay                     ; 50
        lda LedL1,y             ; 54
        sta l1                  ; 57
        lda LedL2,y             ; 61
        sta l2                  ; 64
        sta WSYNC               ; line B, by 68
        sta HMOVE               ; 3
        lda g0                  ; 6
        sta GRP0                ; 9
        lda info,x              ; 13
        sta PF0                 ; 16
        lda info,x              ; 20
        asl                     ; 22
        asl                     ; 24
        nop                     ; 26
        sta PF0                 ; 29
        lda ledge+1,x           ; 33
        lsr                     ; 35
        lsr                     ; 37
        lsr                     ; 39
        tay                     ; 41
        lda LedR0,y             ; 45
        sta r0                  ; 48
        lda LedR1,y             ; 52
        sta r1                  ; 55
        lda LedR2,y             ; 59
        sta r2                  ; 62
        ldy #0                  ; 64

; Pair 0: the next band's pointers, its place, and the climber's row for
; its pair 20.
        sta WSYNC               ; by 67
        sta HMOVE               ; 3
        lda (p1ptr),y           ; 8
        sta GRP1                ; 11
        lda info,x              ; 15
        sta PF0                 ; 18
        lda (gptr),y            ; 23
        and (mptr),y            ; 28
        sta g0                  ; 31
        lda info,x              ; 35
        asl                     ; 37
        asl                     ; 39
        sta PF0                 ; 42
        lda gptr                ; 45
        sec                     ; 47
        sbc #21                 ; 49
        sta gptr                ; 52
        lda mptr                ; 55
        sec                     ; 57
        sbc #21                 ; 59
        sta mptr                ; 62
        lda p1lo+1,x            ; 66
        sta p1ptr               ; 69
        sta WSYNC               ; line B, by 73
        sta HMOVE               ; 3
        lda g0                  ; 6
        sta GRP0                ; 9
        lda info,x              ; 13
        sta PF0                 ; 16
        ldy #20                 ; 18
        lda (gptr),y            ; 23
        and (mptr),y            ; 28
        sta g0                  ; 31
        lda #WALL               ; 33  both walls on this one line, doorway or not: the
        sta PF0                 ; 36  line after it has no time to put the left one back
        inc band                ; 41
        lda pos+1,x             ; 45
        sta HMP1                ; 48
        and #$0F                ; 50
        tax                     ; 52
        jmp ReposA              ; 55

; ---- lines 217 to 219: everything off, the strip's six pointers ----------
Footer                          ; line 217, cycle 11
        lda #0                  ; 13
        sta GRP0                ; 16  the climber and the rope first: they can be
        sta ENABL               ; 19  anywhere across
        sta PF0                 ; 22
        sta PF1                 ; 25
        sta PF2                 ; 28
        sta GRP1
        sta GRP0                ; and player 1's delayed copy, which Text48 will show
        sta CTRLPF
        lda CXPPMM              ; what the climber touched: bit 7 rock, bit 6 the
        and #$80                ; rope, bit 5 a level's object
        lsr
        lsr
        sta hit
        lda CXP0FB
        and #$C0
        ora hit
        sta hit
        sta WSYNC               ; line 218: the low bytes of Text48's six pointers,
        IFCONST SWEEP           ; now that the cave has no more use for them
        ldy digs
        lda GlyphLo,y
        sta T48Ptr
        ldy digs+1
        lda GlyphLo,y
        sta T48Ptr+2
        ldy digs+2
        lda GlyphLo,y
        sta T48Ptr+4
        ldy digs+3
        lda GlyphLo,y
        sta T48Ptr+6
        ldy digs+4
        lda GlyphLo,y
        sta T48Ptr+8
        ldy digs+5
        lda GlyphLo,y
        sta T48Ptr+10           ; 60
        sta WSYNC               ; line 219
        ELSE
        bit gState
        bmi .over
        ldy #0                  ; the level, two digits; the ropes; the lives
        lda top
        clc
        adc lvl
        cmp #10
        bcc .units
        sbc #10
        iny
.units
        tax
        lda GlyphLo,y
        sta T48Ptr
        lda GlyphLo,x
        sta T48Ptr+2
        lda #<(Font+50)         ; a blank,
        sta T48Ptr+8
        bit flags               ; or a pip while he has the shovel
        bpl .none
        lda #<(Font+55)
.none
        sta T48Ptr+4            ; 55 at the most: level 10 or more, with the shovel
        sta WSYNC               ; line 219
        ldy ropes
        lda GlyphLo,y
        sta T48Ptr+6
        ldy lives
        lda GlyphLo,y
        sta T48Ptr+10
        ENDIF
.strip
        sta WSYNC               ; line 220
        bit $80                 ; 3
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  lines 220-231
        jmp KernelDone          ; early in line 232: overscan starts there
        IFNCONST SWEEP
.over                           ; once a game is over: the clock, minutes and seconds,
        lda #<(Font+50)         ; and the mark. Two lines' work
        sta T48Ptr+8
        lda clockM
        ldx #0
        jsr .two
        sta WSYNC               ; line 219, by 73
        lda clockS
        ldx #4
        jsr .two
        ldy mark
        lda GlyphLo,y
        sta T48Ptr+10
        jmp .strip
.two                            ; A = two BCD digits, as the characters at X and X + 2
        pha
        lsr
        lsr
        lsr
        lsr
        tay
        lda GlyphLo,y
        sta T48Ptr,x
        pla
        and #$0F
        tay
        lda GlyphLo,y
        sta T48Ptr+2,x
        rts
        ENDIF
CaveEnd
