; physics.inc: one frame of the climber, in overscan. A port of step() in
; tools/piton_model.py, which owns the physics. Gate 8 plays the same input
; on both and compares them after every frame, so this file follows the
; model's order line by line.
;
; State (main.asm's RAM), as the model's State. Each 16-bit value is a low
; byte then a high byte, so the helpers below can take its address in X.
;   pMode           GROUND 0, AIR 1, ROPE 2, TIED 3, DEAD 4
;   cxLo/cxHi       x, the hands, 8.8         cyLo/cyHi   y, 8.8
;   vxLo/vxHi       vx, signed 8.8            vyLo/vyHi   vy, signed 8.8
;   facing          1 or -1
;   ancX, ancY      the anchor, whole pixel and pair
;   ropeL           L, whole pairs
;   angLo/angHi     angle, signed 8.8 units   wLo/wHi     w, signed 8.8
;   pDir            the piton in flight: 0 none, else its dx + 2
;   pxLo/pxHi       its x, 8.8                pyLo/pyHi   its y, 8.8
;   tick            the model's frame. Only the low bit is used
;   firePrev        last frame's INPT4        deadTime    frames since dying
;
; Signed arithmetic: a product is made exact (size times size, then the
; sign), and a shift right of a signed value rounds down, as the model's >>
; does. A shift right by 7 is a shift left by 1 with the low byte dropped.
;
; Stack: 8 bytes at the deepest: Physics, WFromVx, SMul, Mul8. ToRope and
; the modes are reached by jmp and branches.

PLAY            = 0             ; gState
WAIT            = 1
OVER            = $80           ; the kernel takes the cave's blue away with it

GROUND          = 0
AIR             = 1
ROPE            = 2
TIED            = 3
DEAD            = 4

STICK_R         = $80           ; `stick`: SWCHA's player 0 bits, 1 = held
STICK_L         = $40
STICK_D         = $20
STICK_U         = $10

        IF WALK_HI != 1
            ECHO "Walk assumes WALK is one pixel"
            ERR
        ENDIF

; ApplyChange: a side was crossed last frame: the next or last room, built.
        SUBROUTINE
ApplyChange
        lda roomChange
        sta entry
        jsr ChangeRoom          ; the room byte, a step either way
        lda roomIndex           ; and the index, 0 to 254 round
        clc
        adc entry
        cmp #255
        bne .index
        clc                     ; 255: from 254 going right, from 0 going
        adc entry               ; left
.index
        sta roomIndex
        lda echoIndex           ; the ping. The byte's sign is the side the echo
        sec                     ; lies on by the shorter way round. Turned over
        sbc roomIndex           ; if you came in going left, its bit 7 is clear
        ldy #PING               ; when you are heading for the echo
        sty AUDC1               ; PING is the tone and the count in one
        eor entry
        bpl .toward
        eor #$FF
        ldy #PING/2             ; heading away: one note and no answer
.toward
        sty snd1
        lsr                     ; the higher, the nearer
        lsr
        sta AUDF1
        ldx #0
        stx roomChange
        stx pDir                ; a piton in flight is lost
        dex
        stx m1y                 ; and a falling rock
        jmp BuildRoom

; Fail: the run is over and the echo not reached. The life-lost buzz, twice,
; which also keeps fire from starting the next run for half a second.
; End: A = 1 if the echo was reached. The mark: that, and one each for two
; minutes or more left, six relics or more, and no life lost. At least 1.
        SUBROUTINE
Fail
        lda #SND_DIE
        jsr Snd2
        lda #0
End
        sta cardCnt             ; bit 0: the echo reached, for the ending's card
        ldx secHi
        cpx #2
        adc #0
        ldx relics
        cpx #$06
        adc #0
        ldx lives
        cpx #LIVES
        adc #0
        bne .some
        lda #1
.some
        sta mark
        lda #OVER
        sta gState
EndRts
        rts

        SUBROUTINE
Physics
        lda SWCHA
        eor #$FF
        sta stick
        lda INPT4               ; press = fire and not last_fire, in bit 7. Fire
        tax                     ; is a 0 there, and firePrev is last frame's
        eor #$FF                ; INPT4 as it was read
        and firePrev
        sta press
        stx firePrev
        inc tick                ; s.frame += 1

        lda roomChange          ; a side was crossed last frame: the new room,
        bne ApplyChange         ; and nothing else this frame
        lda pMode
        cmp #DEAD
        bne .alive
        inc deadTime
        lda deadTime
        cmp #RESPAWN
        bcc EndRts
        lda lives
        beq Fail                ; out of lives
        jmp StartClimber        ; stand again on the ledge you came in by

; ---- the piton in flight ---------------------------------------------
.alive
        lda pDir
        bne .fly
        jmp .throw
.fly
        sta t0                  ; px += dx * HOOK, py -= HOOK. A = dx + 2
        asl
        adc t0                  ; 3 dx + 6. C is clear: A was 1 to 3
        IF HOOK_HI != 3
            ECHO "the piton's step assumes HOOK is 3"
            ERR
        ENDIF
        adc pxHi                ; px is under 160: C stays clear
        sbc #5                  ; less 6, with C clear
        sta pxHi
        lda pyHi
        sec
        sbc #HOOK_HI
        sta pyHi
        bmi .gone               ; out of the top
        lda pxHi
        cmp #160
        bcs .gone               ; off the side
        ldy pyHi
        jsr RopeTo
        cmp #L_MAX+1
        bcs .gone               ; out of rope
        ldx pxHi
        lda pyHi
        jsr RoofTest
        beq .throw              ; not in rock, or not in the roof yet
        tya                     ; Y = PF byte * 4 + row: rows 2 and 3 are rotten
        and #3
        cmp #2
        bcc .solid
        lda t1                  ; rotten: break the block, its bit, which is
        eor #$FF                ; the column and its mirror
        and roofPF0,y
        sta roofPF0,y
        lda pxHi                ; and the piece falls
        sta m1x
        lda #88
        sec
        sbc pyHi
        sta m1y
        lda #SND_BREAK
        jsr Snd                 ; Z clear: Snd ends with ldx #15
        bne .throw
.solid
        lda pMode               ; it holds
        cmp #ROPE
        beq .gone
        ldx pxHi                ; attach(x, (y | 3) + 1)
        stx ancX
        lda pyHi
        ora #3
        clc
        adc #1
        sta ancY
        tay
        txa
        jsr RopeTo
        jsr ClampL
        sta ropeL
        lda #0
        sta pDir
        lda #SND_STRIKE
        jsr Snd
        lda pMode               ; and the swing starts next frame
        bne .fromAir
        lda #TIED               ; standing: tied on
        sta pMode
        rts
.fromAir
        jmp ToRope
.gone
        lda #0
        sta pDir

; ---- throwing, on the ground or in the air ----------------------------
.throw
        bit press
        bpl .modes
        lda pDir
        bne .modes
        ldx #2                  ; straight up: always from the floor (decision
        lda pMode               ; 28), and in the air with the stick at rest
        beq .dir
        cmp #ROPE
        bcs .modes              ; GROUND or AIR only
        bit stick               ; in the air the stick aims it (decision 29):
        bpl .notR               ; N is right, V is left. 3 is up and right,
        inx                     ; 1 up and left, and both at once is neither
