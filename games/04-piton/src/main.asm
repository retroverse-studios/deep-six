; Piton. Deep Six No. 4.
;
; Milestone M3: the physics model's climber in one test room. Walk,
; throw, stand tied on, swing, climb, let go, land, die and stand again. The
; room's sides lead back into it; M4 puts the next chamber there.
;
; Built with ROPETEST defined (make sweep), it is M1's test instead: no
; physics, and the rope between two test points that move through the
; screen, every 64 frames or every frame while fire is held. Their counters
; step the top x by 37 mod 140 plus 10, at pair 4 or 8, and the bottom x by
; 53 mod 140 plus 10, at pair 20 to 75, with the climber hanging from it.
;
; The status strip, at the bottom since M1 (decision 20):
;   character 0   the game number, 1 to 4, chosen with SELECT
;   character 1   a pip while the left difficulty switch is at A
;   characters 2 to 5   seconds since RESET, in decimal
;
; RESET clears every byte of RAM except `variation`. See decision 19.
;
; Build with `make` in games/04-piton.

        processor 6502
        include "vcs.h"
OVERSCAN_TIM    = 34            ; the strip ends overscan's first line at about cycle 40
        include "frame.inc"

COL_TEXT        = $0E           ; white
COL_CLIMBER     = $1C           ; yellow
COL_CREATURE    = $0A           ; grey
MB_ADJ          = 1             ; missiles and ball: one pixel right of a player's x. See pos.inc

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series: game number - 1
frameCnt        ds 1
secLo           ds 1            ; BCD seconds, two digits
secHi           ds 1            ; and two more
swPrev          ds 1            ; switches.inc
swNew           ds 1            ; this frame's presses, for overscan
T48Ptr          ds 12           ; text48.inc
T48Line         ds 1
T48Tmp          ds 1
; physics.inc's scratch shares Text48's bytes: the physics runs in overscan,
; after the strip, and Text48's are made again in vertical blank.
p0              = T48Ptr
p1              = T48Ptr+1
p2              = T48Ptr+2
ma              = T48Ptr+3      ; 2 bytes
mb              = T48Ptr+5
sgn             = T48Ptr+6
t0              = T48Ptr+7
t1              = T48Ptr+8
t2              = T48Ptr+9
t3              = T48Ptr+10
vTmp            = T48Ptr+11     ; 2 bytes, to T48Line
; the kernel's inputs
gfx0            ds 2            ; climber
mask0           ds 2
gfx1            ds 2            ; creature
mask1           ds 2
ropeAcc         ds 1
ropeFrac        ds 1
ropeHmA         ds 1
ropeHmB         ds 1
ropeBot         ds 1
ropeSpan        ds 1
m0y             ds 1            ; Y of the pair each missile shows on, $FF for none
m1y             ds 1
bg              ds 1
roofPF0         ds 4
roofPF1         ds 4
roofPF2         ds 4
floorPF0        ds 1
floorPF1        ds 1
floorPF2        ds 1
pitCol          ds 1
; rope.inc
ropeTopX        ds 1
ropeTopP        ds 1
ropeBotX        ds 1
ropeBotP        ds 1
ballX           ds 1
ballSize        ds 1
ropeDy          ds 1
ropeLeft        ds 1
ropeWhole       ds 1
ropeHalf        ds 1
ropeOffLo       ds 1
ropeOffHi       ds 1
; math.inc
mulLo           ds 1
mulHi           ds 1
mulTmp          ds 1
divisor         ds 1
; objects
climbX          ds 1
climbP          ds 1            ; pair of the climber's top row, from the top
creatX          ds 1
creatP          ds 1
m0x             ds 1
m1x             ds 1
        IFCONST ROPETEST
testTop         ds 1            ; M1's test: counters for the test points
testBot         ds 1
testBotP        ds 1
testStep        ds 1
        ELSE
; the climber: physics.inc, and the model's State
pMode           ds 1
cxLo            ds 1
cxHi            ds 1
cyLo            ds 1
cyHi            ds 1
vxLo            ds 1
vxHi            ds 1
vyLo            ds 1
vyHi            ds 1
facing          ds 1
ancX            ds 1
ancY            ds 1
ropeL           ds 1
angLo           ds 1
angHi           ds 1
wLo             ds 1
wHi             ds 1
pDir            ds 1
pxLo            ds 1
pxHi            ds 1
pyLo            ds 1
pyHi            ds 1
tick            ds 1
firePrev        ds 1
deadTime        ds 1
stick           ds 1
press           ds 1
sinM            ds 1            ; 127 |sin(angle)|, kept by PlaceOnRope
roomSeed        ds 1            ; the room byte, rand.inc's LFSR
roomChange      ds 1            ; 1 or -1: a side was crossed, build the next room
        ENDIF
