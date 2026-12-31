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
; While waiting for a run, before one starts, the series' title card
; (shared/title.inc) takes turns with the waiting screen, about two seconds
; each: the card first at power-on, the waiting screen first after SELECT.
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
COL_LANTERN     = $2C           ; the lantern, lit: on the title card and at the rail end
MB_ADJ          = 1             ; missiles and ball: one pixel right of a player's x. See pos.inc

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series: game number - 1
swPrev          ds 1            ; switches.inc
swNew           ds 1            ; this frame's presses, for overscan
ClearFrom                       ; RESET and SELECT clear from here up, and mark
frameCnt        ds 1
secLo           ds 1            ; BCD seconds, two digits
secHi           ds 1            ; and two more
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
; rope.inc's working bytes share Text48's too: they are used in vertical
; blank before PlaceObjects, and Text48's are made after it. Not in M1's
; test, where the rope's end points are the test pattern's own state.
        IFCONST ROPETEST
ropeTopX        ds 1
ropeTopP        ds 1
ropeBotX        ds 1
ropeBotP        ds 1
ballSize        ds 1
ropeLeft        ds 1
ropeWhole       ds 1
ropeOffLo       ds 1
ropeOffHi       ds 1
        ELSE
ropeTopX        = T48Ptr
ropeTopP        = T48Ptr+1
ropeBotX        = T48Ptr+2
ropeBotP        = T48Ptr+3
ballSize        = T48Ptr+5
ropeLeft        = T48Ptr+6
ropeWhole       = T48Ptr+7
ropeOffLo       = T48Ptr+8
ropeOffHi       = T48Ptr+9
        ENDIF
; math.inc
mulLo           ds 1
mulHi           ds 1
mulTmp          ds 1
divisor         ds 1
; objects: the five x's in PosObject's order, for PlaceObjects' loop
climbX          ds 1
creatX          ds 1
m0x             ds 1
m1x             ds 1
ballX           ds 1            ; rope.inc's
climbP          ds 1            ; pair of the climber's top row, from the top
creatP          ds 1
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
; the run
gState          ds 1            ; PLAY 0, WAIT 1, OVER $80: the kernel reads it
lives           ds 1
relics          ds 1            ; BCD
relicBits       ds 4            ; bit n: relic n is collected
roomIndex       ds 1            ; rooms from the first, 0 to 254, going right
echoIndex       ds 1            ; the echo's room
entry           ds 1            ; 1 or -1: this room was entered going right or left
hazard          ds 1            ; bit 7 a bat, bit 6 a drip; 0 in a quiet room
snd0            ds 1            ; sound: each channel's count. Its low four bits
snd1            ds 1            ; are the volume
cardCnt         ds 1            ; frames spent waiting: the title card while bit 7 is clear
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
        include "fill0.inc"     ; the smallest helpers fill the gaps
        ENDIF
        include "switches.inc"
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
; The title card's name, PITON, as four more glyphs straight after the
; font: codes 12 to 15, with a blank either side. Soundings' letters: 4
; pixels wide, the I one and the T five, a pixel apart. Rows bottom first.
GLYPH_LOGO      = 12
Logo
        .byte $04,$04,$07,$04,$07   ; P
        .byte $22,$22,$22,$A2,$2F   ; P, I, T
        .byte $19,$25,$25,$25,$99   ; T, O, N
        .byte $20,$20,$60,$A0,$20   ; N
; The ending's words, THE RAILS, where Rail Ghost begins: codes 16 to 21,
; in the series' narrow letters (shared/tools/end_words.py). Code 16 is
; blank, and is the name's blank on the right as well.
GLYPH_END       = 17
        .byte $00,$00,$00,$00,$00
        .byte $4A,$4A,$4E,$4A,$EA
        .byte $E0,$80,$C0,$80,$E0
        .byte $AA,$AA,$CE,$AA,$C4
        .byte $4E,$48,$48,$48,$48
        .byte $C0,$20,$40,$80,$60
LogoEnd
        SAME_PAGE Font, LogoEnd-1
        ENDIF
        PAGE_FITS $F300

        ALIGN 256
        include "gfx.inc"       ; $F300: everything the kernel reads