.notR
        bvc .dir
        dex
.dir
        stx pDir
        ldx #3                  ; the piton leaves the hands: px, py = x, y
.copy
        lda cxLo,x
        sta pxLo,x
        dex
        bpl .copy
        lda #SND_THROW          ; and bit 7 clear: the press is used up
        sta press
        jsr Snd

; ---- the modes -------------------------------------------------------
.modes
        lda pMode
        beq GroundMode
        cmp #ROPE
        bcc AirMode
        bne TiedMode
        jmp RopeMode

; ---- walking ---------------------------------------------------------
        SUBROUTINE
GroundMode
        jsr Walk
        lda cxHi                ; across a side: 160 or -1
        jsr WrapIf
        jsr FloorHere
        bne TiedRts
        ldx #AIR                ; walked off the floor: fall. A = 0 from
        stx pMode               ; FloorHere
        jmp ZeroV

; ---- standing, tied on -------------------------------------------------
        SUBROUTINE
TiedMode
        bit press
        bpl .hold
        lda #GROUND             ; fire lets go of the rope
        sta pMode
TiedRts
        rts
.hold
        lda cxHi
        sta t2                  ; where you were
        jsr Walk
        lda cxHi
        cmp #160
        bcs .back               ; the side holds you back
        lda ancX
        ldy ancY
        jsr RopeTo
        cmp #L_MAX+1
        bcs .back               ; out of rope: it holds you back
        jsr ClampL              ; walking pays the rope out, or takes it in
        sta ropeL
        bcc .floor              ; ClampL leaves C clear: A was at most L_MAX