RamEnd
        IFNCONST ROPETEST
        IF cyHi != cxLo + 3 || pyHi != pxLo + 3
            ECHO "the throw copies x and y as four bytes in a row"
            ERR
        ENDIF
        ENDIF

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

; PAGE_FITS: what came before stops short of the page at {1}, so the
; ALIGN 256 after it does not skip a page.
        MAC PAGE_FITS
        IF * > {1}
            ECHO "a gap filler runs past", {1}
            ERR
        ENDIF
        ENDM

; The four blocks that must each sit inside one page come first, from
; $F000, each topped up with routines that have no page rule of their own.
; The rest of the code follows them with no gaps.
        include "kernel.inc"    ; $F000: line 40, the roof and the cave
        include "pos.inc"
        IFNCONST ROPETEST
        include "fill0.inc"     ; the physics' smallest helpers fill the gaps
        ENDIF
        PAGE_FITS $F100

        ALIGN 256
        include "kernel2.inc"   ; $F100: the floor, the pit, line 219, the strip
        IFNCONST ROPETEST
        include "fill1.inc"
        ENDIF
        PAGE_FITS $F200

        ALIGN 256
        include "text48.inc"    ; $F200: Text48's loops and the font
        include "font.inc"
        IFNCONST ROPETEST
        include "fill2.inc"
        ENDIF
        PAGE_FITS $F300

        ALIGN 256
        include "gfx.inc"       ; $F300: everything the kernel reads

Reset
        COLD_START
        jsr NewScene
        IFCONST ROPETEST
        jsr FrameSetup          ; M1's order: the picture is made in overscan
        ENDIF

; Each frame: vertical blank draws up the picture of the state overscan
; left, and overscan reads the switches and moves the climber. So the
; picture shows the climber as it is.
MainLoop
        FRAME_START

        jsr ReadSwitches        ; SELECT and the clock here; RESET is acted
        sta swNew               ; on in overscan, where the climber moves
        and #%10
        beq .switchesDone
        lda variation
        clc
        adc #1
        and #3
        sta variation
.switchesDone

        inc frameCnt            ; the clock
        lda frameCnt
        cmp #60
        bcc .sameSecond
        lda #0
        sta frameCnt
        sed
        sec
        lda secLo
        adc #0
        sta secLo
        lda secHi
        adc #0
        sta secHi
        cld
.sameSecond

        ldx variation           ; the six characters
        inx
        stx T48Ptr
        lda #GLYPH_BLANK
        bit SWCHB
        bvc .noPip
        lda #GLYPH_PIP
.noPip
        sta T48Ptr+2
        lda secHi
        ldx #4
        jsr T48Bcd
        lda secLo
        ldx #8
        jsr T48Bcd
        jsr T48Prep
        IFNCONST ROPETEST
        jsr FrameSetup          ; the rope and the pointers
        ENDIF
        jsr PlaceObjects        ; the five objects

        VBLANK_END              ; line 40, A = 0
        jmp Kernel              ; lines 40 to 231
KernelDone
        OVERSCAN_START          ; line 232

        lsr swNew               ; C = RESET pressed
        bcc .noReset
        ldy variation           ; RESET: everything afresh, and nothing moves
        ldx #RamEnd-$80-1       ; this frame
        lda #0
.clear
        sta $80,x
        dex
        bpl .clear
        sty variation
        lda #%11                ; switches still held count as seen
        sta swPrev
        jsr NewScene
        jmp .frameDone
.noReset
        IFNCONST ROPETEST
        jsr Physics             ; one frame of the climber
        ENDIF
.frameDone
        IFCONST ROPETEST
        jsr FrameSetup          ; M1's order, which its tests were written for
        ENDIF
        OVERSCAN_END
        jmp MainLoop

; ---------------------------------------------------------------------
; The picture is made in two parts, both in vertical blank, after the
; last frame's status strip moved both players:
;   FrameSetup: the climber's picture, the rope, the pointers.
;   PlaceObjects: the five objects' positions, which take six lines, and
;     the registers the kernel expects.
        SUBROUTINE
