; Piton. Deep Six No. 4.
;
; Milestone M1: the Cave kernel. A fixed roof and floor, the climber, a
; creature, both missiles, and a rope between two test points that move
; through the screen. No physics yet: that is M2 and M3.
;
; The test points come from three counters stepped once a test step:
;   the rope's top    x steps by 37 mod 140, plus 10; pair 4 or 8
;   the rope's bottom x steps by 53 mod 140, plus 10; pair 20 to 75
;   the climber hangs from the bottom point, hands on it
; A test step comes every 64 frames, or every frame while fire is held,
; which is how tools/rope_sweep.py drives it.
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
T48Ptr          ds 12           ; text48.inc
T48Line         ds 1
T48Tmp          ds 1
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
; the M1 test pattern
testTop         ds 1            ; counters for the test points
testBot         ds 1
testBotP        ds 1
testStep        ds 1
RamEnd

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

; The four blocks that must each sit inside one page come first, from
; $F000, each topped up with routines that have no page rule of their own.
; The rest of the code follows them with no gaps.
        include "kernel.inc"    ; $F000: line 40, the roof and the cave
        include "pos.inc"
        include "math.inc"      ; Mul8, then Div16

        ALIGN 256
        include "kernel2.inc"   ; $F100: the floor, the pit, line 219, the strip

        ALIGN 256
        include "text48.inc"    ; $F200: Text48's loops and the font
        include "font.inc"

        ALIGN 256
        include "gfx.inc"       ; $F300: everything the kernel reads

Reset
        COLD_START
        jsr NewScene
        jsr FrameSetup
        jsr PlaceObjects

MainLoop
        FRAME_START

        jsr ReadSwitches
        lsr                     ; C = RESET pressed
        bcc .noReset
        ldy variation
        ldx #RamEnd-$80-1
        lda #0
.clear
        sta $80,x
        dex
        bpl .clear
        sty variation
        lda #%11                ; switches still held count as seen
        sta swPrev
        jsr NewScene
        jmp .switchesDone
.noReset
        lsr                     ; C = SELECT pressed
        bcc .switchesDone
        lda variation
        adc #0                  ; C is set: + 1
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
        jsr PlaceObjects

        VBLANK_END              ; line 40, A = 0
        jmp Kernel              ; lines 40 to 231
KernelDone
        OVERSCAN_START          ; line 232
        jsr FrameSetup          ; next frame's picture
        OVERSCAN_END
        jmp MainLoop

; ---------------------------------------------------------------------
; The next frame's picture is made in two parts, both after the status
; strip, which moves both players:
;   FrameSetup, in overscan: the test pattern, the rope, the pointers.
;   PlaceObjects, in vertical blank: the five objects' positions, which take
;     six lines, and the registers the kernel expects.
; Both also run once at power-on.
        SUBROUTINE
FrameSetup
        inc testStep            ; the test pattern
        bit INPT4
        bpl .step               ; fire held: a step every frame
        lda testStep
        and #63
        bne .noStep
.step
        jsr TestStep
.noStep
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

; NewScene: the fixed roof and floor, and the test pattern's start.
        SUBROUTINE
NewScene
        ldx #15
.copy
        lda SceneInit,x
        sta roofPF0,x
        dex
        bpl .copy
        lda #110
        sta creatX
        lda #40
        sta creatP
        lda #70
        sta m1x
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
        clc
        adc #9
        sta gfx0,x
        lda SpriteHi,x
        adc #0
        sta gfx0+1,x
        lda gfx0,x
        sec
        sbc mulTmp
        sta gfx0,x
        bcs .done
        dec gfx0+1,x
.done
        rts

SpriteLo        .byte <Climber, 0, 0, 0, <Bat
SpriteHi        .byte >Climber, 0, 0, 0, >Bat

SceneInit                       ; roofPF0[4] roofPF1[4] roofPF2[4], floor PF0-2, spare
        .byte $F0, $F0, $F0, $F0
        .byte $FF, $FF, $F0, $80
        .byte $FF, $3F, $01, $00
        .byte $F0, $FF, $03, $00

; ---------------------------------------------------------------------
        include "rope.inc"
        include "switches.inc"

CodeEnd
        ECHO "ROM bytes free:", [$FFFA - CodeEnd]d
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
