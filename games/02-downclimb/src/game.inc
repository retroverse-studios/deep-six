; game.inc: Downclimb's rules, ported from tools/downclimb_model.py. Gate 8
; runs the two side by side, a frame at a time, and compares every byte.
;
; The cave is never stored. BuildScreen makes the four cells on the screen
; from two hashes of each cell's byte, and the logic then reads what it made:
; the same bytes the kernel draws from are the climber's map.
;
;   ledge+1+lvl   the floor he stands on: 0 whole. With the bits of holeL it
;                 has the shaft's hole; with the others a rotten patch gave way
;   info+lvl      his cell's walls, and bit 1 a rope hanging in it
;   kind+lvl      his cell's thing, at objX+lvl. A ladder goes up through
;                 his ceiling. kind+1+lvl a ladder: one goes down through his floor

PLAY            = 0
WAIT            = 1
OVER            = $80
WALK            = 0             ; the climber's modes
FALL            = 1
JUMP            = 2
ON_LADDER       = 3
ON_ROPE         = 4
SEALED          = 0             ; a floor
LADDER          = 1
HOLE            = 2
K_LADDER        = 1             ; a cell's thing, as the kernel numbers them
K_COIL          = 2
K_SHOVEL        = 3
K_BAT           = 4
K_DRIP          = 5
K_ROTTEN        = 6             ; stones on a rotten patch of the floor
K_GONE          = 7             ; and the patch, given way: nothing drawn

Bit     .byte 1, 2, 4, 8, 16, 32, 64, 128

; Start: power-on. The first screen, waiting, is the title.
        SUBROUTINE
Start
        ldx #WAIT
                                ; into NewGame
; NewGame: under the hatch, at the foot of the diggers' rope, in state X.
; The model's new_game().
NewGame
        ldy #ClearEnd-ClearFrom-1
        lda #0
        sta mark
.clear
        sta ClearFrom,y
        dey
        bpl .clear
        stx gState
        lda variation
        clc
        adc #ROPES
        sta ropes
        lda #LIVES
        sta lives
        lda #START_SHAFT
        sta shaft
        sta safeCell            ; level 0
        lda #START_X
        sta climbX
        sta safeX
        lda #20
        sta climbG
        lda #$80
        sta firePrev            ; fire has to be let go before it counts
        sta building
        lda SWCHB
        and #$40
        sta flags               ; where the shovel is
                                ; and into Ping: the series' sound opens every game
; Ping: the compass. How many cells it is to the shovel, or with the shovel to
; the hatch, as a pitch on channel 1: highest in the cell itself and a step
; lower for each cell further. Two notes if that is nearer than when it last
; sounded, as in Piton.
Ping
        ldy #0
        bit flags
        bmi .home
        bvc .where
        iny
.where
        lda ShovelCell,y
        .byte $2C               ; bit abs: steps over the lda. It reads SWACNT
.home
        lda #START_SHAFT        ; the hatch: level 0
        sta hT
        lsr
        lsr
        lsr
        lsr
        sta hC
        lda top
        clc
        adc lvl
        sec
        sbc hC
        jsr Abs
        sta hC                  ; levels to go
        lda hT
        and #$0F
        sta hG
        lda shaft
        sec
        sbc hG
        jsr Abs
        clc
        adc hC                  ; and shafts
        tay
        ldx #15
        cmp prevDist
        bcs .one
        ldx #31
.one
        stx snd1
        sty prevDist
        clc
        adc #PING_NEAR
        cmp #32
        bcc .pitch
        lda #31
.pitch
        sta AUDF1
        lda #PING_TONE
        sta AUDC1
        rts

; Logic: one frame. The model's step().
        SUBROUTINE
Logic
        ldy snd0                ; the driver: each channel's count runs down, and
        beq .q0                 ; its low four bits are the volume
        dey
        sty snd0
.q0
        sty AUDV0
        ldy snd1
        beq .q1
        dey
        sty snd1
