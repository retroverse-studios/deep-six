; test.inc: the kernel spike's logic, built with SWEEP for tools/grid_sweep.py
; and the s- scenes. No game: see the head of main.asm in the spike, decision 35.

; ---------------------------------------------------------------------
Reset
        COLD_START
        lda #$A7                ; any seed but zero
        sta randLo
        jsr World

; Each frame: vertical blank makes the picture of the state overscan left.
MainLoop
        FRAME_START
        jsr KernelSetup         ; the players' places, row 0, the TIA
        jsr Strip               ; the strip's six characters
        jsr T48Prep
        VBLANK_END              ; line 40, A = 0
        jmp GridKernel          ; lines 40 to 231
KernelDone
        OVERSCAN_START          ; line 232

        inc frameCnt
        jsr ReadSwitches
        lsr                     ; C = RESET pressed
        bcc .noReset
        jsr World               ; the same rows again from where the LFSR is
        jmp .frameDone
.noReset
        bit INPT4
        bmi .play
        jsr Random              ; fire: everything at random, every frame
        jmp .frameDone
.play
        lda SWCHB
        and #%10
        beq .frameDone          ; SELECT held: nothing moves, for the picture gate
        jsr Stick
        jsr Creep
.frameDone
        OVERSCAN_END
        jmp MainLoop

; Strip: the digger's column and the scroll, in decimal.
        SUBROUTINE
Strip
        lda #GLYPH_BLANK
        sta T48Ptr+4
        sta T48Ptr+10
        lda digCol
        ldx #0
        jsr .two
        lda scroll
        ldx #6
.two                            ; A, under 100, as two digits at character X / 2
        ldy #0
.tens
        cmp #10
        bcc .ones
        sbc #10
        iny
        bne .tens
.ones
        sta T48Ptr+2,x
        sty T48Ptr,x
        rts

; World: twelve new rows, the digger in the middle, no scroll.
        SUBROUTINE
World
        ldx #ROWS-1
.row
        jsr NewRow
        dex
        bpl .row
        lda #5
        sta digRow
        lda #7
        sta digCol
        lda #0
        sta scroll
        rts

; NewRow: row X, from the LFSR: random dirt, a thing of any kind anywhere.
        SUBROUTINE
NewRow
        jsr Rand16
        sta dirtA,x
        lda randHi
        sta dirtB,x
        jsr Rand16
        sta dirtC,x
        lda randHi
        sta dirtD,x
        eor dirtA,x
        sta rowThing,x
        rts

; Random: every row, the digger's cell and the scroll, at random.
        SUBROUTINE
Random
        ldx #ROWS-1
.row
        jsr NewRow
        dex
        bpl .row
        jsr Rand16
        and #$0F
        sta digCol
        lda randHi
        and #$0F
        cmp #ROWS
        bcc .rowOk
        sbc #ROWS
.rowOk
        sta digRow
        jsr Rand16
        and #$0F
        cmp #14
        bcc .scrollOk
        sbc #14
.scrollOk
        sta scroll
        rts

; Stick: the digger moves a cell every 8 frames the stick is held.
        SUBROUTINE
Stick
        lda frameCnt
        and #7
        bne .rts
        lda SWCHA               ; right, left, down, up: bits 7 to 4, 0 = held
        asl
        bcs .noRight
        inc digCol
.noRight
        asl
        bcs .noLeft
        dec digCol
.noLeft
        asl
        bcs .noDown
        inc digRow
.noDown
        asl
        bcs .noUp
        dec digRow
.noUp
        lda digCol
        and #$0F
        sta digCol
        lda digRow              ; 0 to 11, round and round
        bpl .notOver
        lda #ROWS-1
.notOver
        cmp #ROWS
        bcc .rowOk
        lda #0
.rowOk
        sta digRow
.rts
        rts

; Creep: the picture scrolls a line. After 14, every row moves up a slot,
; a new one is made at the bottom, and the digger goes up with his row.
        SUBROUTINE
Creep
        inc scroll
        lda scroll
        cmp #14
        bcc .rts
        lda #0
        sta scroll
        ldx #0
.up
        lda dirtA+1,x
        sta dirtA,x
        lda dirtB+1,x
        sta dirtB,x
        lda dirtC+1,x
        sta dirtC,x
        lda dirtD+1,x
        sta dirtD,x
        lda rowThing+1,x
        sta rowThing,x
        inx
        cpx #ROWS-1
        bne .up
        jsr NewRow              ; X = 11
        dec digRow
        bpl .rts
        lda #ROWS-1
        sta digRow
.rts
        rts

