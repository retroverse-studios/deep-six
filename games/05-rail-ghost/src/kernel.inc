; kernel.inc: Rail Ghost's lane kernel. Three lanes of 56 lines, 46 to 213,
; then the rock under them and the strip's set-up, 214 to 219.
;
; A lane is a band of 28 pairs of lines. Y counts its pairs down:
;
;   27          the reposition pair. Line A strobes RESP1 for this lane's
;               object. Line B loads the lane: its mask, the object's copies,
;               colour and picture, and the cart's first row
;   26 to 23    rock
;   22 to 6     the tunnel. The cart's wheels ride on 6
;   5           the rail
;   4           the sleepers
;   3 to 0      rock
;
; So the rock between two lanes is 9 pairs, 18 lines, with the reposition
; pair in its middle, and the place where one lane's light gives way to the
; next is inside the rock.
;
; The playfield is reflected, with PF0 always 0, so rock, rail and sleepers
; run from x 16 to 143 and both edges are black. PF1 and PF2 take the same
; byte, from RowPF. COLUBK is always black.
;
; Every line strobes HMOVE at cycle 3, which blanks pixels 0 to 7. They are
; black anyway.
;
; Line A of every pair writes the playfield's colour, the object's row
; (GRP1), and the playfield, all before pixel 16, and reads the cart's row
; and colour for line B. Line B writes the cart's row and colour and works
; out the next pair's playfield colour, which it leaves in X:
;
;   colour = RowCol,y, or the rock's colour where that is 0, AND the mask
;
; Light is a mask: every colour written in a lane, the playfield's and the
; object's, is ANDed with the lane's mask first, loaded in its reposition
; pair. The cart and the ghost are not masked.
;
; The cart is player 0 at a fixed x. Its row is `lda (gptr),y`, its colour
; `lda (cptr),y`. gptr and cptr are set for each lane in vertical blank:
; to the cart's picture, offset by how far it is from the lane, if any of it
; is in the lane; on a ghost frame, to the cart's picture at the riding
; height in its colour of pale blue, in the ghost's lane if the cart is not
; in it; and to a blank picture otherwise. The cart's row for pair Y shows
; on line B of the pair and line A of the next one.
;
; The object is player 1. Its row for pair Y shows on both lines of the pair.
;
; Entered on line 45 with X = lane 0's RESP count, HMP1 set, lane = 0,
; lmask, gptr and cptr those of lane 0, the playfield showing rock in lane
; 0's light, and GRP0 and GRP1 clear.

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
        ldx klane               ; 24
        sta HMCLR               ; 27  24 cycles after HMOVE
        lda laneK,x             ; 31  kind << 3 | NUSIZ
        sta NUSIZ1              ; 34
        lsr                     ; 36
        lsr                     ; 38
        lsr                     ; 40
        tay                     ; 42
        lda KindCol,y           ; 46
        and lmask               ; 49
        sta COLUP1              ; 52
        lda KindPic,y           ; 56
        sta p1ptr               ; 59
        lda rockCol             ; 62  pair 26 is rock
        and lmask               ; 65
        tax                     ; 67
        ldy #26                 ; 69

LaneA
        sta WSYNC               ; by 72
        sta HMOVE               ; 3
        stx COLUPF              ; 6
        lda (p1ptr),y           ; 11
        sta GRP1                ; 14
        lda RowPF,y             ; 18
        sta PF1                 ; 21
        sta PF2                 ; 24
        lda (gptr),y            ; 29
        sta g0                  ; 32
        lda (cptr),y            ; 37
        sta c0                  ; 40
        sta WSYNC               ; line B
        sta HMOVE               ; 3
        lda g0                  ; 6
        sta GRP0                ; 9
        lda c0                  ; 12
        sta COLUP0              ; 15
        dey                     ; 17
        bmi .next               ; 19
        lda RowCol,y            ; 23
        bne .mask               ; 25
        lda rockCol             ; 28
.mask
        and lmask               ; 31
        tax                     ; 33
        cpy #4                  ; 35
        bne LaneA               ; 38  the sleepers have lines of their own
        jmp SleeperA

; The lane is done, on its last line. Its last object row was 0, so player
; 1 can be made ready for the next lane here.
.next
        ldx klane               ; 23
        inx                     ; 25
        cpx #LANES              ; 27
        beq .done               ; 29
        stx klane               ; 32
        lda gLo,x               ; 36
        sta gptr                ; 39
        lda cLo,x               ; 43
        sta cptr                ; 46
        lda mask,x              ; 50
        sta lmask               ; 53
        lda pos,x               ; 57  fine shift << 4 | count
        sta HMP1                ; 60
        and #$0F                ; 62
        tax                     ; 64
        jmp ReposA              ; 67
.done
        jmp Footer              ; 33

; The sleepers' pair, Y = 4. The playfield is reflected, so a pattern that
; moves would run the other way on the right half. Each line writes the
; right half again, so the left half's pattern carries on across it: PF2
; between its two halves, at cycle 48, as Undercut's kernel does, and PF1
; at 54. Four sleepers' phases, picked by the distance in vertical blank,
; need two bytes: the left half is sleepA, sleepB and the right sleepA,
; sleepB again, each reflected. So the sleepers run with the track.
SleeperA
        sta WSYNC
        sta HMOVE               ; 3
        stx COLUPF              ; 6
        lda (p1ptr),y           ; 11
        sta GRP1                ; 14
        lda sleepA              ; 17
        sta PF1                 ; 20
        lda sleepB              ; 23
        sta PF2                 ; 26
        lda (gptr),y            ; 31
        sta g0                  ; 34
        lda (cptr),y            ; 39
        sta c0                  ; 42
        lda sleepA              ; 45
        sta PF2                 ; 48  the right half
        lda sleepB              ; 51
        sta PF1                 ; 54
        sta WSYNC               ; line B
        sta HMOVE               ; 3
        lda g0                  ; 6
        sta GRP0                ; 9
        lda c0                  ; 12
        sta COLUP0              ; 15
        lda sleepA              ; 18
        sta PF1                 ; 21
        lda sleepB              ; 24
        sta PF2                 ; 27
        dey                     ; 29  pair 3 is rock
        lda rockCol             ; 32
        and lmask               ; 35
        tax                     ; 37
        lda sleepA              ; 40
        nop                     ; 42
        bit $80                 ; 45
        sta PF2                 ; 48  the right half
        lda sleepB              ; 51
        sta PF1                 ; 54
        jmp LaneA               ; 57
LanesEnd