.q1
        sty AUDV1
        jsr ReadSwitches        ; RESET or SELECT, newly pressed: a new game
        beq .noSwitch
        ldx #PLAY               ; RESET starts one
        and #%10
        beq .new
        inc variation           ; SELECT: the next game number, and it waits
        lda variation
        and #3
        sta variation
        ldx #WAIT
        jsr NewGame
        inc flags               ; bit 0: the first screen shows before the title card,
        rts                     ; with the game's ropes in the strip
.new
        jmp NewGame
.noSwitch
        inc frameCnt
        lda INPT4               ; pressed = fire and not firePrev, in bit 7
        eor #$80
        and #$80
        tax
        lda firePrev
        eor #$80
        stx firePrev
        and firePrev
        sta press
        lda frameCnt            ; every drip on the screen hangs and falls together, game
        and #DRIP_EVERY         ; or no game: for 17 frames in every 128 it is falling,
        sta hT                  ; a pair a frame. hT is where they are in their round
        cmp #DRIP_FALL
        lda #DRIP_TOP
        bcs .hang
        sec
        sbc hT
.hang
        sta hazOff
        lda gState
        beq .play
        bit press               ; no game on: fire starts one, at once from the title
        bpl .idle               ; and after a game once its sound is over
        asl
        bcc .start
        lda snd0
        bne .idle
.start
        ldx #PLAY
        beq .new
.idle
        rts
.play
        inc clockF              ; the clock
        lda clockF
        cmp #60
        bne .hazards
        lda #0
        sta clockF
        sed
        lda clockS
        clc
        adc #1
        cmp #$60
        bcc .secs
        lda clockM
        cmp #$99
        bcs .mins
        adc #1
        sta clockM
.mins
        lda #0
.secs
        sta clockS
        cld

; The hazards.
.hazards
        ldx #BANDS-1            ; a bat, a pixel a frame from wall to wall
.bat
        lda kind,x
        cmp #K_BAT
        bne .nextBat
        lda batDir
        and Bit,x
        beq .batR
        dec objX,x
        lda objX,x
        cmp #X_MIN+1
        bcs .nextBat
        bcc .turn
.batR
        inc objX,x
        lda objX,x
        cmp #X_MAX
        bcc .nextBat
.turn
        lda batDir
        eor Bit,x
        sta batDir
.nextBat
        dex
        bpl .bat

        ldx lvl                 ; X is his cell from here on
        cpx #BANDS
        bcs .move
        lda FloorG,x
        sec
        sbc climbG
        sta hG                  ; pairs his boots are above his floor,
        lda climbX
        sec
        sbc objX,x
        jsr Abs
        sta hC                  ; and pixels he is from his cell's thing
        lda kind,x
        cmp #K_BAT
        bne .notBat
        lda mode                ; a bat knocks him off a rope
        cmp #ON_ROPE
        bne .move
        lda hC
        cmp #8
        bcs .move
        lda hG
        sec
        sbc #2
        cmp #BAT_UP+2
        bcs .move
        lda #FALL
        sta mode
        lda #0
        sta tmr
        lda #SND_KNOCKED
        jmp Snd
.notBat
        cmp #K_DRIP
        bne .move
        lda hT                  ; a falling drip costs a life
        cmp #DRIP_FALL
        bcs .move
        lda hC
        cmp #6
        bcs .move
        lda hazOff              ; level with any of his ten rows
        sec
        sbc hG
        clc
        adc #1
        cmp #11
        bcs .move
        jmp Die
.move
        ldy mode
        beq Walk
        dey
        beq ToFall
        dey
        beq ToJump
        dey
        beq ToLadder
        jmp Rope
.rts
        rts
ToFall
        jmp Fall
ToJump
        jmp Jump
ToLadder
        jmp Ladder

; ---- on a floor -----------------------------------------------------------
        SUBROUTINE
Walk
        bit press
        bpl .noJump
        lda #JUMP               ; fire: a jump, the way the stick points
        sta mode
        ldy #0
        sty tmr
        lda SWCHA
        bmi .jl
        iny
        bne .jset
.jl
        asl
        bmi .jset
        dey
.jset
        sty jdir
        lda #SND_JUMP
        ldx #6
        jmp SndX