.back
        lda t2
        sta cxHi
        lda #0
        sta vxHi
.floor
        jsr FloorHere
        beq .swing              ; walked off the ledge: swing
        lda stick
        and #STICK_U
        beq TiedRts
        lda tick
        lsr
        bcs TiedRts
        lda ropeL
        cmp #L_MIN+1
        bcc TiedRts
        dec ropeL               ; climbing lifts you off the floor
.swing
        jmp ToRope

; ---- in the air ------------------------------------------------------
        SUBROUTINE
AirMode
        lda #G_LO               ; vy += G
        ldy #0
        ldx #vyLo
        jsr Add16
        ldx #cxLo               ; x += vx, across a side
        jsr AddV
        jsr WrapIf
        ldx #cyLo               ; y += vy
        jsr AddV
        lda vyHi                ; going up: the hands in rock, or out of the
        bpl .feet               ; top: stopped under that row
        ldx cxHi
        lda cyHi
        bmi .bump
        jsr RoofTest
        beq .feet
.bump
        lda cyHi
        ora #3
        clc
        adc #1                  ; out of the top, $FF: 0
        sta cyHi
        lda #0
        sta cyLo
        jmp ZeroVy
.feet
        lda cyHi
        clc
        adc #HEIGHT
        sta t2                  ; feet
        lda vyHi                ; landing needs vy > 0
        bmi .pit
        ora vyLo
        beq .pit
        lda t2
        cmp #FLOOR_TOP
        bcc .pit
        clc                     ; and feet - (vy >> 8) - 1 < FLOOR_TOP
        sbc vyHi
        cmp #FLOOR_TOP
        bcs .pit
        jsr FloorHere
        beq .pit
        lda #SND_LAND           ; any landing on floor is safe (decision 28)
        jsr Snd
        lda #GROUND
        sta pMode
        jmp Stand
.pit
        lda t2
        cmp #PIT_DEPTH
        bcc SndRts
                                ; fall into Die

; Die: a life lost.
        SUBROUTINE
Die
        lda #DEAD
        cmp pMode
        beq SndRts              ; once
        sta pMode
        dec lives
        lda #SND_DIE
; Snd: channel 0 plays A, whose low four bits are the tone and low five the
; pitch. Snd2: twice over. Leaves A, takes X.
Snd2
        ldx #31
        .byte $2C               ; bit abs: steps over Snd's ldx. It reads SWCHB
Snd
        ldx #15
        sta AUDC0
        sta AUDF0
        stx snd0
SndRts
        rts


; ---- on the rope -----------------------------------------------------
        SUBROUTINE
RopeMode
        ldx #wLo                ; w = max(-W_MAX, min(W_MAX, w)): keeps every
        lda #W_MAX_HI           ; product in range
        jsr Clamp16
        lda snd0                ; the rope creaks while nothing else sounds:
        bne .quiet              ; louder and higher the faster the swing, from
        lda wLo                 ; w / 128, and silent when that is 0
        asl
        lda wHi
        rol
        bpl .cw
        eor #$FF
.cw
        beq .quiet
        tay
        iny
        iny
        sty snd0
        eor #$0F
        sta AUDF0
        lda #CREAK
        sta AUDC0
.quiet
        lda cxHi                ; out of a side last frame: the rope lets go,
        cmp #160                ; and you come in at the other side
        bcc .inside
        jsr Release
        lda angHi               ; left of the anchor: out of the left
        jmp WrapN
