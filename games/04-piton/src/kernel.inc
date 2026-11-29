; kernel.inc: the Cave kernel, first half: line 40, the roof and the cave.
; The second half, kernel2.inc, is the floor, the pit, line 219 and the
; strip. Each half starts a page, so that no loop branches across one.
;
; The whole kernel covers lines 40 to 231:
;
;   line 40          setup, black
;   lines 41-218     89 pairs of lines: roof 16, cave 60, floor 8, pit 5
;   line 219         cleanup, black
;   lines 220-231    the status strip (Text48), called from here
;
; Every line strobes HMOVE at cycle 3, so the left 8 pixels are black all
; the way down, an even bar with no comb. A pair is line A then line B.
;
; Y is the pair's index counted up from the bottom: 88 at the top pair,
; 0 at the last. Zones, by Y:
;   roof   88-73   playfield from 12 bytes of RAM, four rows of 4 pairs
;   cave   72-13   no playfield. Background colour in bands of 8 pairs
;   floor  12-5    playfield from 3 bytes of RAM
;   pit     4-0    solid playfield in a colour from RAM
;
; Objects, and when they change:
;   P0, the climber   VDELP0 on. Looked up in line B for the next pair and
;                     shown from that pair's line B, when GRP1 is written.
;   P1, creature      cave only. Looked up at the end of line A, stored at
;                     the start of line B. Written as 0 elsewhere.
;   ball, the rope    VDELBL on, so ENABL also shows from line B. HMBL is
;                     written in line A, moves the ball at line B's HMOVE,
;                     and HMCLR in line B stops the next HMOVE moving it again.
;   M0, M1            enabled for one pair by the stack trick: the stack
;                     pointer sits at ENAM1, and `cpy; php` writes the Z flag
;                     to ENAM1 and ENAM0 at the start of line B.
; So every object changes at the start of line B. The playfield changes
; at the start of line A.
;
; Landing cycles are in the comments. Gate 5 checks them against
; tools/timing.py. HMOVE blanks pixels 0 to 7, so the first visible pixel
; is pixel 8, at cycle 25.3: COLUPF, PF0, GRP1, ENAM0, ENAM1 and COLUBK
; land by 25, PF1 by 28, PF2 by 33. HMBL and HMCLR land at 27 or later,
; 24 cycles after HMOVE.
;
; It is entered and left by jmp, not jsr: it moves the stack pointer, so a
; return address would be lost. It jumps back to KernelDone.
;
; Needs, on entry (set in vertical blank): SP free to be moved, VDELP0 and
; VDELBL on, GRP0 and ENABL already written for Y = 88, COLUBK 0, PF0-2 0,
; HM registers clear, `bg` set for Y = 72, and A = 0 straight after
; VBLANK_END.

ROPE_COL        = $3C           ; orange-brown
FLOOR_COL       = $F4
FLOOR_BG        = $00
PIT_BG          = $00

        MAC ROPE_STEP           ; 19 or 21 cycles: HMBL for this pair
        lda ropeAcc
        clc
        adc ropeFrac
        sta ropeAcc
        lda ropeHmA
        bcc .rs
        lda ropeHmB
.rs
        sta HMBL
        ENDM

        MAC ROPE_ENABLE         ; 17 cycles: ENABL for pair Y
        tya
        sec
        sbc ropeBot
        cmp ropeSpan            ; C clear when Y is on the rope
        lda #$FF
        adc #0                  ; $FF on the rope, $00 off it
        sta ENABL
        ENDM

Kernel                          ; line 40, from VBLANK_END: cycle 3, A = 0
        ldx #ENAM1
        txs                     ; the stack trick's home
        ldx #0                  ; roof row 0
        ldy #88

; ---- roof ------------------------------------------------------------
RoofA
        sta WSYNC
        sta HMOVE               ; 3
        lda RoofCol,x           ; 7
        sta COLUPF              ; 10
        lda roofPF0,x           ; 14
        sta PF0                 ; 17
        lda roofPF1,x           ; 21
        sta PF1                 ; 24
        lda roofPF2,x           ; 28
        sta PF2                 ; 31
        ROPE_STEP               ; HMBL at 51 or 53
        lda #0                  ; no creature in the roof
        sta WSYNC
        sta HMOVE               ; 3   line B
        sta GRP1                ; 6
        cpy m1y
        php                     ; 12  ENAM1
        cpy m0y
        php                     ; 18  ENAM0
        pla
        pla                     ; 26  stack back to ENAM1, X kept
        sta HMCLR               ; 29
        dey                     ; 31
        lda (gfx0),y
        and (mask0),y
        sta GRP0                ; 44, 45 with a page crossed
        ROPE_ENABLE             ; 62
        ldx RoofRowTab-72,y     ; 66
        cpy #72
        bne RoofA               ; 71: RoofA's WSYNC lands by 75
RoofEnd

; ---- cave ------------------------------------------------------------
CaveA
        sta WSYNC
        sta HMOVE               ; 3
        lda #0
        sta PF0                 ; 8   the roof's last row stops here
        sta PF1                 ; 11
        sta PF2                 ; 14
        lda #ROPE_COL
        sta COLUPF              ; 19  the ball's colour
        ROPE_STEP               ; HMBL at 39 or 41
        ROPE_ENABLE             ; 58
        lda (gfx1),y
        and (mask1),y           ; 69 with a page crossed
        sta WSYNC
        sta HMOVE               ; 3   line B
        sta GRP1                ; 6
        cpy m1y
        php                     ; 12
        cpy m0y
        php                     ; 18
        lda bg
        sta COLUBK              ; 24
        sta HMCLR               ; 27
        ldx #ENAM1
        txs                     ; 31
        dey                     ; 33
        lda (gfx0),y
        and (mask0),y
        sta GRP0                ; 47 with a page crossed
        tya                     ; the next pair's background: blue, lighter
        lsr                     ; near the roof: $7F + Y / 8, and the TIA does
        lsr                     ; not read bit 0. gState is 0 in a run and 1
        lsr                     ; waiting, which change nothing, and $80 once
        clc                     ; the run is over: the blue goes and the cave
        adc #$7F                ; is grey (decision 30)
        IFNCONST ROPETEST
        eor gState
        ENDIF
        sta bg                  ; 65  for the next pair
        cpy #12
        bne CaveA               ; 70
CaveEnd
        jmp FloorA              ; 72: FloorA's WSYNC lands by 75


        IF (RoofA / 256) != (RoofEnd / 256)
            ECHO "the roof loop crosses a page"
            ERR
        ENDIF
        IF (CaveA / 256) != (CaveEnd / 256)
            ECHO "the cave loop crosses a page"
            ERR
        ENDIF
