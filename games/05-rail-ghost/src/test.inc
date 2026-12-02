; test.inc: M1's test logic. No game. See main.asm.
;
; Up and down move the cart a pair a frame, from its wheels on lane 0's
; reposition pair to only its helmet showing at the foot of lane 2. Left
; and right turn the lantern down and up a level every 16 frames. The
; lanes' light follows it: the cart's lane at the lantern's level, the next
; one level darker, the one beyond two. Fire ducks. The objects scroll left
; a pixel a frame. SELECT held keeps everything still, the frame count too,
; so a picture can be set up with or without the ghost. RESET brings back
; the first screen.
;
; Built with SWEEP, fire makes everything again at random every frame it is
; held: the cart's height and pose, the ghost's lane, the rock's colour, and
; each lane's object, its x, kind, copies and mask.

; Start: at power-on.
        SUBROUTINE
Start
        lda #$5D                ; any seed but zero
        sta randLo
                                ; and into Scene
; Scene: the first screen. The cart riding in lane 1 with the lantern full,
; a gap coming in its lane, a beam in lane 0 with the ghost under it, and a
; lantern in lane 2.
Scene
        lda #4
        sta light
        ldx #SceneEnd-SceneData-1
.copy
        lda SceneData,x
        sta cartG,x
        dex
        bpl .copy
        jmp Lights
SceneData
        .byte 28+RIDE           ; cartG: riding in lane 1
        .byte CART_X, 0         ; cartX, sleep
        .byte 0, 0              ; pose, ghostLane
        .byte COL_ROCK          ; rockCol
        .byte 120, 90, 60       ; objX
        .byte 2<<3|7, 1<<3|7, 5<<3|0    ; laneK: a beam and a gap four wide, a lantern
SceneEnd

; Logic: overscan.
        SUBROUTINE
Logic
        jsr ReadSwitches
        lsr                     ; C = RESET pressed
        bcs Scene
        lda SWCHB
        and #%10
        bne .go
        jmp Digits              ; SELECT held: nothing moves, for the picture gate
.go
        inc frameCnt
        IFCONST SWEEP
        bit INPT4
        bmi .play
        jmp Random              ; fire: everything at random, every frame
.play
        ENDIF
        ldx #LANES-1            ; the objects scroll
.scroll
        dec objX,x
        lda objX,x
        cmp #160
        bcc .on
        lda #159
        sta objX,x
.on
        dex
        bpl .scroll
        lda objX                ; the sleepers run with the objects
        eor #$FF
        lsr
        lsr
        and #3
        sta sleep
        IFNCONST SWEEP
        lda INPT4               ; fire ducks
        asl
        lda #0
        rol
        eor #1
        sta pose
        ENDIF
        lda SWCHA
        asl                     ; right: lighter
        bcs .notR
        tax
        lda frameCnt
        and #15
        bne .notR1
        lda light
        cmp #4
        bcs .notR1
        inc light
.notR1
        txa
.notR
        asl                     ; left: darker
        bcs .notL
        tax
        lda frameCnt
        and #15
        bne .notL1
        lda light
        beq .notL1
        dec light
.notL1
        txa
.notL
        asl                     ; down
        bcs .notD
        ldx cartG
        cpx #G_MAX
        bcs .notD
        inc cartG
.notD
        asl                     ; up
        bcs Lights
        ldx cartG
        beq Lights
        dec cartG
                                ; and into Lights
; Lights: each lane's mask, from the lantern and how far the lane is from
; the cart's. M4 replaces this with the game's.
Lights
        ldx #LANES-1
.lane
        lda cartG               ; the cart's lane: its wheels' pair / 28, at most 2
        ldy #0
.div
        cmp #28
        bcc .lane0
        sbc #28
        iny
        cpy #LANES-1
        bcc .div
.lane0
        sty tmp
        txa
        sec
        sbc tmp                 ; how far: lane - the cart's lane, made positive
        bcs .far
        eor #$FF
        adc #1
.far
        sta tmp
        lda light
        sec
        sbc tmp
        bcs .lit
        lda #0
.lit
        tay
        lda LightMask,y
        sta mask,x
        dex
        bpl .lane
                                ; and into Digits
; Digits: the strip's characters: the cart's pair, the lantern, the ghost's lane.
        SUBROUTINE
Digits
        lda cartG
        ldy #0
.tens
        cmp #10
        bcc .ones
        sbc #10
        iny
        bne .tens
.ones
        sty digs
        sta digs+1
        lda #GLYPH_BLANK
        sta digs+2
        sta digs+4
        lda light
        sta digs+3
        lda ghostLane
        sta digs+5
        rts

LightMask                       ; the five levels of light, as in the spec
        .byte $00, $F1, $F3, $F7, $FF

        IFCONST SWEEP
; Random: everything the kernel draws from, at random, but for the cart's
; height and each object's x. Those step by a number that shares no factor
; with their range, so 93 frames show every height and 160 every x.
        SUBROUTINE
Random
        lda cartG
        clc
        adc #41
        cmp #G_MAX+1
        bcc .g
        sbc #G_MAX+1
.g
        sta cartG
        jsr Rand16              ; the cart nudged 0 to 31 pixels, and the sleepers' phase
        and #$1F
        clc
        adc #CART_X
        sta cartX
        jsr Rand16
        and #3
        sta sleep
        jsr Rand16
        and #1
        sta pose
        jsr Rand16
        and #3
        sta ghostLane
        jsr Rand16
        and #$FE
        sta rockCol
        jsr Rand16
        and #3                  ; the lantern, for the strip only
        sta light
        ldx #LANES-1
.lane
        lda objX,x
        clc
        adc .step,x
        cmp #160
        bcc .x
        sbc #160
.x
        sta objX,x
        jsr Rand16              ; a kind, 0 to 8, and any NUSIZ1
        and #$7F
        cmp #$48
        bcc .k
        and #$3F
.k
        sta laneK,x
        jsr Rand16
        and #7
        cmp #5
        bcc .m
        sbc #4
.m
        tay
        lda LightMask,y
        sta mask,x
        dex
        bpl .lane
        jmp Digits
.step
        .byte 67, 71, 73
        ENDIF