.inside
        bit press
        bmi .letGo              ; fire lets go
        bit hazard              ; and a bat that touches the hands knocks you
        bpl .hold               ; off. Tested here and not after the climber
        jsr BatX                ; moves, so it can never fall on the frame a
        adc #4                  ; piton holds in mid-air: the two together
        ldy #BAT_P-1            ; outlasted overscan (decision 28). BatX
        jsr Touch               ; leaves C clear: its middle
        bcs .hold
.letGo
        jsr Release             ; let go, and fall this frame
        jmp AirMode
.hold
        ldx #wLo
        bit stick               ; V: left
        bvc .noL
        lda #256-PUMP           ; w -= PUMP
        ldy #$FF
        jsr Add16
.noL
        bit stick
        bpl .noR
        lda #PUMP               ; w += PUMP
        ldy #0
        jsr Add16
.noR
        lda tick                ; reel on even frames
        lsr
        bcs .gravity
        lda stick
        and #STICK_U
        beq .tryD
        lda ropeL
        cmp #L_MIN+1
        bcc .tryD
        dec ropeL               ; L -= 1, w += asr(w, 4)
        jsr AsrW
        bmi .reel               ; AsrW leaves N set
.tryD
        lda stick
        and #STICK_D
        beq .gravity
        lda ropeL
        cmp #L_MAX
        bcs .gravity
        inc ropeL               ; L += 1, w -= asr(w, 4)
        jsr AsrW
        jsr NegAY               ; keeps X
.reel
        jsr Add16               ; X = wLo, from AsrW
.gravity                        ; g = KTAB[L >> 2] * |sin| >> 7, with the sine
        ldx sinM                ; PlaceOnRope kept: the angle has not changed
        jsr KMul                ; since. w -= g, or += g left of the anchor
        asl mulLo
        lda mulHi
        rol
        ldy #0
        bit angHi
        bmi .gAdd
        jsr NegAY
.gAdd
        ldx #wLo
        jsr Add16
        lda wLo                 ; angle += w
        ldy wHi
        ldx #angLo
        jsr Add16               ; keeps X
        lda #ANGLE_MAX          ; past the limit: back, at half speed
        jsr Clamp16
        bcc .aOk
        lda wHi                 ; w = -asr(w, 1)
        cmp #$80
        ror wHi
        ror wLo
        ldx #wLo
        jsr Neg16
.aOk
        jsr PlaceOnRope
        lda cyHi                ; feet on the floor: stand, still tied on
        clc
        adc #HEIGHT
        cmp #FLOOR_TOP
        bcc VRts
        jsr FloorHere
        beq VRts
        lda #TIED
        sta pMode
        bne Stand               ; A = TIED

; ---------------------------------------------------------------------
; Helpers. The smallest live in fill0.inc, fill1.inc and fill2.inc, in the
; gaps at the ends of the kernel's and Text48's pages.

; StartClimber: standing on the ledge this room was entered by, facing in.
StartClimber
        lda #GROUND
        sta pMode
        sta deadTime
        sta pDir
        sta cxLo
        ldx #START_X
        lda entry
        sta facing
        bpl .left
        ldx #159-START_X
.left
        stx cxHi
; Stand: on the floor, still.
Stand
        ldx #STAND_Y
        stx cyHi
        lda #0
        sta cyLo
; ZeroV: vx = vy = 0, A = 0. ZeroVy: vy = 0.
ZeroV
        sta vxLo
        sta vxHi
ZeroVy
        sta vyLo
        sta vyHi
VRts
        rts

; ToRope: onto the rope from where the climber is. The angle from the
; offset to the anchor, the speed across as angular speed.
        SUBROUTINE
ToRope
        lda cyHi                ; dy = max(hy - ay, 1)
        sec
        sbc ancY
        beq .one
        bpl .dyOk
.one
        lda #1
.dyOk
        sta divisor
        ldx #0                  ; X = 1 when dx < 0
        lda cxHi
        sec
        sbc ancX
        bcs .dxOk
        eor #$FF
        adc #1
        inx