Reset
        COLD_START
        jsr NewScene
        IFCONST ROPETEST
        jsr FrameSetup          ; M1's order: the picture is made in overscan
        ELSE
        lda #WAIT               ; power-on waits for RESET (the model's power_on)
        sta gState
        ENDIF

; Each frame: vertical blank draws up the picture of the state overscan
; left, and overscan reads the switches and moves the climber. So the
; picture shows the climber as it is.
MainLoop
        FRAME_START

        jsr ReadSwitches        ; read here, acted on in overscan, where the
        sta swNew               ; climber moves
        IFNCONST ROPETEST
        ldx #1                  ; sound: each channel's count runs down, and
.snd                            ; its low four bits are the volume. 15 fades
        ldy snd0,x              ; once and 31 twice
        beq .silent
        dey
        sty snd0,x
.silent
        sty AUDV0,x
        dex
        bpl .snd
        ENDIF
        IFCONST ROPETEST
        and #%10
        beq .switchesDone
        lda variation           ; SELECT: the next game number
        clc
        adc #1
        and #3
        sta variation
.switchesDone
        ENDIF

        IFCONST ROPETEST
        inc frameCnt            ; M1's clock, counting up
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
        ELSE
        jsr FrameSetup          ; the rope and the pointers
        ENDIF
        jsr PlaceObjects        ; the five objects

        IFCONST ROPETEST
        ldx variation           ; M1's six characters, last: their bytes are
        inx                     ; the rope set-up's until PlaceObjects is done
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
        ELSE
        jsr Strip               ; the six characters, last: their bytes are the
                                ; rope set-up's until PlaceObjects is done. Strip
                                ; leaves Y at 3 or more
        lda gState              ; the title card: waiting, with the count's top
        beq .noCard             ; bit clear, with the piton Undercut hands on.
        ldx #GLYPH_LOGO+4       ; Or the ending: over, with the echo reached,
        ldy #<TitlePiton        ; and the lantern and THE RAILS. The words go
        lsr                     ; in Text48's pointers, and Y = 0 says so
        bcc .over               ; after VBLANK_END
        inc cardCnt             ; waiting: up one a frame
        bcs .count              ; C is set: WAIT
.over
        lda cardCnt             ; bit 0: End set it if the echo was reached
        lsr
        bcc .noCard
        ldx #GLYPH_END+4
        ldy #<Lantern
        dec cardCnt             ; down two a frame from 1: the run's last
        dec cardCnt             ; picture first, then the card, 64 frames each
.count
        bmi .noCard             ; Y is never 0 here: the relics are not at the
        sty mask1               ; start of a page. mask1 is the creature's,
        lda #>Lantern           ; made again before every picture
        sta mask1+1
        lda #GLYPH_BLANK        ; character 0 blank, then 5 to 1 from X down
        sta T48Ptr
        ldy #10
.name
        stx T48Ptr,y
        dex
        dey
        dey
        bne .name
.noCard
        ENDIF
        jsr T48Prep

        VBLANK_END              ; line 40, A = 0
        IFNCONST ROPETEST
        dey
        bmi .title
        ENDIF
        jmp Kernel              ; lines 40 to 231
        IFNCONST ROPETEST
.title
        jsr TitleCard           ; lines 40 to 230, and early in 231
        sta WSYNC               ; line 232
        ldx #6                  ; 31: overscan starts where the strip's does,
.late                           ; at 32. Nothing the kernel changes in RAM
        dex                     ; outlives the frame: PlaceObjects and RopeSetup
        bne .late               ; set bg and ropeAcc afresh
        ENDIF
KernelDone
        OVERSCAN_START          ; line 232

        IFCONST ROPETEST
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
        ELSE
        lda swNew               ; RESET or SELECT, newly pressed: a new game,
        beq .noReset            ; and nothing moves this frame
        and #%10
        beq .sameGame
        inc variation           ; SELECT: the next game number
        lda variation
        and #3
        sta variation
.sameGame
        ldx #RamEnd-ClearFrom-1
        lda #0
        sta mark