.noJump
        lda SWCHA
        bmi .notR
        inc climbX
        jsr Stride
        lda climbX
        cmp #X_MAX+1
        bcc .moved
        lda info,x
        and #$30
        beq .doorR
        dec climbX              ; the wall
        bne .moved
.doorR
        inc shaft               ; a doorway: the next shaft
        lda #X_MIN
        bne .door
.notR
        asl
        bmi .moved
        dec climbX
        jsr Stride
        lda climbX
        cmp #X_MIN
        bcs .moved
        lda info,x
        and #$C0
        beq .doorL
        inc climbX
        bne .moved
.doorL
        dec shaft
        lda #X_MAX
.door
        sta climbX
        jmp NewScreen

.moved
        lda SWCHA               ; up: a ladder through the ceiling, or a rope hanging here
        and #$10
        bne .notU
        lda kind,x
        cmp #K_LADDER
        bne .ropeU
        lda climbX
        sec
        sbc objX,x
        jsr Abs
        cmp #REACH_LADDER+1
        bcs .ropeU
        lda objX,x
        sta climbX
        lda #ON_LADDER
        sta mode
        rts
.ropeU
        lda info,x
        and #2
        beq .notU
        jsr NearRope
        bcs .notU
        jmp ToRope
.notU
        lda SWCHA               ; down: a ladder through the floor, or the hole's rope
        and #$20
        bne .notD
        lda kind+1,x
        cmp #K_LADDER
        bne .ropeD
        lda climbX
        sec
        sbc objX+1,x
        jsr Abs
        cmp #REACH_LADDER+1
        bcs .ropeD
        lda objX+1,x
        sta climbX
        inc lvl
        lda #ON_LADDER
        sta mode
        rts
.ropeD
        lda ledge+1,x           ; at the lip of a hole?
        and holeL
        beq .notD
        jsr NearRope
        bcs .notD
        lda info+1,x
        and #2
        beq .hang
        jmp ToRope              ; a rope is there
.hang
        lda ropes               ; hang one: it is there for good
        beq .notD
        ldy nHung
        cpy #MAX_HUNG
        bcs .notD
        dec ropes
        jsr CellByte
        sta hung,y
        inc nHung
        lda #SND_HANG
        jsr Snd
        jmp SetBuild
.notD
        jsr Supported
        bcs .standing
        inc lvl                 ; nothing under either boot
        lda #FALL
        sta mode
        lda #0
        sta tmr
        rts
.standing
        jsr CellByte            ; where a lost life puts him back
        sta safeCell
        lda climbX
        sta safeX
        sec                     ; on his cell's thing?
        sbc objX,x
        jsr Abs
        ldy kind,x
        cpy #K_ROTTEN
        bne .notRot
        cmp #ROT_REACH          ; a boot on a rotten patch
        bcs .notRot
        inc rot
        lda rot
        cmp #ROT_T
        bne .rts
        lda #K_GONE             ; it gives way: a hole like the shaft's, in the
        sta kind,x              ; other half, until the screen is made again
        lda holeL
        cmp #8
        bcc .toR
        lsr
        lsr
        lsr
        bcc .give               ; always: the low bits were 0
.toR
        asl
        asl
        asl
.give
        ora ledge+1,x
        sta ledge+1,x
        rts
.notRot
        ldy #0
        sty rot
        cmp #8
        bcs .rts
        lda kind,x
        cmp #K_SHOVEL
        bne .notShovel
        lda flags               ; the shovel: now the ping leads out
        ora #$80
        sta flags
        lda #SND_SHOVEL
        jsr Snd2
        jsr Ping
        bne SetBuild            ; always: Ping ends with the tone, which is not 0
.notShovel
        cmp #K_COIL             ; a coil of rope
        bne .rts
        lda ropes
        cmp #9
        bcs .full
        inc ropes
.full
        lda safeCell            ; its bit, from the second hash
        ldx #1
        jsr Hash
        lsr
        lsr
        and #31
        jsr CoilBit
        ora coils,y
        sta coils,y
        lda #SND_COIL
        jsr Snd
SetBuild
        lda #1
        sta building
.rts
        rts