.dxOk
        stx t2
        cmp divisor             ; r = min(32, 32 |dx| / dy)
        bcc .div
        lda #32
        bne .atan
.div
        tay
        lsr
        lsr
        lsr
        sta divHi
        tya
        asl
        asl
        asl
        asl
        asl
        sta divLo
        jsr Div16
        lda divLo
.atan
        tax
        lda AtanTab,x
        ldx t2
        beq .pos
        jsr NegA
.pos
        sta angHi
        lda #0
        sta angLo
        jsr WFromVx
        lda #ROPE
        sta pMode
                                ; fall into PlaceOnRope

; PlaceOnRope: x = ax.0 + 2 L sin, y = ay.0 + 2 L cos. Keeps 127 |sin| in
; sinM for the next frame's gravity.
        SUBROUTINE
PlaceOnRope
        jsr SinMag
        sta sinM
        ldx ropeL
        jsr Mul8
        asl mulLo
        rol mulHi               ; 2 L |sin|
        bit angHi
        bpl .right
        ldx #mulLo              ; left of the anchor: minus that
        jsr Neg16
.right
        lda mulLo
        sta cxLo
        lda mulHi
        clc
        adc ancX
        sta cxHi
        jsr CosMag
        ldx ropeL
        jsr Mul8
        asl mulLo
        rol mulHi
        lda mulLo
        sta cyLo
        lda mulHi
        clc
        adc ancY
        sta cyHi
        rts

; AbsU: A = min(|angle unit|, 64). SinMag: A = 127 |sin|, and the table
; index in Y. CosMag: A = 127 cos, and the table index in Y.
        SUBROUTINE
AbsU
        lda angHi
        bpl .p
        eor #$FF                ; inline, not NegA: SinMag and CosMag call this
        clc                     ; from PlaceOnRope, and the stack has no more room
        adc #1
.p
        cmp #65
        bcc .r
        lda #64
.r
        rts
CosMag
        jsr AbsU
        eor #$FF
        sec
        adc #64                 ; 64 - |u|, and C set: |u| is at most 64
        bcs SinTab2
SinMag
        jsr AbsU
SinTab2
        lsr
        tay
        lda SinTab,y
        rts

; Release: let go. On sizes: m = 3 L (|w| >> 3) >> 8, the arc speed in
; sixteenths; across is m cos >> 3, down m |sin| >> 3; then the signs. You
; face the way you fly. Uses up w.
        SUBROUTINE
Release
        ldx #wLo
        jsr Abs16               ; |w|, its sign in t2
        ldy #3
        jsr Shr16               ; |w| >> 3
        tax
        lda ropeL
        asl
        adc ropeL               ; 3 L: C is clear, L is at most 64
        jsr Mul8
        lda mulHi
        sta t0                  ; m, at most 168
        jsr CosMag
        ldx t2
        jsr .part
        sta vxLo
        sty vxHi
        lda t2                  ; down: minus the signs of w and the angle
        eor angHi
        eor #$80
        tax
        jsr SinMag
        jsr .part
        sta vyLo
        sty vyHi
        ldx #1
        lda vxHi
        bpl .face
        ldx #$FF
.face
        stx facing
        lda #AIR
        sta pMode
        rts
.part                           ; Y:A = m * A >> 3, negative if X bit 7
        stx t3
        ldx t0
        jsr Mul8
        ldx #mulLo
        ldy #3
        jsr Shr16
        bit t3
        bpl NegRts
                                ; fall into NegAY

; NegAY: Y:A = -Y:A. NegA: A = -A, and Y one more if A is 0, which
; carries into a high byte in Y.
NegAY
        pha
        tya
        eor #$FF
        tay
        pla
NegA
        eor #$FF
        clc
        adc #1
        bne NegRts
        iny
NegRts
        rts

; WFromVx: sideways speed as angular speed, 41 / L. On sizes:
; m = min(|vx| >> 2, 255) * KTab[L / 4], w = (m >> 4) + (m >> 5), then the
; sign of vx. Uses up vx.
        SUBROUTINE
WFromVx
        ldx #vxLo
        jsr Abs16               ; |vx|, its sign in t2
        ldy #2
        jsr Shr16               ; Z: the high byte is 0
        beq .byte
        lda #255