.clear
        sta ClearFrom,x
        dex
        bpl .clear
        jsr NewScene
        lsr swNew               ; RESET, or fire below: the run starts
        beq .frameDone
        lda #WAIT               ; SELECT: it waits for RESET or fire,
        sta gState
        lsr                     ; with the count at $80, so that the waiting
        ror cardCnt             ; screen shows first, with the game number
        bne .frameDone
        ENDIF
.noReset
        IFNCONST ROPETEST
        lda gState              ; nothing moves unless a run is on
        beq .run
        lda snd0                ; no run: fire starts one, as RESET does, once
        bne .idle               ; channel 0 is silent. A run that ends starts
        bit INPT4               ; a sound, so a press already on its way
        bpl .sameGame           ; cannot start the next one
.idle
        lda roomChange          ; but a room still to build is built
        beq .frameDone
        jsr ApplyChange
        jmp .frameDone
.run
        jsr Clock
        bcs .frameDone          ; the clock ran out
        jsr Physics             ; one frame of the climber
        jsr Objects             ; and what it touches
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
        sbc #CLIMBER_HANDS-1    ; the climber: hands at its column 3. C is clear
        bcs .cx
        adc #160
.cx
        sta climbX
        lda cyHi
        sta climbP
        jsr RopeHeld            ; keeps A
        bcc .rope
.noRope
        lda ancY                ; no rope: no span, and RopeSetup does not
.rope                           ; read ropeBotX
        sta ropeBotP
        ENDIF
        lda frameCnt            ; the pit's colour cycles
        lsr
        lsr
        and #7
        ora #$40
        sta pitCol

        jsr RopeSetup
        jmp SetPointers
        IFNCONST ROPETEST
.off
        lda #0
        sta climbX
        lda #89                 ; pair 89 is off the screen
        sta climbP
        bne .noRope
        ENDIF

        SUBROUTINE
        IF MB_ADJ != 1 || creatX != climbX+1 || m0x != climbX+2 || m1x != climbX+3 || ballX != climbX+4
            ECHO "PlaceObjects assumes MB_ADJ is 1 and the five x's in a row"
            ERR
        ENDIF
PlaceObjects
        ldx #4                  ; place the five objects, the ball first: five
.place                          ; lines. The TIA draws the missiles and the
        lda climbX,x            ; ball a pixel left of where the same strobe
        cpx #2                  ; puts a player: C set for them adds 1
        adc #0
        cmp #160
        bcc .x
        sbc #160
.x
        jsr PosObject           ; keeps X
        dex
        bpl .place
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
        IFCONST ROPETEST
        lda #COL_CREATURE       ; 26
        sta COLUP1              ; 29  in the game, Creature sets it
        ENDIF
        sta HMCLR               ; 27, 32 in M1's test: 24 cycles after HMOVE

        ldy #88                 ; the first pair's climber and rope, ahead of
                                ; time. The screen starts black: line 219 and
                                ; the title card leave COLUBK and PF0-2 at 0                 ; the first pair's climber and rope, ahead of time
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
        lda #$88                ; the cave's background for Y = 72, grey once
        IFNCONST ROPETEST
        eor gState              ; the run is over, as in the kernel
        ENDIF
        sta bg

        rts

; ---------------------------------------------------------------------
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
        IFCONST ROPETEST
        lda #110
        sta creatX
        lda #70
        sta m1x
        ENDIF
        IFNCONST ROPETEST
        ldx #$FF                ; no rock in flight
        stx m1y
        dex
        stx roomIndex           ; 254
        lda #START_ROOM_BACK    ; the model's new_game(): one room back from
        sta roomSeed            ; the first with a change pending, so the
        lda #1                  ; first frame builds it like any other
        sta roomChange
        sta entry
        lda #40                 ; a 40-pair rope
        sta ropeL
        lda #LIVES
        sta lives
        lda variation           ; the clock: 6 to 9 minutes by game number
        clc
        adc #6
        sta secHi
        lda #ECHO_NEAR          ; the echo: 32 rooms away, 64 with the left
        bit SWCHB               ; difficulty at A; right in games 1 and 3,
        bvc .near               ; left in 2 and 4
        lda #ECHO_FAR
.near
        tay
        lda variation
        lsr
        tya
        bcc .right
        eor #$FF                ; 255 - d
