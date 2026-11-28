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
;   firePrev        fire last frame, bit 7    deadTime    frames since dying
;
; Signed arithmetic: a product is made exact (size times size, then the
; sign), and a shift right of a signed value rounds down, as the model's >>
; does. A shift right by 7 is a shift left by 1 with the low byte dropped.
;
; Stack: 8 bytes at the deepest: Physics, WFromVx, SMul, Mul8. ToRope and
; the modes are reached by jmp, and the modes by a jump table.

PLAY            = 0             ; gState
WAIT            = 1
OVER            = 2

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

        SUBROUTINE
Physics
        lda SWCHA
        eor #$FF
        sta stick
        lda INPT4               ; fire, as a 1 in bit 7
        eor #$FF
        and #$80
        tax
        lda firePrev            ; press = fire and not last_fire
        eor #$80
        stx firePrev
        stx press
        and press
        sta press
        inc tick                ; s.frame += 1

        lda roomChange          ; a side was crossed last frame: the new room,
        beq .noChange           ; and nothing else this frame
        jmp ApplyChange
.noChange
        lda pMode
        cmp #DEAD
        bne .alive
        inc deadTime
        lda deadTime
        cmp #RESPAWN
        bcc .rts
        lda lives
        bne .again
        jmp End                 ; out of lives: A = 0, the echo not reached
.again
        jmp StartClimber        ; stand again on the ledge you came in by
.rts
        rts

; ---- the piton in flight ---------------------------------------------
.alive
        lda pDir
        bne .fly
        jmp .throw
.fly
        sec                     ; px += dx * HOOK, py -= HOOK
        sbc #2
        sta t0
        asl
        clc
        adc t0                  ; 3 dx
        IF HOOK_HI != 3
            ECHO "the piton's step assumes HOOK is 3"
            ERR
        ENDIF
        clc
        adc pxHi
        sta pxHi
        lda pyHi
        sec
        sbc #HOOK_HI
        sta pyHi
        bmi .gone               ; out of the top
        ldx pxHi
        cpx #160
        bcs .gone               ; off the side
        lda pxHi
        ldy pyHi
        jsr RopeTo
        cmp #L_MAX+1
        bcs .gone               ; out of rope
        lda pyHi
        cmp #16
        bcs .throw              ; not in the roof yet
        lsr
        lsr
        tay                     ; the roof row
        ldx pxHi
        jsr RoofTest
        beq .throw
        tya                     ; Y = PF byte * 4 + row: rows 2 and 3 are rotten
        and #3
        cmp #2
        bcc .solid
        lda t1                  ; rotten: break the block, its bit, which is
        eor #$FF                ; the column and its mirror
        and roofPF0,y
        sta roofPF0,y
        jmp .throw
.solid
        lda pMode               ; it holds
        cmp #ROPE
        beq .gone
        lda pxHi                ; attach(x, (y | 3) + 1)
        sta ancX
        lda pyHi
        ora #3
        clc
        adc #1
        sta ancY
        tay
        lda ancX
        jsr RopeTo
        jsr ClampL
        sta ropeL
        lda #0
        sta pDir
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
        lda pMode
        cmp #ROPE
        bcs .modes              ; GROUND or AIR only
        lda pDir
        bne .modes
        ldx #2                  ; straight up while up is held
        lda stick
        and #STICK_U
        bne .dir
        lda facing              ; else the way you face: 1 or 3
        clc
        adc #2
        tax
.dir
        stx pDir
        ldx #3                  ; the piton leaves the hands: px, py = x, y
.copy
        lda cxLo,x
        sta pxLo,x
        dex
        bpl .copy
        lda #0
        sta press

; ---- the modes -------------------------------------------------------
.modes
        ldx pMode
        lda ModeHi,x
        pha
        lda ModeLo,x
        pha
        rts

ModeLo  .byte <(GroundMode-1), <(AirMode-1), <(RopeMode-1), <(TiedMode-1)
ModeHi  .byte >(GroundMode-1), >(AirMode-1), >(RopeMode-1), >(TiedMode-1)

; ---- on the rope -----------------------------------------------------
        SUBROUTINE