.byte
        tax
        jsr KMul
        ldx #mulLo
        ldy #4
        jsr Shr16
        sta wLo
        sty wHi                 ; m >> 4
        ldy #1
        jsr Shr16
        ldx #wLo
        jsr Add16               ; + m >> 5
        jmp NegIf               ; the sign of vx. X is still wLo

; AddV: x += vx or y += vy, X = cxLo or cyLo: the speed is 4 bytes on.
; Add16: the 16 bits at X += Y:A.
        IF vxLo != cxLo + 4 || vyLo != cyLo + 4
            ECHO "AddV assumes vx and vy are 4 bytes after x and y"
            ERR
        ENDIF
AddV
        lda 4,x
        ldy 5,x
Add16
        clc
        adc 0,x
        sta 0,x
        tya
        adc 1,x
        sta 1,x
        rts

; AsrW: Y:A = asr(w, 4), and X = wLo, which sets N.
        SUBROUTINE
AsrW
        lda wLo
        sta t0
        lda wHi
        ldx #4
.s
        cmp #$80
        ror
        ror t0
        dex
        bne .s
        tay
        lda t0
        ldx #wLo                ; for Add16, and N set: wLo is past $7F
        rts

; Clamp16: the signed 16 bits at X held to -A.0 to +A.0, A 1 to 127. C set
; if they were past it. Strict, as the model's max and min: exactly A.0 is
; inside.
        SUBROUTINE
Clamp16
        sta t0
        lda 1,x
        bmi .neg
        cmp t0
        bcc .in
        bne .pos
        lda 0,x
        beq .in
.pos
        lda t0
        bne .set
.neg
        lda #0                  ; -A, against a high byte $80 to $FF: an
        sec                     ; unsigned compare orders them as signed
        sbc t0
        cmp 1,x
        bcc .in
        beq .in
.set
        sta 1,x
        lda #0
        sta 0,x
        sec
        rts
.in
        clc
        rts

; RopeTo: A = x, Y = pair -> A = the rope from the hands to there: the
; larger offset plus 3/8 of the smaller.
        SUBROUTINE
RopeTo
        jsr Dist
        cmp t0
        bcc .swap
        ldx t0                  ; A is the larger
        bcs .sum                ; C is set
.swap
        tax
        lda t0
.sum
        sta t1
        txa
        lsr
        lsr
        sta t3
        lsr
        clc
        adc t3
        adc t1
        rts

; ---------------------------------------------------------------------
; The room, read from the playfield bytes the kernel draws.

; PFLook: X = pixel, 0 to 159 -> A = its bit's mask, Y = 0, 1 or 2 for
; PF0, PF1 or PF2. The playfield is mirrored: column c of 40 is the same bit
; as 39 - c. PF0 holds columns 0-3 in bits 4-7, PF1 4-11 in bits 7-0, PF2
; 12-19 in bits 0-7. Uses X.
        SUBROUTINE
PFLook
        txa
        lsr
        lsr
        cmp #20
        bcc .half
        eor #$FF
        adc #39                 ; C is set: 39 - column
.half
        ldy #0
        cmp #4
        bcc .pf0
        iny
        cmp #12
        bcc .pf1
        iny                     ; PF2: bit column - 12
        sbc #12                 ; C is set
        bcs .bit
.pf0
        adc #4                  ; PF0: bit column + 4. C is clear
        bcc .bit
.pf1
        eor #$FF                ; PF1: bit 11 - column. C is clear:
        adc #12                 ; 255 - column + 12
.bit
        tax
        lda Bits,x
        rts

; FloorAt: X = pixel -> A nonzero, Z clear, if there is floor there.
; FloorHere: the same at the hands, x.
        SUBROUTINE
FloorHere
        ldx cxHi
FloorAt
        cpx #160
        bcs .no
        jsr PFLook
        and floorPF0,y
        rts
.no
FloorNo
        lda #0
        rts

; RoofTest: X = pixel, A = pair, 0 to 127 -> Z clear if rock. Y = the
; byte's index from roofPF0, t1 = the mask, when the pair is in the roof.
        SUBROUTINE
