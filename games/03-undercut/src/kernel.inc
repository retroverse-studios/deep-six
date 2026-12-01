; kernel.inc: the Grid kernel. Undercut's shaft, 177 lines from line 40.
;
; A one-line kernel with a reflected playfield whose two halves differ.
; PF0 is solid: the wall on each side. Each line writes PF1 and PF2 for
; the left half, then PF2 and PF1 again for the right half, which the
; reflection draws in that order. The right PF2 store must end on cycle 48
; exactly: the left half's PF2 is on screen until then and the right
; half's from then. The right PF1 may land from 40 to 59.
;
;   pixels    0-15  16-47  48-79  80-111  112-143  144-159
;   register  PF0   PF1    PF2    PF2     PF1      PF0
;   RAM       wall  dirtA  dirtB  dirtC   dirtD    wall
;   bits            7..0   0..7   7..0    0..7
;
; A row is 16 lines: 2 seam lines, black right across, then 14 body
; lines. Y counts the body lines 14 down to 1, and line 1 is blank in
; every shape, so both players are empty when a seam begins.
;
; Player 0 is the digger, placed once in vertical blank. Player 1 is the
; one thing a row can hold, placed again in every seam. It has vertical
; delay: its store late in a line shows when player 0's is made early in
; the next. So (gfx1),y is one row behind (gfx0),y: gfx1 points a byte
; before its shape.
;
; The picture scrolls by the line. `topY` is how many body lines of row 0
; show, 14 down to 1. The grid is always 176 lines:
;
;   row 0          its last topY body lines
;   rows 1 to 10   whole
;   row 11         its seam and its first 14 - topY body lines
;
; So the bottom row stops where Y reaches topY, and the top row is never
; cut inside its seam. Row 0's thing is placed in vertical blank. The
; bottom row has its own copy of the body line, BotBody, which compares Y
; with topY: one loop for both would need a byte of RAM for the end line
; and nine cycles in a seam that does not have them.
;
; Entered straight after VBLANK_END, at cycle 3 of line 40 with A = 0,
; with: CTRLPF reflect, PF0 $F0, VDELP1 on, both GRP clear, the HM
; registers clear, player 0 placed, player 1 placed for row 0, gfx0, gfx1
; and COLUP1 set for row 0. Leaves by `jmp KernelDone` early in
; line 232, after the status strip, with the stack untouched.
;
; Landing cycles are in the comments. tools/timing.py holds gate 5 to
; them. Everything but the footer sits in one page: a branch across a
; page would cost a cycle.

        SUBROUTINE
GridKernel                      ; line 40: black, the playfield colour is 0
        ldx #0                  ; row 0
        ldy topY
        iny
        lda (gfx1),y            ; the top row's first line, behind the delay
        sta GRP1
        dey
        cpy #1
        beq ToLast              ; only its blank last line shows

; ---- a body line -----------------------------------------------------
BodyW
        sta WSYNC
Body
        lda dirtA,x             ; 4
        sta PF1                 ; 7   left PF1: by 27
        lda Shade,y             ; 11
        sta COLUPF              ; 14  by 22
        lda (gfx0),y            ; 19
        sta GRP0                ; 22  by 27, and it lets player 1's through
        lda dirtB,x             ; 26
        sta PF2                 ; 29  left PF2: by 37
        lda (gfx1),y            ; 34  player 1, for the next line
        sta GRP1                ; 37
        lda dirtC,x             ; 41
        nop                     ; 43
        nop                     ; 45
        sta PF2                 ; 48  right PF2: 48 exactly
        lda dirtD,x             ; 52
        sta PF1                 ; 55  right PF1: 40 to 59
        dey                     ; 57
        cpy #1                  ; 59
        bne BodyW               ; 62, and WSYNC by 65
ToLast
        sta WSYNC               ; by 64

; ---- a row's last line, Y = 1: blank shapes, and the next row's place --
LastLine
        lda dirtA,x             ; 4
        sta PF1                 ; 7
        lda Shade+1             ; 11
        sta COLUPF              ; 14
        lda #0                  ; 16
        sta GRP0                ; 19  blank, and player 1's blank with it
        lda dirtB,x             ; 23
        sta PF2                 ; 26
        ldy dirtC,x             ; 30
        lda dirtD,x             ; 34
        inx                     ; 36  the next row
        nop                     ; 38
        nop                     ; 40
        nop                     ; 42
        bit topY                ; 45
        sty PF2                 ; 48  right PF2: 48 exactly
        sta PF1                 ; 51  right PF1: 40 to 59
        lda rowThing,x          ; 55
        and #$0F                ; 57  its column
        tay                     ; 59
        lda PosTab,y            ; 63  fine shift and count, kept in A
        sta WSYNC               ; by 66