RopeMode
        lda cxHi                ; out of a side last frame: the rope lets go,
        cmp #160                ; and you come in at the other side
        bcc .inside
        jsr Release
        lda angHi               ; left of the anchor: out of the left
        bpl .right
        jmp WrapAdd
.right
        jmp WrapSub
.inside
        bit press
        bpl .hold
        jsr Release             ; let go, and fall this frame
        jmp AirMode
.hold
        ldx #wLo
        lda stick
        and #STICK_L
        beq .noL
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
        ldx #4
        jsr AsrW
        jmp .reel
.tryD
        lda stick
        and #STICK_D
        beq .gravity
        lda ropeL
        cmp #L_MAX
        bcs .gravity
        inc ropeL               ; L += 1, w -= asr(w, 4)
        ldx #4
        jsr AsrW
        jsr NegAY
.reel
        ldx #wLo
        jsr Add16
.gravity                        ; w -= asr(KTAB[L >> 2] * sin(angle), 7), with
        lda ropeL               ; the sine PlaceOnRope kept: the angle has not
        lsr                     ; changed since
        lsr
        tax
        lda KTab,x
        ldx sinM
        jsr Mul8
        bit angHi
        bpl .gShift
        lda mulLo               ; a negative product rounds down: the size
        clc                     ; rounds up
        adc #127
        sta mulLo
        bcc .gShift
        inc mulHi
.gShift
        asl mulLo
        rol mulHi               ; mulHi = the size, shifted right 7
        ldx #wLo
        lda #0
        tay
        bit angHi
        bmi .gAdd
        lda mulHi
        jsr NegAY
        jmp .gDone
.gAdd
        lda mulHi
.gDone
        jsr Add16
        ldx #wLo                ; w = max(-W_MAX, min(W_MAX, w))
        lda #W_MAX_HI
        jsr Clamp16
        lda wLo                 ; angle += w
        ldy wHi
        ldx #angLo
        jsr Add16
        ldx #angLo              ; past the limit: back, at half speed
        lda #ANGLE_MAX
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
        bcc .side
        ldx cxHi
        jsr FloorAt
        beq .side
        lda #TIED
        sta pMode
        jmp Stand
.side
        rts

; ---- standing, tied on -------------------------------------------------
        SUBROUTINE
TiedMode
        bit press
        bpl .hold
        lda #GROUND             ; fire lets go of the rope
        sta pMode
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
        jmp .floor
.back
        lda t2
        sta cxHi
        lda #0
        sta vxHi
.floor
        ldx cxHi
        jsr FloorAt
        beq .swing              ; walked off the ledge: swing
        lda stick
        and #STICK_U
        beq .rts
        lda tick
        lsr
        bcs .rts
        lda ropeL
        cmp #L_MIN+1
        bcc .rts
        dec ropeL               ; climbing lifts you off the floor
.swing
        jmp ToRope
.rts
        rts

; ---- walking ---------------------------------------------------------
        SUBROUTINE
GroundMode
        jsr Walk
        lda cxHi                ; across a side: 160 or -1
        cmp #160
        bcc .inside
        bne .add
        jsr WrapSub
        jmp .inside
.add
        jsr WrapAdd
.inside
        ldx cxHi
        jsr FloorAt
        bne .rts
        lda #AIR                ; walked off the floor: fall
        sta pMode
        jmp ZeroV
.rts
        rts

; ---- in the air ------------------------------------------------------
        SUBROUTINE
AirMode
        lda #G_LO               ; vy += G
        ldy #0
        ldx #vyLo
        jsr Add16
        lda vxLo                ; x += vx, across a side
        ldy vxHi
        ldx #cxLo
        jsr Add16
        cmp #160
        bcc .xOk
        bit vxHi
        bmi .xAdd
        jsr WrapSub
        jmp .xOk
.xAdd
        jsr WrapAdd
.xOk
        lda vyLo                ; y += vy
        ldy vyHi
        ldx #cyLo
        jsr Add16
        lda vyHi                ; going up: the head on the roof
        bpl .feet
        ldx cxHi
        jsr RoofUnder
        sta t2
        lda cyHi
        bmi .bump
        cmp t2
        bcs .feet