RoofTest
        cmp #16
        bcs FloorNo             ; under the roof: Z set
        lsr
        lsr
        sta t0                  ; the roof row
        jsr PFLook
        sta t1
        tya
        asl
        asl
        ora t0
        tay
        lda roofPF0,y
        and t1
        rts

; Walk: left or right one pixel, facing and vx saying which.
        SUBROUTINE
Walk
        lda #0
        sta vxLo
        sta vxHi
        bit stick               ; V: left
        bvc .notL
        dec cxHi
        lda #$FF
        bne .set
.notL                           ; N is still stick's bit 7
        bpl .rts
        inc cxHi
        lda #1
.set
        sta facing
        sta vxHi
.rts
        rts

; ---------------------------------------------------------------------
; BuildRoom: the room from roomSeed, as room_bytes() in the model. The
; roof is a random walk over 20 columns of 4 pixels, each 0 to 4 rows
; deep; the playfield mirrors it. About 1,600 cycles, so it runs in a frame
; of its own. The column's height stays in Y; each row's bit is the carry
; from comparing it, rotated into that row's byte: PF0 and PF2 fill from
; the left with ror, PF1 with rol.
        SUBROUTINE
BuildRoom
        lda roomSeed
        eor #ROOF_XOR
        bne .seeded
        lda #1
.seeded
        sta t0                  ; the walk's LFSR
        lda #0                  ; PF0's low bits, which the walk does not
        ldx #3                  ; reach, clear
.z
        sta roofPF0,x
        dex
        bpl .z
        ldy #2                  ; the height starts at 2
        ldx #0                  ; PF0: four columns
        lda #4
        jsr .ror
        lda #8                  ; PF1: eight, the other way round
        sta t1
.c1
        jsr RoofStep
        cpy #1
        rol roofPF1
        cpy #2
        rol roofPF1+1
        cpy #3
        rol roofPF1+2
        cpy #4
        rol roofPF1+3
        dec t1
        bne .c1
        ldx #8                  ; PF2: eight
        lda #8
        jsr .ror
        lda #$F0                ; the floor: ledges always, the rest by bits 1-2
        sta floorPF0
        lda roomSeed            ; the hazards: bit 4, a bat, to bit 7; bit 3, a
        asl                     ; drip, to bit 6
        asl
        asl
        tay
        lda roomSeed
        lsr
        and #3
        tax
        lda roomSeed
        and #%11100000
        cmp #%10100000
        beq .quiet              ; a relic's room is quiet
        lda roomIndex
        cmp echoIndex
        bne .floor
        ldx #3                  ; the echo's room: a void between the ledges,
.quiet                          ; and quiet
        ldy #0
.floor
        sty hazard
        lda FloorPF1,x
        sta floorPF1
        lda FloorPF2,x
        sta floorPF2
        rts
.ror                            ; A columns into the four bytes at roofPF0 + X
        sta t1
.c
        jsr RoofStep
        cpy #1
        ror roofPF0,x
        cpy #2
        ror roofPF0+1,x
        cpy #3
        ror roofPF0+2,x
        cpy #4
        ror roofPF0+3,x
        dec t1
        bne .c
        rts

; RoofStep: two bits from the walk's LFSR, the first the higher. 00: Y one
; less, 11: one more, held to 0 to 4. After a chimney (0) the bits are
; spent and Y is 1. The LFSR stays in A through both steps. Keeps X.
        SUBROUTINE
RoofStep
        lda t0
        lsr
        bcs .hi
        lsr
        bcs .tapSame
        sta t0                  ; 00: one less
        tya
        beq .more               ; but after a chimney the roof comes back
        dey
        rts
.hi
        eor #ROOF_TAPS
        lsr
        bcc .same               ; 10: the same
        eor #ROOF_TAPS          ; 11: one more
        sta t0
        cpy #4
        bcc .more
        rts
.tapSame
        eor #ROOF_TAPS          ; 01: the same
.same
        sta t0
        tya
        bne .rts
.more
        iny
.rts
        rts