.right
        sta echoIndex
        jmp StartClimber        ; standing on the left ledge, facing right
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
        IFCONST ROPETEST
        ldy #<(Climber+9)
        ELSE
        jsr StepPose            ; Y = the climber's top row: a step or not
        ENDIF
        lda climbP
        ldx #0
        jsr .one
        IFCONST ROPETEST
        ldy #<(Bat+9)
        lda creatP
        ELSE
        jsr Creature            ; the rail end, a relic, or nothing
        ENDIF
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
        lda pDir                ; the piton: in flight, or at the anchor while
        beq .noFlight           ; the rope is held
        lda pxHi
        sta m0x
        lda pyHi                ; a piton in flight is never above pair 0
        bpl .m0
.noFlight
        jsr RopeHeld
        bcs .noPiton
.anchor
        lda ancX
        sta m0x
        lda ancY
.m0
        cmp #89                 ; a pair on the screen: Y = 88 - pair. C is
        bcs .noPiton            ; clear
        eor #$FF
        adc #89
        .byte $2C               ; bit abs: steps over the lda
.noPiton
        lda #$FF
        sta m0y
        rts
        ENDIF
.one                            ; A = pair of the top row, Y = the low byte of the
        sta mask0,x             ; sprite's top row, X = 0 climber, 4 creature.
        eor #$FF                ; mask = MaskTab + 98 - yTop = MaskStart + pair:
        sec                     ; always in the page, which MaskStart starts
        adc #88                 ; yTop = 88 - pair
        sta mulTmp
        lda #>MaskStart
        sta mask0+1,x
        tya                     ; gfx = top row - yTop
        sec
        sbc mulTmp
        sta gfx0,x
        lda #>MaskStart         ; the sprites' page
        sbc #0
        sta gfx0+1,x
        rts

        IFNCONST ROPETEST
; StepPose: Y = the climber's top row: ClimberStride's while walking on the
; second half of every 8 pixels, a two-pose walk from x and no RAM.
        SUBROUTINE
StepPose
        ldy #<(Climber+9)
        lda pMode               ; standing, free or tied on
        beq .ground
        cmp #TIED
        bne .rts
.ground
        lda vxHi                ; and walking this frame
        beq .rts
        lda cxHi
        and #4
        beq .rts
        ldy #<(ClimberStride+9)
.rts
        rts

; Creature: player 1. A = its top pair, Y = its sprite's top row: the rail
; end in the echo's room, a relic not yet collected, a bat, or nothing
; (pair 89). Sets creatX, and its colour, COLUP1, which PlaceObjects
; leaves alone.
        SUBROUTINE
Creature
        lda #COL_CREATURE
        sta COLUP1
        lda #RELIC_X-CLIMBER_HANDS      ; the relic and the rail end hang here
        sta creatX
        lda roomIndex
        cmp echoIndex
        bne .relic
        ldy #<(RailEnd+9)       ; a run over with lives and time left was won
        bit gState              ; here, at the rail end: the lantern hangs from
        bpl .rail               ; it. The clock ends a run at 0:00 and the last
        lda lives               ; life with no lives left
        beq .rail
        lda secLo
        ora secHi
        beq .rail
        lda #COL_LANTERN        ; lit
        sta COLUP1
        ldy #<(RailLantern+9)
        lda #RAIL_P+3           ; three pairs lower: RailLantern
        .byte $2C               ; bit abs: steps over the lda
.rail
        lda #RAIL_P
        rts
.relic
        jsr RelicHere
        ldy #<(Relic+9)
        lda #RELIC_P
        bcs .rts
        bit hazard              ; no relic: a bat, in a room that has one
        bpl .none
        jsr BatX
        sta creatX
        ldy #<(Bat+9)
        lda #BAT_P
        rts
.none
        lda #89
.rts
        rts

; Strip: the six characters for the state of the run.
;   waiting, playing   relics, blank, minutes, seconds; between lives, the
;                      lives as pips instead of relics and blank
;   over               the mark as pips
        SUBROUTINE
Strip
        ldx #0
        bit gState              ; OVER is the only state with bit 7
        bpl .play
        lda mark
        ldy #12
        bne Pips                ; the mark is never 0 here
