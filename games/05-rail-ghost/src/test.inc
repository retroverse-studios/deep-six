; test.inc: the kernel's test, built with SWEEP. No game. See main.asm.
;
; Up and down move the cart a pair a frame, from its wheels on the
; reposition pair to only its helmet showing at the foot of the band. Left
; and right turn the lantern down and up a level every 16 frames, and the
; track's light follows it. The pit scrolls left a pixel a frame, and the
; roof's teeth a column every four. SELECT held keeps everything still, the
; frame count too, so a picture can be set up. RESET brings back the first
; screen.
;
; Fire makes everything again at random every frame it is held: the cart's
; height, x and pose, the sleepers, the lamp's lit columns and fuel, the
; rock's colour, the roof's teeth, the thing in the air: its x, kind,
; copies, picture (a bat's two flaps at every height among them) and light,
; and the pit: its x and picture.

; Start: at power-on.
        SUBROUTINE
Start
        lda #$5D                ; any seed but zero
        sta randLo
        sta roofR
        ldy #32                 ; the roof's teeth, across the screen
.teeth
        jsr RoofStep
        dey
        bne .teeth
                                ; and into Scene
; Scene: the first screen. The cart riding with the lantern full and a gap
; coming.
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
        .byte RIDE              ; cartG: riding
        .byte CART_X+NUDGE_REST, 0      ; cartX, sleep
        .byte 0, 31             ; litLo, litHi (full width)
        .byte 0                 ; pose
        .byte COL_ROCK          ; rockCol
        .byte 0, 0              ; objX, laneK: nothing in the air
        .byte <ObjBlank         ; objPtr
        .byte 90                ; pitX
        .byte <ObjGap           ; pitPtr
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
        bit INPT4
        bmi .play
        jmp Random              ; fire: everything at random, every frame
.play
        dec pitX                ; the pit scrolls
        lda pitX
        cmp #160
        bcc .on
        lda #159
        sta pitX
.on
        eor #$FF                ; the sleepers run with it
        lsr
        lsr
        and #3
        sta sleep
        lda pitX                ; and the roof's teeth
        and #3
        bne .roof
        jsr RoofStep
.roof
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
; Lights: the track's mask, from the lantern.
Lights
        ldy light
        lda LightMask,y
        sta mask
                                ; and into Digits
; Digits: the strip's characters: the cart's pair and the lantern.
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
        sta digs+5
        lda light
        sta digs+3
        rts

; Random: everything the kernel draws from, at random, but for the cart's
; height and the object's x. Those step by a number that shares no factor
; with their range, so 37 frames show every height and 160 every x.
        SUBROUTINE
Random
        lda cartG
        clc
        adc #17
        cmp #G_MAX+1
        bcc .g
        sbc #G_MAX+1
.g
        sta cartG
        jsr Rand16              ; the cart nudged 0 to 64 pixels, and the sleepers' phase:
        eor randHi              ; both bytes, as the low one alone never makes some
        and #$7F
        cmp #65
        bcc .n
        sbc #64
.n
        clc
        adc #CART_X
        sta cartX
        jsr Rand16
        and #3
        sta sleep
        jsr Rand16              ; litLo <= litHi, both 0 to 31
        and #$1F
        sta litLo
        jsr Rand16
        and #$1F
        cmp litLo
        bcs .litOk
        ldy litLo
        sta litLo
        tya
.litOk
        sta litHi
        jsr Rand16
        and #1
        sta pose
        jsr Rand16
        and #$FE
        sta rockCol
        jsr Rand16
        and #3                  ; the lantern, for the strip only
        sta light
        jsr Rand16              ; the fuel, for the beam's colour
        sta fuel
        ldx #15                 ; the roof's teeth, and the bar's bytes with them
.pf
        jsr Rand16
        eor randHi
        sta pfA,x
        dex
        bpl .pf
        lda pitX                ; the pit: its x, and a gap, a double gap or none
        clc
        adc #91
        cmp #160
        bcc .px
        sbc #160
.px
        sta pitX
        jsr Rand16
        lda randHi
        and #3
        tay
        lda .pits,y
        sta pitPtr
        lda objX
        clc
        adc #67
        cmp #160
        bcc .x
        sbc #160
.x
        sta objX
        jsr Rand16              ; a kind, 0 to 7, and any NUSIZ1
        and #$3F
        sta laneK
        lsr                     ; its picture, or for a bat either flap at any of
        lsr                     ; its 10 heights
        lsr
        tay
        lda .pics,y
        cpy #3
        bcc .p
        cpy #5
        bcs .p
        jsr Rand16              ; the high byte, which owes nothing to the kind's bits
        lda randHi
        and #7
        sta tmp
        lda randLo
        and #1
        tay
        lda .flaps,y
        sec
        sbc tmp
.p
        sta objPtr
        jsr Rand16
        and #7
        cmp #5
        bcc .m
        sbc #4
.m
        tay
        lda LightMask,y
        sta mask
        jmp Digits
.pics
        .byte <ObjBlank, <ObjGap, <ObjLow, <ObjBlank, <ObjBlank, <ObjGapDouble, <ObjGem, <ObjCanopy
.flaps
        .byte <BatA, <BatB
.pits
        .byte <ObjBlank, <ObjGap, <ObjGapDouble, <ObjGap