ToRope
        lda ropeX               ; where he hangs on it
        sec
        sbc #3
        sta climbX
        lda #ON_ROPE
        sta mode
        rts

; Stride: the walking picture, by the frame count. Keeps X.
Stride
        lda frameCnt
        lsr
        lsr
        lsr
        and #1
        sta pose
        rts

; Abs: A = a difference just made by sbc -> its size.
Abs
        bcs .pos
        eor #$FF
        adc #1
.pos
        rts

; NearRope: C clear if he is within reach of where the rope hangs. Keeps X.
NearRope
        lda climbX
        clc
        adc #3
        sec
        sbc ropeX
        jsr Abs
        cmp #REACH_ROPE+1
        rts

; Supported: C set if there is floor under either boot. X = his cell. The
; boots are pixels 1 and 6 of his eight, and a hole is 16 wide, so he is
; over it for 11 places of x: the hole's left edge less 1, to that plus 9.
; A rotten patch that has given way is the same, with its stones 4 into it.
Supported
        lda ledge+1,x
        and holeL
        beq .patch
        lda climbX
        clc
        adc #8
        sec
        sbc ropeX               ; x less the first of the eleven. The rope is 7 into the hole
        cmp #11
        bcc .over
.patch
        lda kind,x
        cmp #K_GONE
        bcc .floor
        lda climbX
        clc
        adc #5
        sec
        sbc objX,x
        cmp #11
        rts
.floor
        sec
.over
        rts

; CellByte: A = his cell: level << 4 | shaft. Keeps X and Y.
CellByte
        lda top
        clc
        adc lvl
        asl
        asl
        asl
        asl
        ora shaft
        rts

; CoilBit: A = a coil's bit, 0 to 31 -> Y = its byte of `coils`, A = its mask.
CoilBit
        pha
        lsr
        lsr
        lsr
        tay
        pla
        and #7
        tax
        lda Bit,x
        rts

; ---- in the air ------------------------------------------------------------
        SUBROUTINE
Jump
        inc tmr
        lda climbX
        clc
        adc jdir
        cmp #X_MIN
        bcs .notLow
        lda #X_MIN
.notLow
        cmp #X_MAX+1
        bcc .notHigh
        lda #X_MAX
.notHigh
        sta climbX
        ldy tmr
        lda FloorG,x
        clc
        adc JumpArc,y
        sta climbG
        cpy #JUMP_T
        bne .rts
        jsr Supported
        bcs .land
        inc lvl                 ; he came down over the hole
        lda #FALL
        sta mode
        lda #0
        sta tmr
        rts
.land
        lda #WALK
        sta mode
.rts
        rts

        SUBROUTINE
Fall
        inc climbG
        inc tmr
        lda climbG
        cmp FloorG,x
        bne ToSwitch
        jsr Supported
        bcs .land
        inc lvl                 ; a hole in this floor too
        bne ToSwitch
.land
        lda #WALK
        sta mode
        lda tmr
        cmp #FALL_DEAD
        bcs Die
        lda #SND_LAND
        ldx #5
        jmp SndX

; Die: a life lost. Back to where he last stood, or the game is over.
Die
        dec lives
        bne .again
        lda #0
                                ; into End
; End: the game is over, and its mark. A = 1 out of the hatch with the shovel:
; one for that, one for under ten minutes, one for under six, one for no life
; lost. A = 0, every life lost: no mark.
End
        tay
        beq .mark
        ldx clockM
        cpx #$10
        bcs .ten
        adc #1
.ten
        cpx #$06
        bcs .six
        adc #1
.six
        ldx lives
        cpx #LIVES
        bne .mark
        adc #0                  ; C is set
.mark
        sta mark
        lda #OVER
        sta gState
        lda #SND_LOST           ; and fire waits for the sound to finish
        cpy #0
        beq Snd2
        lda #SND_OUT
                                ; and into Snd2
; Snd: channel 0 plays A, whose low four bits are the tone and low five the
; pitch, as one fading note. Snd2: twice over. SndX: for X frames. Keeps A and Y.
Snd2
        ldx #31
        .byte $2C               ; bit abs: steps over Snd's ldx. It reads SWCHB