.play
        lda pMode
        cmp #DEAD
        bne .relics
        lda lives
        ldy #6
        jsr Pips
        beq .clock              ; Pips leaves Z set
.relics
        lda relics
        jsr T48Bcd
        lda #GLYPH_BLANK
        sta T48Ptr+4
.clock
        lda secHi
        sta T48Ptr+6
        lda secLo
        ldx #8
        jmp T48Bcd

; Pips: A pips, then blanks, from the character at X to the one before Y.
        SUBROUTINE
Pips
        sty mulHi
        sta mulLo
        ldy #0
.next
        lda #GLYPH_BLANK
        cpy mulLo
        bcs .blank
        lda #GLYPH_PIP
.blank
        sta T48Ptr,x
        iny
        inx
        inx
        cpx mulHi
        bne .next
        rts
        ENDIF

        IFCONST ROPETEST
SceneInit                       ; roofPF0[4] roofPF1[4] roofPF2[4], floor PF0-2, spare
        .byte $F0, $F0, $F0, $F0
        .byte $FF, $FF, $F0, $80
        .byte $FF, $3F, $01, $00
        .byte $F0, $FF, $03, $00
        ENDIF

; ---------------------------------------------------------------------
        include "rope.inc"
        IFNCONST ROPETEST
; KMul: X * KTab[L / 4] -> mulHi:mulLo, falling into Mul8. Uses Y.
KMul
        lda ropeL
        lsr
        lsr
        tay
        lda KTab,y
        ENDIF
        include "math.inc"      ; Mul8, then Div16
        IFNCONST ROPETEST
        IF Mul8 != KMul + 8
            ECHO "KMul must fall into Mul8"
            ERR
        ENDIF
        ENDIF
        IFNCONST ROPETEST
        include "physics.inc"
        include "rand.inc"
        IF NextRoom != ChangeRoom + 2
            ECHO "ChangeRoom must fall into NextRoom"
            ERR
        ENDIF
        ENDIF
        IFNCONST ROPETEST
TITLE_COUNT     = cardCnt       ; the title card's rainbow rolls with its own count
TITLE_HERO      = Climber       ; the figure, from the boots
TITLE_RELIC_PTR = mask1         ; the piton, or the lantern: vertical blank points it
        include "title.inc"     ; the series' title card
        include "fill2.inc"
        ENDIF
        IFNCONST ROPETEST
; The card's relics, ten rows each, the bottom first, then each one's
; colour. On the title, the piton he catches at the bottom of Undercut,
; driven through a coil of its rope, as Undercut draws it.
TitlePiton
        .byte $3C,$42,$99,$A5,$99,$42,$3C,$40,$80,0, $2A
; At the end, the lantern, Piton's relic for Rail Ghost: a ring, a bail, a
; hood, three panes and a base, and two blank rows on top, so it stands on
; the band beside the figure.
Lantern
        .byte %00111100
        .byte %01111110
        .byte %01011010
        .byte %01011010
        .byte %01011010
        .byte %01111110
        .byte %00100100
        .byte %00011000
        .byte 0, 0, COL_LANTERN
        IF (TitlePiton / 256) != (Lantern / 256) || (TitlePiton & $FF) == 0
            ECHO "the card's relics share a page, and neither starts one"
            ERR
        ENDIF
        ENDIF
BallSizeTab     .byte $00, $10, $20, $20, $30, $30, $30   ; 1, 2, 4, 4, 8, 8, 8 pixels
BallHalfTab     .byte 0, 1, 2, 2, 4, 4, 4
        include "tables.inc"    ; made from the model: constants and tables, last,
                                ; so that changing them moves no code

CodeEnd
; Nothing may read $FFE0 to $FFF9, where bankswitched cartridges keep their
; switches: gate 1. So the room ends at $FFE0, 26 bytes short of the vectors.
; The Makefile stops the build if CodeEnd is past $FFE0. An ERR here fired
; on an early pass, when the sizes were up to 6 bytes too large.
        ECHO "ROM bytes free:", [$FFE0 - CodeEnd]d, "below $FFE0"
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