.bump
        lda t2
        sta cyHi
        lda #0
        sta cyLo
        sta vyLo
        sta vyHi
        rts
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
        lda vyHi                ; and feet - (vy >> 8) - 1 < FLOOR_TOP
        eor #$FF
        clc
        adc t2
        cmp #FLOOR_TOP
        bcs .pit
        ldx cxHi
        jsr FloorAt
        beq .pit
        lda vyHi                ; vy > SPLAT: too hard
        cmp #SPLAT_HI
        bcc .land
        bne .die
        lda vyLo
        bne .die
.land
        lda #GROUND
        sta pMode
        jmp Stand
.pit
        lda t2
        cmp #PIT_DEPTH
        bcc .rts
.die
        jmp Die
.rts
        rts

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
        lda #0
        sta cyLo
        lda #STAND_Y
        sta cyHi
; ZeroV: vx = vy = 0.
ZeroV
        lda #0
        sta vxLo
        sta vxHi
        sta vyLo
        sta vyHi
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
        sta t0
        lsr
        lsr
        lsr
        sta divHi
        lda t0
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
        eor #$FF
        clc
        adc #1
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
        jsr AbsU
        sta t3
        lsr
        tax
        lda SinTab,x
        sta sinM
        ldx ropeL
        jsr Mul8
        asl mulLo
        rol mulHi               ; 2 L |sin|
        bit angHi
        bmi .left
        lda mulLo
        sta cxLo
        lda mulHi
        clc
        adc ancX
        sta cxHi
        jmp .y
.left
        lda #0
        sec
        sbc mulLo
        sta cxLo
        lda ancX
        sbc mulHi
        sta cxHi
.y
        lda #64                 ; cos = SinTab[(64 - |u|) / 2]
        sec
        sbc t3
        lsr
        tax
        lda SinTab,x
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

; Release: let go. v16 = asr(3 L w, 11), vx = asr(v16 cos, 3),
; vy = -asr(v16 sin, 3). You face the way you fly.
        SUBROUTINE
Release
        lda wLo
        sta ma
        lda wHi
        sta ma+1
        lda ropeL
        asl
        adc ropeL               ; 3 L: C is clear, L is at most 64
        jsr SMul
        ldx #3                  ; asr 11: the top two bytes, shifted 3
.s
        lda p2
        cmp #$80
        ror p2
        ror p1
        dex
        bne .s
        lda p1
        ldy p2
        sty t1                  ; the sign of v16
        bpl .vPos
        jsr NegAY
.vPos
        sta t0                  ; |v16|, at most 168
        jsr CosMag
        ldx t1
        jsr .part
        sta vxLo
        sty vxHi
        jsr SinMag
        lda t1                  ; v16 sin has the signs of both
        eor angHi
        tax
        lda SinTab,y            ; (SinMag left the index in Y)
        jsr .part
        jsr NegAY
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
.part                           ; Y:A = asr(+-|v16| * A, 3), the sign in X bit 7
        stx t2
        ldx t0
        jsr Mul8
        bit t2
        bpl .shift
        lda mulLo               ; a negative product rounds down
        clc
        adc #7
        sta mulLo
        bcc .shift
        inc mulHi
.shift
        lsr mulHi
        ror mulLo
        lsr mulHi
        ror mulLo
        lsr mulHi
        ror mulLo
        lda mulLo
        ldy mulHi
        bit t2
        bpl .rts
        jmp NegAY
.rts
        rts

; WFromVx: w = asr(p, 5) - asr(p, 7), p = vx * KTab[L / 4]: sideways speed
; as angular speed, 41 / L.
        SUBROUTINE
WFromVx
        lda vxLo
        sta ma
        lda vxHi
        sta ma+1
        lda ropeL
        lsr
        lsr
        tax
        lda KTab,x
        jsr SMul
        ldx #3                  ; p >> 5: three left, the low byte dropped
.s
        asl p0
        rol p1
        rol p2
        dex
        bne .s
        lda p1
        sta wLo
        lda p2
        sta wHi
        ldx #2                  ; less p >> 7: that, two more right
        jsr AsrW
        jsr NegAY
        ldx #wLo
        jmp Add16

