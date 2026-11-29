; test.inc: the kernel test's logic, built with SWEEP defined (make sweep).
; No game: the stick moves the climber anywhere, fire makes everything again
; at random every frame it is held, SELECT held keeps the picture still, and
; RESET brings back the first screen. See main.asm.

; Start: at power-on.
        SUBROUTINE
Start
        lda #$5D                ; any seed but zero
        sta randLo
                                ; and into Scene
; Scene: the first screen of the cave, as tools/downclimb_model.py makes it:
; the hatch in the ceiling and the rope the diggers left, down to the first
; floor; ladders down from the first and second levels; a drip in the
; fourth; the climber beside the rope.
Scene
        ldx #SceneEnd-SceneData-1
.copy
        lda SceneData,x
        sta climbX,x
        dex
        bpl .copy
        jmp Digits
SceneData
        .byte 64, 20, 0         ; climbX, climbG, pose
        .byte 51                ; ropeX
        .byte $F2, $C0, $C0, $30, $00           ; info
        .byte $05, $00, $00, $00, $00           ; ledge
        .byte 0, 1, 1, 5, 0     ; kind
        .byte 98, 116, 110, 92, 16      ; objX
        .byte 9                 ; hazOff
SceneEnd

; Logic: overscan.
        SUBROUTINE
Logic
        inc frameCnt
        jsr ReadSwitches
        lsr                     ; C = RESET pressed
        bcs Scene
        bit INPT4
        bmi .play
        jsr Random              ; fire: everything at random, every frame
        jmp Digits
.play
        lda SWCHB
        and #%10
        beq .rts                ; SELECT held: nothing moves, for the picture gate
        jsr Stick
        jmp Digits
.rts
        rts

; Stick: the climber goes where it points.
        SUBROUTINE
Stick
        lda SWCHA
        asl                     ; right
        bcs .notR
        ldx climbX
        cpx #X_MAX
        bcs .notR
        inc climbX
.notR
        asl                     ; left
        bcs .notL
        ldx climbX
        cpx #X_MIN+1
        bcc .notL
        dec climbX
.notL
        asl                     ; down
        bcs .notD
        ldx climbG
        cpx #G_MAX
        bcs .notD
        inc climbG
.notD
        asl                     ; up
        bcs .notU
        ldx climbG
        beq .notU
        dec climbG
.notU
        lda frameCnt            ; and he strides
        lsr
        lsr
        lsr
        and #1
        sta pose
        rts

; Random: everything the kernel draws from, at random.
        SUBROUTINE
Random
        jsr .x
        sta climbX
        jsr Rand16              ; 0 to 96: from his boots on the first pair to his hands on the last
        and #$7F
        cmp #G_MAX+1
        bcc .g
        sbc #64
.g
        sta climbG
        jsr Rand16
        and #1
        sta pose
        jsr Rand16              ; 16 to 143
        and #$7F
        clc
        adc #16
        sta ropeX
        jsr Rand16
        and #$0F
        sta hazOff
        ldx #BANDS
.band
        jsr Rand16              ; walls and rope: a doorway one time in four a side
        and #3
        tay
        lda .walls,y
        sta tmp
        jsr Rand16
        and #3
        tay
        lda .walls,y
        lsr
        lsr
        ora tmp
        sta tmp
        jsr Rand16
        and #2
        ora tmp
        sta info,x
        jsr Rand16
        and #$3F
        sta ledge,x
        jsr Rand16
        and #7
        cmp #6
        bcc .kind
        lda #0
.kind
        cpx #BANDS              ; through the floor's ledge only a ladder shows
        bne .any
        and #1
.any
        sta kind,x
        stx tmp
        jsr .x
        ldx tmp
        sta objX,x
        dex
        bpl .band
        rts
.walls
        .byte $C0, $C0, $C0, $00
.x                              ; 16 to 136
        jsr Rand16
        and #$7F
        cmp #121
        bcc .xOk
        sbc #64
.xOk
        clc
        adc #X_MIN
        rts

; Digits: the strip's characters: the climber's x, a blank, his pair.
        SUBROUTINE
Digits
        lda #GLYPH_BLANK
        sta digs+3
        lda climbX
        ldy #0
.hundreds
        cmp #100
        bcc .rest
        sbc #100
        iny
        bne .hundreds
.rest
        sty digs
        ldx #1
        jsr .two
        lda climbG
        ldx #4
.two                            ; A, under 100, as two digits at digs + X
        ldy #0
.tens
        cmp #10
        bcc .ones
        sbc #10
        iny
        bne .tens
.ones
        sty digs,x
        sta digs+1,x
        rts