FrameSetup
        IFCONST ROPETEST
        inc testStep            ; the test pattern
        bit INPT4
        bpl .step               ; fire held: a step every frame
        lda testStep
        and #63
        bne .noStep
.step
        jsr TestStep
.noStep
        ELSE
        lda ancX                ; the rope, while it is held
        sta ropeTopX
        lda ancY
        sta ropeTopP
        lda roomChange
        bne .off                ; between rooms: no climber, no rope
        lda cxHi
        sta ropeBotX
        cmp #160
        bcs .off                ; hands past a side: no climber, no rope
        sec                     ; the climber: hands at its column 3
        sbc #CLIMBER_HANDS
        bcs .cx
        adc #160
.cx
        sta climbX
        lda cyHi
        sta climbP
        ldx pMode
        cpx #ROPE
        beq .rope
        cpx #TIED
        beq .rope
.noRope
        lda ancY                ; no rope: no span
.rope
        sta ropeBotP
        jmp .placed
.off
        lda #0
        sta climbX
        sta ropeBotX
        lda #89                 ; pair 89 is off the screen
        sta climbP
        bne .noRope
.placed
        ENDIF
        lda frameCnt            ; the pit's colour cycles
        lsr
        lsr
        and #7
        ora #$40
        sta pitCol

        jsr RopeSetup
        jmp SetPointers

        SUBROUTINE
PlaceObjects
        lda climbX              ; place the five objects: five lines
        ldx #0
        jsr PosObject
        lda creatX
        ldx #1
        jsr PosObject
        lda m0x
        ldx #2
        jsr PosMB
        lda m1x
        ldx #3
        jsr PosMB
        lda ballX
        ldx #4
        jsr PosMB
        sta WSYNC
        sta HMOVE               ; 3
        lda #1                  ; 5
        sta VDELP0              ; 8
        sta VDELBL              ; 11
        ora ballSize            ; 14  reflected playfield, ball width
        ora #%00000100          ; 16  playfield and ball in front of the objects
        sta CTRLPF              ; 19
        lda #COL_CLIMBER        ; 21
        sta COLUP0              ; 24
        lda #COL_CREATURE       ; 26
        sta COLUP1              ; 29
        sta HMCLR               ; 32  24 cycles after HMOVE

        lda #0                  ; the screen starts black
        sta COLUBK
        sta PF0
        sta PF1
        sta PF2
        ldy #88                 ; the first pair's climber and rope, ahead of time
        lda (gfx0),y
        and (mask0),y
        sta GRP0
        tya
        sec
        sbc ropeBot
        cmp ropeSpan
        lda #$FF
        adc #0
        sta ENABL
        lda #$88                ; CaveBg for Y = 72
        sta bg

        rts

; ---------------------------------------------------------------------
; PosMB: PosObject for a missile or the ball, which the TIA draws one pixel
; left of where the same strobe puts a player.
        SUBROUTINE
PosMB
        clc
        adc #MB_ADJ
        cmp #160
        bcc .ok
        sbc #160
.ok
        jmp PosObject

; NewScene: the climber's start, with room $01 to be built next frame; or,
; for M1's test, the fixed roof and floor and the test pattern's start.
        SUBROUTINE
NewScene
        IFCONST ROPETEST
        ldx #15
.copy
        lda SceneInit,x
        sta roofPF0,x
        dex
        bpl .copy
        ENDIF
        lda #110
        sta creatX
        lda #70
        sta m1x
        IFNCONST ROPETEST
        lda #89                 ; no creature yet: pair 89 is off the screen
        sta creatP
        lda #START_ROOM_BACK    ; the model's new_game(): one room back from
        sta roomSeed            ; the first with a change pending, so the
        lda #1                  ; first frame builds it like any other
        sta roomChange
        jsr StartClimber        ; standing on the left ledge, facing right,
        lda #40                 ; a 40-pair rope
        sta ropeL
        rts
        ELSE
        lda #40
        sta creatP
                                ; fall into TestStep
; TestStep: the next pair of test points.
        SUBROUTINE
TestStep
        lda testTop
        clc
        adc #37
        cmp #140
        bcc .t1
        sbc #140
