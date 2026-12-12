; kernel.inc: Rail Ghost's band kernel (decisions 71 and 72). The first
; reposition pair, lines 90 and 91, in the rock; the roof's teeth, 92 to
; 103; then the band's 27 pairs of lines, 104 to 157. Y counts its pairs
; down:
;
;   26 to 7     the tunnel. Player 1 is the thing in the air
;   6           the second reposition pair: player 1 becomes the pit. The
;               cart's wheels ride on 6
;   5           the rail
;   4           the sleepers
;   3 to 0      rock
;
; The playfield is reflected, with PF0 always 0, so rock, rail and sleepers
; run from x 16 to 143 and both edges are black. COLUBK is always black.
;
; The first reposition pair. Line A strobes RESP1 for the thing in the air.
; Line B loads its copies, colour and pointer, the cart's first row, and
; the thing's top row, which stays on player 1 down the teeth, so that a
; dip in the roof hangs from the rock.
;
; The teeth: three rows of four lines, each line's four playfield bytes
; written by PFBody (footer.inc), with no HMOVE.
;
; In the band every line strobes HMOVE at cycle 3, which blanks pixels 0 to
; 7. They are black anyway.
;
; Line A of every pair writes the playfield's colour, player 1's row
; (GRP1), and the playfield, all before pixel 16, and reads the cart's row
; and colour for line B. Line B writes the cart's row and colour and works
; out the next pair's playfield colour, which it leaves in X:
;
;   colour = RowCol,y, or the rock's colour where that is 0, AND the mask
;
; Light is a mask: every colour written in the band, the playfield's and
; a bat's, is ANDed with the track's mask first, loaded in vertical blank.
; Fuel shines, and a dip is rock: neither is masked. The cart is not
; masked. The rail, the sleepers and the rock are ANDed with the lamp's lit
; columns as well.
;
; The beam: on line B of each tunnel row from 26 to 8, a row of the lamp's
; cone in the beam's colour, from the row's start (BeamRows, read like the
; cart's picture) to the end of the lamp's light.
;
; The cart is player 0. Its row is `lda (gptr),y`, its colour `lda
; (cptr),y`, set in vertical blank to its picture offset by its height. Its
; row for pair Y shows on line B of the pair and line A of the next one.
;
; Player 1 is read at its own pointer. Its row for pair Y shows on both
; lines of the pair. Every picture in the air is blank on 7, so player 1 is
; off when pair 6 moves it. Pair 6 also reads the collision latches for the
; thing in the air and clears them: the footer's reading is the pit's.
;
; Entered on line 89 with X = the thing's RESP count, HMP1 set, lmask,
; gptr, cptr and bptr set, the playfield solid, and GRP0 and GRP1 clear.

CT_REFLECT      = %00000001

        SUBROUTINE
LaneKernel
ReposA
        sta WSYNC
        sta HMOVE               ; 3   the object is blank: its last row was 0
        bit klane               ; 6
.wait
        dex
        bpl .wait               ; 5 cycles a turn, less 1
.waitEnd
        IF (.wait / 256) != (.waitEnd / 256)
            ECHO "the reposition's wait crosses a page"
            ERR
        ENDIF
        sta RESP1               ; 13 + 5 * count, up to 73
        sta WSYNC
        sta HMOVE               ; 3   and this one moves it into place
        ldy #27                 ; 5
        lda (cptr),y            ; 10
        sta COLUP0              ; 13
        lda (gptr),y            ; 18
        sta GRP0                ; 21
        lda laneK               ; 24  kind << 3 | NUSIZ
        sta HMCLR               ; 27  24 cycles after HMOVE
        sta NUSIZ1              ; 30
        lsr                     ; 32
        lsr                     ; 34
        lsr                     ; 36
        tay                     ; 38
        lda lmask               ; 41
        ora KindGlow,y          ; 45  fuel shines, and a dip is rock: not masked
        and KindCol,y           ; 49
        sta COLUP1              ; 52
        ldx #2                  ; 54  the teeth's top row
        lda.w objPtr            ; 58  its picture, or a bat's flap at its height
        sta p1ptr               ; 61
        ldy #26                 ; 63  its top row, on from pixel 145, where nothing
        lda (p1ptr),y           ; 68  is shown: a dip's, down the teeth
        sta GRP1                ; 71
        ldy #TOOTH_LINES        ; 73
.tooth
        sta WSYNC               ; 76  lines 92 to 103: the roof's teeth
        jsr PFBody              ; 6   to 61
        dey                     ; 63
        bne .tooth              ; 66
        ldy #TOOTH_LINES        ; 67
        dex                     ; 69
        bpl .tooth              ; 72
.toothEnd
        IF (.tooth / 256) != (.toothEnd / 256)
            ECHO "the teeth's loop crosses a page"
            ERR
        ENDIF
        ldy #26                 ; 73  the tunnel's first row clears the playfield
                                ;     before it shows: its colour is never seen
LaneA
        sta WSYNC               ; by 76
        sta HMOVE               ; 3
        stx COLUPF              ; 6
        lda (p1ptr),y           ; 11
        sta GRP1                ; 14
        lda RowPF,y             ; 18  $00 tunnel or seam, $FF rock or rail
        beq .tunnelA            ; 20  (solid falls through)
        lda litL1               ; 23
        sta PF1                 ; 26  left half, by 28
        lda litL2               ; 29
        sta PF2                 ; 32  left half, by 33
        lda (gptr),y            ; 37
        sta g0                  ; 40
        nop                     ; 42
        lda litR2               ; 45
        sta PF2                 ; 48  right half, at 48
        lda litR1               ; 51
        sta PF1                 ; 54  right half, at 54
        lda (cptr),y            ; 59
        sta c0                  ; 62
        sta WSYNC               ; line B (solid pair: Y is 5, or 3 to 1)
        sta HMOVE               ; 3
        lda g0                  ; 6
        sta GRP0                ; 9
        lda c0                  ; 12
        sta COLUP0              ; 15
        lda litL1               ; 18
        sta PF1                 ; 21
        lda litL2               ; 24
        sta PF2                 ; 27
        dey                     ; 29
        ldx RowCol,y            ; 33
.colBranch
        bne .hasCol             ; 35 / 36
        ldx rockCol             ; 38
        jmp .colOk              ; 41
.hasCol
        nop                     ; 38
        bit $80                 ; 41
.colOk
        IF (.colBranch / 256) != (.colOk / 256)
            ECHO "LaneB colour branch crosses a page"
            ERR
        ENDIF
        lda.w litR2             ; 45  4-cycle absolute load to hit cycle 48
        sta PF2                 ; 48  right half, at 48
        lda litR1               ; 51
        sta PF1                 ; 54  right half, at 54
        txa                     ; 56
        and lmask               ; 59
        tax                     ; 61
        cpy #4                  ; 63
        bne LaneA               ; 66  the sleepers have lines of their own
        jmp SleeperA            ; 68  X already holds COL_SLEEPER & lmask

.tunnelA                        ; 21  tunnel (26 to 7) or seam (0): PF1 and PF2 clear
        sta PF1                 ; 24
        sta PF2                 ; 27
        lda (gptr),y            ; 32
        sta g0                  ; 35
        lda (cptr),y            ; 40
        sta c0                  ; 43
        cpy #8                  ; 45  the lamp's beam, on tunnel rows 26 to 8: this
        bcc .plainB             ; 47  row starts at the cart's front plus the row's
        lda (bptr),y            ; 52  step, from BeamRows at the cart's height: 255
        clc                     ; 54  less the step, or 0 for no beam on this row
        adc beamS               ; 57  and 33 less the front
        bcc .plainB             ; 59  past column 32, or no beam
        tax                     ; 61  X = 32 less the row's first column
        sty tmp                 ; 64  Y is free for a line
        sta WSYNC               ; line B of a beam row
        sta HMOVE               ; 3
        lda g0                  ; 6
        sta GRP0                ; 9
        lda c0                  ; 12
        sta COLUP0              ; 15
        lda beamC               ; 18
        sta COLUPF              ; 21
        lda BeamL2,x            ; 25  PF1 left stays clear: the beam starts in
        and litL2               ; 28  front of the lamp, at column 9 or later,
        sta PF2                 ; 31  left half, by 33. And it ends with the light
        lda BeamR2,x            ; 35
        and.w litR2             ; 39
        ldy BeamR1,x            ; 43
        nop                     ; 45
        sta PF2                 ; 48  right half, at 48
        tya                     ; 50
        and litR1               ; 53
        sta PF1                 ; 56  right half, at 54 to 57
        ldy tmp                 ; 59
        dey                     ; 61  a beam row is 8 or more: tunnel next, its
        jmp LaneA               ; 64  colour never seen
.plainB
        sta WSYNC               ; line B (PF already clear)
        sta HMOVE               ; 3
        lda g0                  ; 6
        sta GRP0                ; 9
        lda c0                  ; 12
        sta COLUP0              ; 15
        dey                     ; 17
        bmi .next               ; 19  pair 0 done -> .next at 20
        cpy #6                  ; 21
        beq Repos2              ; 23  pair 7 done: the second reposition pair
        lda RowCol,y            ; 27
        bne .mask               ; 29
        lda rockCol             ; 32
.mask
        and lmask               ; 35
        tax                     ; 37
        jmp LaneA               ; 40

; The band is done, on its last line (pair 0, seam: PF1 and PF2 are 0).
.next
        jmp Footer              ; 23

; Pair 6: player 1, blank since pair 7, becomes the pit. Line A strobes
; RESP1 at the pit's count. Line B moves it into place, draws the cart's
; wheels, reads the latches for the thing in the air and clears them, and
; loads the pit: four times as wide, black, its own pointer.
        SUBROUTINE
Repos2                          ; 24
        lda pos2                ; 27
        sta HMP1                ; 30
        sta WSYNC               ; line A of pair 6
        sta HMOVE               ; 3
        ldx cnt2                ; 6
.wait
        dex
        bpl .wait               ; 5 cycles a turn, less 1
.waitEnd
        IF (.wait / 256) != (.waitEnd / 256)
            ECHO "the second reposition's wait crosses a page"
            ERR
        ENDIF
        sta RESP1               ; 13 + 5 * count, up to 73
        sta WSYNC               ; line B
        sta HMOVE               ; 3
        ldy #6                  ; 5
        lda (gptr),y            ; 10
        sta GRP0                ; 13
        lda (cptr),y            ; 18
        sta COLUP0              ; 21
        lda CXPPMM              ; 24  what the cart touched in the air
        sta HMCLR               ; 27  24 cycles after HMOVE
        ldx ghostOn             ; 30  but not on a ghost frame: the last cart
        bne .ghost              ; 32  frame's stands
        sta hitU                ; 35
.ghost
        sta CXCLR               ; 38  the footer's reading is the pit's
        lda #7                  ; 40
        sta NUSIZ1              ; 43
        lda #0                  ; 45
        sta COLUP1              ; 48
        lda pitPtr              ; 51
        sta p1ptr               ; 54
        lda #COL_RAIL           ; 56
        and lmask               ; 59
        tax                     ; 61
        dey                     ; 63  pair 5: the rail
        jmp LaneA               ; 66

        SUBROUTINE
; The sleepers' pair, Y = 4. Each half is ANDed with the lamp's lit mask,
; and the right half is rewritten at cycles 48 and 57 so the pattern carries
; on across the reflected playfield and stops at the lamp's reach.
SleeperA
        sta WSYNC
        sta HMOVE               ; 3
        stx COLUPF              ; 6
        lda (p1ptr),y           ; 11
        sta GRP1                ; 14
        lda sleepA              ; 17
        and litL1               ; 20
        sta PF1                 ; 23  left half, by 28
        lda sleepB              ; 26
        and litL2               ; 29
        sta PF2                 ; 32  left half, by 33
        bit $80                 ; 35
        nop                     ; 37
        nop                     ; 39
        lda sleepA              ; 42
        and litR2               ; 45
        sta PF2                 ; 48  right half, at 48
        lda sleepB              ; 51
        and litR1               ; 54
        sta PF1                 ; 57  right half, before x 112 (cycle 60)
        lda (gptr),y            ; 62
        sta g0                  ; 65
        lda (cptr),y            ; 70
        sta c0                  ; 73
        sta WSYNC               ; line B
        sta HMOVE               ; 3
        lda g0                  ; 6
        sta GRP0                ; 9
        lda c0                  ; 12
        sta COLUP0              ; 15
        lda sleepA              ; 18
        and litL1               ; 21
        sta PF1                 ; 24
        lda sleepB              ; 27
        and litL2               ; 30
        sta PF2                 ; 33
        dey                     ; 35  pair 3 is rock
        nop                     ; 37
        nop                     ; 39
        lda sleepA              ; 42
        and litR2               ; 45
        sta PF2                 ; 48  right half, at 48
        lda sleepB              ; 51
        and litR1               ; 54
        sta PF1                 ; 57  right half, before x 112
        lda rockCol             ; 60
        and lmask               ; 63
        tax                     ; 65
        jmp LaneA               ; 68
LanesEnd