; ---------------------------------------------------------------------
; The run: the room change, the clock, deaths, what the climber touches,
; and the end with its mark. As the model's apply_change, step, die and end.

; Clock: a frame off the clock. C set if it has run out, and the run is over.
        SUBROUTINE
Clock
        inc frameCnt
        lda frameCnt
        cmp #60
        bcc .rts                ; C clear: still running
        lda #0
        sta frameCnt
        sed
        lda secLo               ; C is set: frameCnt was 60
        sbc #1
        bcs .same
        dec secHi               ; minutes are one digit: binary is BCD
        lda #$59
.same
        sta secLo
        cld
        ora secHi
        clc
        bne .rts                ; C clear: still running
        jsr Fail                ; out of time
        sec
.rts
        rts

; Rock: missile 1, a rock falling a pair a frame, kept as the kernel wants
; it: m1x, and m1y = 88 - pair, $FF for none. With none in flight, a room
; with a drip starts one from the top when the clock's second turns. It
; costs a life within 3 pixels of the hands across, from hands to feet.
        SUBROUTINE
Rock
        ldx m1y
        inx
        bne .fall
        bit hazard
        bvc .rts
        lda frameCnt
        bne .rts
        lda roomSeed
        and #$7C
        clc
        adc #16
        sta m1x
        lda #88
        sta m1y
.rts
        rts
.fall
        dec m1y                 ; off the bottom, 0 becomes $FF: none
        lda #88
        sec
        sbc m1y
        sbc cyHi                ; pairs below the hands
        cmp #HEIGHT
        bcs .rts
        lda m1x                 ; C is clear: m1x - x - 1, + 4
        sbc cxHi
        clc
        adc #4
        cmp #7
        bcs .rts
        jmp Die

; BatX: A = the bat's left edge: back and forth with the tick, 16 to 143.
; Leaves C clear.
        SUBROUTINE
BatX
        lda tick
        bpl .p
        eor #$FF
.p
        clc
        adc #16
BatRts
        rts

; Objects: after the climber moves: the falling rock, then the rail end in
; the echo's room or a relic not yet collected. The bat is in RopeMode.
        SUBROUTINE
Objects
        lda gState
        bne BatRts                ; the run has just ended
        jsr Rock
        lda pMode
        cmp #DEAD
        beq BatRts
        lda roomChange
        bne BatRts
        lda cxHi
        cmp #160
        bcs BatRts
        lda roomIndex
        cmp echoIndex
        bne .relic
        ldy #RAIL_P
        jsr TouchMid
        bcs BatRts
        lda #SND_ECHO
        jsr Snd2
        lda #1                  ; the far side of the world
        jmp End
.relic
        jsr RelicHere
        bcc BatRts
        sta t1
        ldy #RELIC_P
        jsr TouchMid            ; keeps X
        bcs BatRts
        lda relicBits,x
        ora t1
        sta relicBits,x
        sed
        lda relics              ; C is clear: Touch
        adc #1
        sta relics
        cld
        lda #SND_RELIC
        jmp Snd2

; Touch: A = x, Y = pair -> C clear if the hands are within TOUCH_X pixels
; and TOUCH_P pairs of it. TouchMid: x is RELIC_X, where the relic and the
; rail end both hang.
        SUBROUTINE
        IF RAIL_X != RELIC_X
            ECHO "TouchMid assumes the rail end hangs where a relic does"
            ERR
        ENDIF
TouchMid
        lda #RELIC_X
Touch
        jsr Dist
        cmp #TOUCH_P+1
        bcs .rts
        lda t0
        cmp #TOUCH_X+1
.rts
        rts

; Dist: A = x, Y = pair -> t0 = |x - the hands' x|, A = |pair - theirs|.
        SUBROUTINE
Dist
        sec
        sbc cxHi
        bcs .dx
        eor #$FF
        adc #1
.dx
        sta t0
        tya
        sec
        sbc cyHi
        bcs .dy
        eor #$FF
        adc #1
.dy
        rts


; ChangeRoom: N set: PrevRoom, else NextRoom, which rand.inc puts next.
ChangeRoom
        bmi PrevRoom