.t1
        sta testTop
        clc
        adc #10
        sta ropeTopX
        sta m0x                 ; the piton sits at the anchor
        lda testStep
        and #1
        asl
        asl
        adc #4
        sta ropeTopP            ; 4 or 8
        lda testBot
        clc
        adc #53
        cmp #140
        bcc .t2
        sbc #140
.t2
        sta testBot
        clc
        adc #10
        sta ropeBotX
        sec
        sbc #CLIMBER_HANDS
        sta climbX
        lda testBotP
        clc
        adc #13
        cmp #56
        bcc .t3
        sbc #56
.t3
        sta testBotP
        clc
        adc #20
        sta ropeBotP
        sta climbP
        rts
        ENDIF

; SetPointers: the climber's and the creature's gfx and mask pointers,
; and the two missiles' pairs.
        SUBROUTINE
SetPointers
        lda climbP              ; yTop = 88 - pair
        ldx #0
        jsr .one
        lda creatP
        ldx #4
        jsr .one
        IFCONST ROPETEST
        lda testStep            ; the drip falls through the cave
        and #31
        eor #$FF
        clc
        adc #88-20+1            ; Y = 68 - (step mod 32)
        sta m1y
        lda #88                 ; the piton, one pair under the anchor
        sec
        sbc ropeTopP
        sta m0y
        rts
        ELSE
        lda #$FF                ; no drip in M3
        sta m1y
        lda pDir                ; the piton: in flight, or at the anchor while
        beq .noFlight           ; the rope is held
        lda pxHi
        sta m0x
        lda pyHi
        jmp .m0
.noFlight
        ldx pMode
        cpx #ROPE
        beq .anchor
        cpx #TIED
        bne .noPiton
.anchor
        lda ancX
        sta m0x
        lda ancY
.m0
        cmp #89                 ; a pair on the screen: Y = 88 - pair
        bcs .noPiton
        eor #$FF
        sec
        adc #88
        sta m0y
        rts
.noPiton
        lda #$FF
        sta m0y
        rts
        ENDIF
.one                            ; A = pair of the top row, X = 0 climber, 4 creature
        eor #$FF
        sec
        adc #88                 ; yTop = 88 - pair
.hidden
        sta mulTmp
        lda #<(MaskTab+98)      ; mask = MaskTab + 98 - yTop
        sec
        sbc mulTmp
        sta mask0,x
        lda #>MaskTab
        sta mask0+1,x
        lda SpriteLo,x          ; gfx = sprite + 9 - yTop
        IFNCONST ROPETEST
        cpx #0
        bne .notClimber
        jsr StepPose
.notClimber
        ENDIF
        sec
        sbc mulTmp
        sta gfx0,x
        lda SpriteHi,x
        sbc #0
        sta gfx0+1,x
        rts

        IFNCONST ROPETEST
; StepPose: A = the climber's low byte, moved on to ClimberStride while walking
; on the second half of every 8 pixels: a two-pose walk, from x, no RAM.
        SUBROUTINE
StepPose
        ldy pMode               ; standing, free or tied on
        beq .ground
        cpy #TIED
        bne .rts
.ground
        ldy vxHi                ; and walking this frame
        beq .rts
        tay
        lda cxHi
        and #4
        beq .same
        tya
        clc
        adc #ClimberStride-Climber
        rts
.same
        tya
.rts
        rts
        ENDIF

SpriteLo        .byte <(Climber+9), 0, 0, 0, <(Bat+9)     ; the top row: sprites are stored
SpriteHi        .byte >(Climber+9), 0, 0, 0, >(Bat+9)     ; bottom row first

        IFCONST ROPETEST
SceneInit                       ; roofPF0[4] roofPF1[4] roofPF2[4], floor PF0-2, spare
        .byte $F0, $F0, $F0, $F0
        .byte $FF, $FF, $F0, $80
        .byte $FF, $3F, $01, $00
        .byte $F0, $FF, $03, $00
        ENDIF

; ---------------------------------------------------------------------
        include "rope.inc"
        include "math.inc"      ; Mul8, then Div16
        include "switches.inc"
        IFNCONST ROPETEST
        include "physics.inc"
        include "rand.inc"
        ENDIF
        include "tables.inc"    ; made from the model: constants and tables, last,
                                ; so that changing them moves no code

CodeEnd
        ECHO "ROM bytes free:", [$FFFA - CodeEnd]d
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