; ---- seam line 1: black; player 1 to the next row's column -------------
Seam1
        sta HMP1                ; 3   the fine shift, for seam line 2's HMOVE
        and #$0F                ; 5
        tay                     ; 7
        lda #0                  ; 9
        sta COLUPF              ; 12  black: the walls go too
.wait
        dey
        bpl .wait               ; 5 cycles a turn, less 1
        sta RESP1               ; 19 + 5 * count
        sta WSYNC               ; by 67

; ---- seam line 2: the move; the next row's shapes and colour -----------
Seam2
        sta HMOVE               ; 3
        lda rowThing,x          ; 7
        lsr
        lsr
        lsr
        lsr                     ; 15  its kind
        tay                     ; 17
        lda ShapeLo,y           ; 21
        sta gfx1                ; 24
        lda ThingCol,y          ; 28
        sta COLUP1              ; 31
        lda #<Blank             ; 33
        cpx digRow              ; 36
        bne .noDigger           ; 39, or 38
        lda digPic              ; 41  his shape in this frame
.noDigger
        sta gfx0                ; 44, or 42
        ldy #15                 ; 46
        lda (gfx1),y            ; 51
        sta GRP1                ; 54  the row's first line, behind the delay
        dey                     ; 56
        cpx #11                 ; 58
        beq .bottom             ; 60
        jmp BodyW               ; 63, and WSYNC by 66
.bottom                         ; 61: the bottom row stops where Y is topY
        cpy topY                ; 64
        bne BotW                ; 67, and WSYNC by 70
        jmp Footer              ; 69: none of its body shows. WSYNC by 72

; ---- the bottom row's body line: the same, to topY ---------------------
BotW
        sta WSYNC
BotBody
        lda dirtA,x             ; 4
        sta PF1                 ; 7
        lda Shade,y             ; 11
        sta COLUPF              ; 14
        lda (gfx0),y            ; 19
        sta GRP0                ; 22
        lda dirtB,x             ; 26
        sta PF2                 ; 29
        lda (gfx1),y            ; 34
        sta GRP1                ; 37
        lda dirtC,x             ; 41
        nop                     ; 43
        nop                     ; 45
        sta PF2                 ; 48  right PF2: 48 exactly
        lda dirtD,x             ; 52
        sta PF1                 ; 55
        dey                     ; 57
        cpy topY                ; 60
        bne BotW                ; 63, and WSYNC by 66
        jmp Footer              ; 65, and WSYNC by 68
GridPageEnd

        IF (GridKernel / 256) != ((GridPageEnd - 1) / 256)
            ECHO "the Grid kernel crosses a page"
            ERR
        ENDIF

; ---- lines 217 to 219: everything off, then the strip -----------------
Footer
        sta WSYNC
        lda #0                  ; line 217
        sta COLUPF              ; 5
        sta COLUBK              ; 8   the flash, if there was one, ends with the shaft
        sta PF0                 ; 11
        sta PF1                 ; 14
        sta PF2                 ; 17
        sta GRP0                ; 20
        sta GRP1                ; 23
        sta GRP0                ; 26  and through the delay
        sta VDELP1              ; 29
        IFCONST SWEEP
        ldy #0                  ; no bar
        ELSE
        lda stam                ; the stamina bar's length, 0 to 15: it is drawn
        lsr                     ; from the middle out, in the reflected playfield
        lsr
        lsr
        lsr
        tay
        lda stam
        cmp #TIRED
        lda #COL_BAR
        bcs .barFresh
        lda #COL_TIRED
.barFresh
        ENDIF
        ldx BarL,y
        sta WSYNC               ; line 218
        sta COLUPF              ; 3
        stx PF1                 ; 6
        lda BarR,y              ; 11
        sta PF2                 ; 14
        sta WSYNC               ; line 219: the same again
        ldx #11                 ; 2
.barWait
        dex
        bne .barWait            ; 56
        lda #0                  ; 58
        sta PF2                 ; 61  after the right half's copy of it, by 76
        sta WSYNC
        sta PF1                 ; 3   line 220: in the blank before the strip
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  lines 220-231
        jmp KernelDone          ; early in line 232: overscan starts there
GridEnd