; AsrW: Y:A = asr(w, X).
        SUBROUTINE
AsrW
        lda wLo
        sta t0
        lda wHi
        sta t1
.s
        lda t1
        cmp #$80
        ror t1
        ror t0
        dex
        bne .s
        lda t0
        ldy t1
        rts

; SMul: ma (signed 16) times A (unsigned 8) -> p2:p1:p0, signed, exact.
; Leaves the sign of ma in sgn bit 7. NegP: p = -p.
        SUBROUTINE
SMul
        sta mb
        lda ma+1
        sta sgn
        bpl .pos
        ldx #ma
        jsr Neg16
.pos
        lda ma
        ldx mb
        jsr Mul8
        lda mulLo
        sta p0
        lda mulHi
        sta p1
        lda #0
        sta p2
        lda ma+1
        beq .sign
        ldx mb
        jsr Mul8
        lda mulLo
        clc
        adc p1
        sta p1
        lda mulHi
        adc #0
        sta p2
.sign
        bit sgn
        bmi NegP
        rts
NegP
        ldx #p0
        jsr Neg16
        lda #0
        sbc p2                  ; the borrow from Neg16 carries on
        sta p2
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
        cmp t0
        bcc .swap
        ldx t0                  ; A is the larger
        jmp .sum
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

Bits    .byte $01, $02, $04, $08, $10, $20, $40, $80

; FloorAt: X = pixel -> A nonzero, Z clear, if there is floor there.
        SUBROUTINE
FloorAt
        cpx #160
        bcs .no
        jsr PFLook
        and floorPF0,y
        rts
.no
        lda #0
        rts

; RoofTest: X = pixel, Y = roof row -> Z clear if rock. Y = the byte's
; index from roofPF0, t1 = the mask.
        SUBROUTINE
RoofTest
        sty t0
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

; RoofUnder: X = pixel -> A = the first pair below the roof there.
        SUBROUTINE
RoofUnder
        jsr PFLook
        sta t1
        tya
        asl
        asl
        ora #3
        tay
        ldx #16
.r
        lda roofPF0,y
        and t1
        bne .found
        dey
        txa
        sec
        sbc #4
        tax
        bne .r
.found
        txa
        rts

; ---------------------------------------------------------------------
; BuildRoom: the room from roomSeed, as room_bytes() in the model. The
; roof is a random walk over 20 columns of 4 pixels, each 0 to 4 rows
; deep; the playfield mirrors it. About 1,500 cycles, so it runs in a frame
; of its own. The column's height stays in X; each row's bit is the carry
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
        lda #0
        sta roofPF0
        sta roofPF0+1
        sta roofPF0+2
        sta roofPF0+3
        ldx #2                  ; the height starts at 2
        ldy #4
.c0
        jsr RoofStep
        cpx #1
        ror roofPF0
        cpx #2
        ror roofPF0+1
        cpx #3
        ror roofPF0+2
        cpx #4
        ror roofPF0+3
        dey
        bne .c0
        ldy #8
.c1
        jsr RoofStep
        cpx #1
        rol roofPF1
        cpx #2
        rol roofPF1+1
        cpx #3
        rol roofPF1+2
        cpx #4
        rol roofPF1+3
        dey
        bne .c1
        ldy #8
.c2
        jsr RoofStep
        cpx #1
        ror roofPF2
        cpx #2
        ror roofPF2+1
        cpx #3
        ror roofPF2+2
        cpx #4
        ror roofPF2+3
        dey
        bne .c2
        lda #$F0                ; the floor: ledges always, the rest by bits 1-2
        sta floorPF0
        lda roomSeed
        lsr
        and #3
        tax
        lda roomIndex
        cmp echoIndex
        bne .floor
        ldx #3                  ; the echo's room: a void between the ledges
.floor
        lda FloorPF1,x
        sta floorPF1
        lda FloorPF2,x
        sta floorPF2
        rts

; RoofStep: two bits from the walk's LFSR. 00: X one less, 11: one more,
; held to 0 to 4. After a chimney (0) the bits are spent and X is 1.
        SUBROUTINE
