; kernel2.inc: the Cave kernel, second half: the floor, the pit, line 219
; and the status strip. See kernel.inc. Starts a page.

; ---- floor -----------------------------------------------------------
FloorA
        sta WSYNC
        sta HMOVE               ; 3
        lda #FLOOR_COL
        sta COLUPF              ; 8
        lda floorPF0
        sta PF0                 ; 14
        lda floorPF1
        sta PF1                 ; 20
        lda floorPF2
        sta PF2                 ; 26
        ROPE_STEP               ; HMBL at 46 or 48
        ROPE_ENABLE             ; 65
        lda #0
        sta WSYNC
        sta HMOVE               ; 3   line B
        sta GRP1                ; 6
        cpy m1y
        php                     ; 12
        cpy m0y
        php                     ; 18
        lda #FLOOR_BG
        sta COLUBK              ; 23
        ldx #ENAM1
        txs                     ; 27
        sta HMCLR               ; 30
        dey                     ; 32
        lda (gfx0),y
        and (mask0),y
        sta GRP0                ; 47 with a page crossed
        cpy #4
        bne FloorA              ; 52
FloorEnd

; ---- pit -------------------------------------------------------------
PitA
        sta WSYNC
        sta HMOVE               ; 3
        lda pitCol
        sta COLUPF              ; 9
        lda #$FF
        sta PF0                 ; 14
        sta PF1                 ; 17
        sta PF2                 ; 20
        ROPE_STEP               ; HMBL at 40 or 42
        ROPE_ENABLE             ; 59
        lda #0
        sta WSYNC
        sta HMOVE               ; 3   line B
        sta GRP1                ; 6
        cpy m1y
        php                     ; 12
        cpy m0y
        php                     ; 18
        lda #PIT_BG
        sta COLUBK              ; 23
        ldx #ENAM1
        txs                     ; 27
        sta HMCLR               ; 30
        dey                     ; 32
        lda (gfx0),y
        and (mask0),y
        sta GRP0                ; 47 with a page crossed
        cpy #$FF
        bne PitA                ; 52
PitEnd

; ---- line 219: everything off, then the strip -------------------------
        lda #0
        sta WSYNC
        sta HMOVE               ; 3   the bar stays even to the last line
        sta COLUPF              ; 6
        sta COLUBK              ; 9
        sta GRP0                ; 12
        sta ENABL               ; 15
        sta GRP1                ; 18  shows GRP0 = 0 and ENABL = 0
        sta ENAM0               ; 21
        sta ENAM1               ; 24
        sta GRP0                ; 27  GRP1's delayed copy, for Text48
        sta PF0
        sta PF1
        sta PF2
        sta VDELP0
        sta VDELBL
        sta REFP0
        sta REFP1
        ldx #$FF
        txs                     ; the stack is the stack again
        sta WSYNC
        bit $80                 ; 3
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  lines 220-231
        jmp KernelDone          ; early in line 232: overscan starts there
KernelEnd

; A branch into another page costs a cycle, and the lines above have only
; a few to spare.
        IF (FloorA / 256) != (FloorEnd / 256)
            ECHO "the floor loop crosses a page"
            ERR
        ENDIF
        IF (PitA / 256) != (PitEnd / 256)
            ECHO "the pit loop crosses a page"
            ERR
        ENDIF