Snd
        ldx #15
SndX
        sta AUDC0
        sta AUDF0
        stx snd0
        rts
.again
        lda #SND_LOST
        jsr Snd2
        lda safeCell
        and #$0F
        sta shaft
        lda safeCell
        lsr
        lsr
        lsr
        lsr
        tay
        and #$0C
        sta top
        tya
        and #3
        sta lvl
        tax
        lda FloorG,x
        sta climbG
        lda safeX
        sta climbX
        lda #WALK
        sta mode
        jmp SetBuild
ToSwitch
        jmp Switch

; UpLevel: a level climbed, on a ladder or a rope. With the shovel the ping
; sounds on every one: nearer the hatch, so two notes. Ends with N clear.
UpLevel
        dec lvl
        bit flags
        bpl .noPing
        jmp Ping
.noPing
        rts

; ---- on a ladder -----------------------------------------------------------
; His cell is the one the ladder stands in. Its top is the floor above.
        SUBROUTINE
Ladder
        lda frameCnt            ; a pair every second frame
        lsr
        bcs .rts
        lda SWCHA
        and #$10
        bne .notU
        lda FloorG,x
        sec
        sbc #21
        cmp climbG
        beq .top                ; still on the floor he came down from
        dec climbG
        cmp climbG
        bne Switch
.top
        jsr UpLevel             ; onto the floor above. N is clear after it
        bpl .walk
.notU
        lda SWCHA
        and #$20
        bne .rts
        lda climbG
        cmp FloorG,x
        beq .walk
        inc climbG
        lda climbG
        cmp FloorG,x
        bne Switch
.walk
        lda #WALK
        sta mode
        beq Switch
.rts
        rts

; Switch: through the top or the bottom of the screen, to the next one. He
; can be part of the way off either: the screens change when his boots are
; above pair 5 or below pair 92.
        SUBROUTINE
Switch
        lda climbG
        cmp #5
        bcs .notTop
        lda top
        beq .rts                ; the first screen has nothing above it
        sec
        sbc #4
        sta top
        lda climbG
        clc
        adc #84
        sta climbG
        lda lvl
        clc
        adc #4
        bne .changed
.notTop
        cmp #93
        bcc .rts
        sbc #84
        sta climbG
        lda top
        clc
        adc #4
        sta top
        lda lvl
        sec
        sbc #4
.changed
        sta lvl
                                ; into NewScreen
; NewScreen: another screen: the ping says how far there is to go.
NewScreen
        jsr Ping
        jmp SetBuild
.rts
        rts

; ---- on a rope --------------------------------------------------------------
; A rope hangs in a hole from the floor it was hung at, its lip, down through
; any holes under it to the first floor that is not one, its foot. His cell
; is the one whose floor is next below his boots, or level with them.
        SUBROUTINE
Rope
        lda climbG
        cmp FloorG,x
        bne .move
        lda SWCHA               ; level with a floor: the stick to a side steps off
        bmi .notR
        lda ropeX
        clc
        adc #9                  ; the hole's far edge
        cmp #X_MAX+1
        bcc .off
        lda #X_MAX
        bne .off
.notR
        asl
        bmi .move
        lda ropeX
        sec
        sbc #15                 ; eight left of the hole
        cmp #X_MIN
        bcs .off
        lda #X_MIN
.off
        sta climbX
        bne .walk
.move
        lda frameCnt            ; a pair every second frame
        lsr
        bcs .rts
        lda SWCHA
        and #$10
        bne .notU
        lda climbG
        cmp FloorG,x
        bne .up
        lda info,x              ; level with a floor: is there rope above it?
        and #2
        beq .rts
.up
        lda top                 ; the hatch: as high as its rope goes
        ora lvl
        bne .climb
        lda climbG
        cmp #HATCH_G+1
        bcs .climb
        bit flags               ; with the shovel, out
        bpl .rts
        lda #1
        jmp End
.climb
        dec climbG
        lda FloorG,x
        sec
        sbc #21
        cmp climbG
        bne .switch
        jsr UpLevel             ; level with the floor above
