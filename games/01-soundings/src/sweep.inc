; sweep.inc: the kernel test's logic, built with SWEEP defined (make sweep).
; No game: the trench scrolls by itself, the stick steers and fills and
; empties the tank, fire makes everything again at random each frame, and
; SELECT holds the picture still. See main.asm.

; Start: at power-on.
        SUBROUTINE
Start
        lda #$5D                ; any seed but zero
        sta randLo
        jmp World

; Logic: overscan.
        SUBROUTINE
Logic
        inc frameCnt
        jsr ReadSwitches
        lsr                     ; C = RESET pressed
        bcc .noReset
        jmp World
.noReset
        bit INPT4
        bmi .play
        jmp Random              ; fire: everything at random, every frame
.play
        lda SWCHB
        and #%10
        beq .rts                ; SELECT held: nothing moves, for the picture gate
        jsr Stick
        jmp Creep
.rts
        rts

; Strip: the scroll and the submarine's x, in decimal.
        SUBROUTINE
Strip
        lda #GLYPH_BLANK
        sta T48Ptr+4
        lda scroll
        ldx #0
        jsr .two                ; characters 0 and 1
        lda subX
        ldy #0
.hundreds
        cmp #100
        bcc .rest
        sbc #100
        iny
        bne .hundreds
.rest
        sty T48Ptr+6            ; character 3
        ldx #8                  ; and 4 and 5
.two                            ; A, under 100, as two digits at T48Ptr + X and + X + 2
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

; World: eight new bands and their rows, the submarine in the middle.
        SUBROUTINE
World
        ldx #BANDS-1
.band
        jsr NewBand
        dex
        bpl .band
        lda #76
        sta subX
        lda #O2_FULL
        sta oxygen
        lda #0
        sta scroll
        rts

; NewBand: band X and its two rows, from the LFSR: a thing of any kind at
; any x from 16 to 143, and any two row bytes. Keeps X.
        SUBROUTINE
NewBand
        jsr Rand16
        and #$7F
        clc
        adc #16
        sta bandX,x
        lda randHi
        and #7
        sta bandKind,x
        txa
        asl
        tay                     ; its rows are 2X and 2X + 1
        jsr Rand16
        sta rowByte,y
        lda randHi
        sta rowByte+1,y
        rts

; Random: every band and row, the scroll and the submarine's x, at random.
        SUBROUTINE
Random
        ldx #BANDS-1
.band
        jsr NewBand
        dex
        bpl .band
        jsr Rand16
        and #$7F
        clc
        adc #SUB_MIN
        cmp #SUB_MAX+1
        bcc .xOk
        lda #SUB_MAX
.xOk
        sta subX
        lda randHi
        and #$0F
        cmp #12
        bcc .scrollOk
        sbc #12
.scrollOk
        sta scroll
        jsr Rand16
        and #$7F
        cmp #O2_FULL+1
        bcc .o2Ok
        lda #O2_FULL
.o2Ok
        sta oxygen
        jsr Rand16              ; and the light: a ping at any radius, or none,
        and #$1F
        cmp #18
        bcc .pingOk
        lda #0
.pingOk
        sta ping
        lda randHi              ; any zone,
        and #7
        tax
        lda .depths,x
        sta depthHi
        lda #0                  ; and one time in 16 a run that is over
        ldx randHi
        cpx #$F0
        bcc .state
        lda #$80
.state
        sta gState
        rts
.depths .byte $00, $00, $10, $10, $20, $40, $50, $30

; Stick: the submarine goes left and right, a pixel a frame.
        SUBROUTINE
Stick
        lda SWCHA               ; right, left: bits 7 and 6, 0 = held
        asl
        bcs .noRight
        ldx subX
        cpx #SUB_MAX
        bcs .noRight
        inc subX
.noRight
        asl
        bcs .noLeft
        ldx subX
        cpx #SUB_MIN+1
        bcc .noLeft
        dec subX
.noLeft
        asl                     ; down, up: bits 5 and 4. For now they empty and
        bcs .noDown             ; fill the tank, so that the gauge can be seen
        ldx oxygen
        beq .noDown
        dec oxygen
.noDown
        asl
        bcs .noUp
        ldx oxygen
        cpx #O2_FULL
        bcs .noUp
        inc oxygen
.noUp
        rts

; Creep: the trench scrolls up a pair every second frame. After 12 pairs
; every band moves up a slot, with its two rows, and a new one is made.
        SUBROUTINE
Creep
        lda frameCnt
        lsr
        bcs .rts
        inc scroll
        lda scroll
        cmp #12
        bcc .rts
        lda #0
        sta scroll
        ldx #0
.bandUp
        lda bandX+1,x
        sta bandX,x
        lda bandKind+1,x
        sta bandKind,x
        inx
        cpx #BANDS-1
        bne .bandUp
        ldx #0
.rowUp
        lda rowByte+2,x
        sta rowByte,x
        inx
        cpx #ROWS-2
        bne .rowUp
        ldx #BANDS-1
        jsr NewBand
.rts
        rts