RoofStep
        cpx #0
        bne .walk
        inx                     ; the roof comes back after a chimney
        lsr t0
        bcc .spent
        lda t0
        eor #ROOF_TAPS
        sta t0
.spent
        lsr t0
        bcc .rts
        bcs .tap
.walk
        lsr t0
        bcc .b1zero
        lda t0
        eor #ROOF_TAPS
        sta t0
        lsr t0                  ; 1?
        bcc .rts                ; 10: the same
        lda t0
        eor #ROOF_TAPS
        sta t0
        cpx #4                  ; 11: one more
        bcs .rts
        inx
        rts
.b1zero
        lsr t0                  ; 0?
        bcs .tap                ; 01: the same
        cpx #0                  ; 00: one less
        beq .rts
        dex
.rts
        rts
.tap
        lda t0
        eor #ROOF_TAPS
        sta t0
        rts

; ---------------------------------------------------------------------
; The run: the room change, the clock, deaths, what the climber touches,
; and the end with its mark. As the model's apply_change, step, die and end.

; ApplyChange: a side was crossed last frame: the next or last room, built.
        SUBROUTINE
ApplyChange
        lda roomChange
        sta entry
        bmi .left
        jsr NextRoom
        ldx roomIndex
        inx
        cpx #255
        bne .index
        ldx #0
        beq .index
.left
        jsr PrevRoom
        ldx roomIndex
        dex
        cpx #$FF
        bne .index
        ldx #254
.index
        stx roomIndex
        jsr BuildRoom
        lda #0
        sta roomChange
        sta pDir                ; a piton in flight is lost
        rts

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
        lda secLo
        sec
        sbc #1
        bcs .same
        dec secHi               ; minutes are one digit: binary is BCD
        lda #$59
.same
        sta secLo
        cld
        ora secHi
        bne .running
        jsr End                 ; A = 0: the echo not reached
        sec
        rts
.running
        clc
.rts
        rts

; Die: a life lost.
Die
        lda #DEAD
        sta pMode
        dec lives
        rts

; End: A = 1 if the echo was reached. The mark: that, and one each for two
; minutes or more left, six relics or more, and no life lost. At least 1.
        SUBROUTINE
End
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
        rts

; Objects: after the climber moves, the rail end in the echo's room, or a
; relic not yet collected.
        SUBROUTINE
Objects
        lda pMode
        cmp #DEAD
        beq .rts
        lda roomChange
        ora gState
        bne .rts
        lda cxHi
        cmp #160
        bcs .rts
        lda roomIndex
        cmp echoIndex
        bne .relic
        lda #RAIL_X
        ldy #RAIL_P
        jsr Touch
        bcs .rts
        lda #1                  ; the far side of the world
        jmp End
.relic
        jsr RelicHere
        bcc .rts
        sta t1
        stx t2
        lda #RELIC_X
        ldy #RELIC_P
        jsr Touch
        bcs .rts
        ldx t2
        lda relicBits,x
        ora t1
        sta relicBits,x
        sed
        lda relics
        clc
        adc #1
        sta relics
        cld
.rts
        rts

; Touch: A = x, Y = pair -> C clear if the hands are within TOUCH_X pixels
; and TOUCH_P pairs of it.
        SUBROUTINE
Touch
        sec
        sbc cxHi
        bcs .x
        eor #$FF
        adc #1
.x
        cmp #TOUCH_X+1
        bcs .rts
        tya
        sec
        sbc cyHi
        bcs .y
        eor #$FF
        adc #1
.y
        cmp #TOUCH_P+1
.rts
        rts

; RelicHere: C set if this room holds a relic not yet collected: room bits
; 5-7 are 101 and bits 0-4 number it. X = its byte of relicBits, A = its bit.
        SUBROUTINE
RelicHere
        lda roomSeed
        and #%11100000
        cmp #%10100000
        bne .no
        lda roomSeed            ; bits 3-4: the byte
        lsr
        lsr
        lsr
        and #3
        tax
        lda roomSeed
        and #7
        tay
        lda Bits,y
        and relicBits,x
        bne .no
        lda Bits,y
        sec
        rts
.no
        clc
        rts