.switch
        jmp Switch
.notU
        lda SWCHA
        and #$20
        bne .rts
        lda climbG
        cmp FloorG,x
        bne .down
        lda ledge+1,x           ; level with a floor: a hole in it, or the rope's foot
        and holeL
        beq .walk
        inc lvl
        inx
.down
        inc climbG
        lda climbG
        cmp FloorG,x
        bne .switch
        cpx #4
        bcs .switch
        lda ledge+1,x
        and holeL
        bne .switch
.walk
        lda #WALK
        sta mode
.rts
        rts

; ---- the cave --------------------------------------------------------------
; Hash: A = a cell's byte, X = 0 or 1 for the constant -> A, eight bits.
; Shifts, adds and exclusive-ors: the model's hash8(). Keeps Y.
        SUBROUTINE
Hash
        sta hC
        eor HashK,x
        sta hT
        asl
        asl
        clc
        adc hT                  ; times 5
        clc
        adc #$35
        sta hT
        lsr
        lsr
        lsr
        lsr
        eor hT
        sta hT
        asl
        asl
        clc
        adc hT
        clc
        adc hC
        sta hT
        lsr
        lsr
        lsr
        eor hT
        rts

; Floor: Y = a level, from -1 to 15, in this shaft -> A = SEALED, LADDER or
; HOLE, and hF = the cell's first hash. Keeps Y. A hole in the top level of
; a screen is sealed if the floor above it has a hole: a drop off the bottom
; of a screen is never onto another.
        SUBROUTINE
Floor
        jsr .raw
        cmp #HOLE
        bne .rts
        tya
        and #3
        bne .hole
        lda hF
        sta hG
        dey
        jsr .raw
        iny
        tax
        lda hG
        sta hF
        cpx #HOLE
        beq .sealed
.hole
        lda #HOLE
.rts
        rts
.raw
        cpy #16
        bcs .out
        tya
        asl
        asl
        asl
        asl
        ora shaft
        ldx #0
        jsr Hash
        sta hF
        cpy #15
        beq .sealed             ; the cave's floor
        and #3
        tax
        lda Floors,x
        rts
.out
        cpy #$FF                ; above the cave: the hatch, over its shaft alone
        bne .sealed
        lda shaft
        cmp #START_SHAFT
        beq .hole
.sealed
        lda #SEALED
        rts

; ThingX: A = a cell's second hash -> A = where across its thing is: 6 to 48
; into the half of the floor that has no hole. Odd shafts have the hole on
; the right.
        SUBROUTINE
ThingX
        and #7
        sta hT
        asl
        clc
        adc hT
        asl                     ; times 6
        clc
        adc #22
        tay
        lda shaft
        lsr
        tya
        bcs .left
        adc #64
.left
        rts

; BuildScreen: the screen's bytes, from the cells on it. The model's screen().
; It runs on a frame with no picture.
        SUBROUTINE
BuildScreen
        lda #0
        sta rot
        sta building
        sta lips
        sta roped
        ldx nHung               ; the ropes hung in this shaft: bit j is level top - 4 + j
        beq .hatch
.lip
        lda hung-1,x
        eor shaft
        and #$0F
        bne .nextLip
        lda hung-1,x
        lsr
        lsr
        lsr
        lsr
        sec
        sbc top
        clc
        adc #4
        cmp #8
        bcs .nextLip
        tay
        lda lips
        ora Bit,y
        sta lips
.nextLip
        dex
        bne .lip
.hatch
        lda top                 ; and the diggers', from the hatch: level -1
        bne .above
        lda shaft
        cmp #START_SHAFT
        bne .above
        lda lips
        ora #%00001000
        sta lips
.above
        lda lips                ; a rope from the screen above, through the holes
        and #$0F                ; that end at this one's ceiling
        beq .ledges
        ldx #3
        ldy top
.up
        dey
        stx bK
        jsr Floor
        ldx bK
        cmp #HOLE
        bne .ledges
        lda lips
        and Bit,x
        ora roped
        sta roped
        dex
        bpl .up

.ledges
        ldx #0
.ledge                          ; ledge X is the floor of level top + X - 1
        stx bK
        txa
        clc
        adc top
        tay
        dey
        jsr Floor
        sta fK
        ldx bK
        ldy #0
        cmp #HOLE
        bne .solid
        ldy shaft
        lda HoleLedge,y
        tay
        lda lips                ; a rope hung at this hole?
        and Bit+3,x
        beq .keep
        sta roped
        bne .keep
.solid
        sty roped
.keep
        sty ledge,x
        lda roped
        beq .noRope
        lda #2
.noRope
        sta info,x
        txa
        bne .cell
        jmp .nextLedge          ; the ceiling's cell is in the screen above

        ; That floor's cell is band X - 1. Its right wall:
.cell
        lda shaft
        cmp #15
        beq .closedR
        lda hF
        and #4
        bne .openR
.closedR
        lda info-1,x
        ora #$30
        sta info-1,x
.openR
        txa                     ; its byte
        clc
        adc top
        sec
        sbc #1
        asl
        asl
        asl
        asl
        ora shaft
        sta cB
        ldx #1
        jsr Hash
        sta hG                  ; its second hash
        jsr ThingX
        ldx bK
        sta objX-1,x
        lda prevF               ; its thing: a ladder up, if its ceiling has one
        cmp #LADDER
        bne .notLadder
        lda #K_LADDER
        bne .thing
.notLadder
        ldy #0                  ; the shovel, in one cell
        bit flags
        bvc .normal
        iny
.normal
        lda cB
        cmp ShovelCell,y
        bne .hashed
        bit flags               ; unless he has it
        bmi .none
        lda #K_SHOVEL
        bne .thing
.hashed
        lda hF
        lsr
        lsr
        lsr
        and #7
        tay
        lda Things,y
        cmp #K_ROTTEN
        bne .notRotten
        ldy fK                  ; a rotten patch: not with a ladder down through it,
        dey
        beq .none
        ldy cB                  ; nor in the cave's floor
        cpy #$F0
        bcs .none
        ldy shaft               ; its stones in the middle of the place across the
        lda HoleX,y             ; hole is at, in the other half
        eor #$40
        adc #4                  ; C is clear
        ldx bK
        sta objX-1,x
        lda #K_ROTTEN
        bne .thing
.notRotten
        cmp #K_COIL
        bne .thing
        bit hG                  ; a coil only with the second hash's top bit,
        bpl .none
        lda hG                  ; and only if it has not been taken
        lsr
        lsr
        and #31
        jsr CoilBit
        and coils,y
        bne .none
        lda #K_COIL
        bne .thing
.none
        lda #0
.thing
        ldx bK
        sta kind-1,x
.nextLedge
        lda fK
        sta prevF
        ldx bK
        inx
        cpx #BANDS+1
        beq .walls
        jmp .ledge

.walls
        ldx #BANDS-1            ; the left walls: the right walls of the cells to the left
.left
        stx bK
        lda shaft
        beq .closedL
        txa
        clc
        adc top
        asl
        asl
        asl
        asl
        ora shaft
        sec
        sbc #1
        ldx #0
        jsr Hash
        and #4
        bne .openL
.closedL
        ldx bK
        lda info,x
        ora #$C0
        sta info,x
.openL
        ldx bK
        dex
        bpl .left

        lda #0                  ; a ladder down through the bottom floor shows in it
        sta kind+BANDS
        lda fK
        cmp #LADDER
        bne .rope
        lda #K_LADDER
        sta kind+BANDS
        lda top
        clc
        adc #4
        asl
        asl
        asl
        asl
        ora shaft
        ldx #1
        jsr Hash
        jsr ThingX
        sta objX+BANDS
.rope
        ldy shaft
        lda HoleLedge,y
        sta holeL
        lda HoleX,y
        clc
        adc #7
        sta ropeX
        lda gState              ; the title: the shovel beside him, what the game is for
        lsr
        bcc .notTitle           ; WAIT is the only state with bit 0
        lda #K_SHOVEL
        sta kind
        lda #TITLE_X
        sta objX
.notTitle
        rts
