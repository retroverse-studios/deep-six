; game.inc: Rail Ghost's rules, ported from tools/railghost_model.py. Each
; routine does what the model's method of the same name does, in the same
; order, and gate 8 compares the two every frame. The numbers the author
; tunes are in tune.inc.
;
; States: WAIT before a run, PLAY, CRASH while the track flashes, OVER after.

WAIT            = 0
PLAY            = 1
CRASH           = 2
OVER            = 3
K_GAP           = 1
K_LOW           = 2
K_BATL          = 3
K_BATH          = 4
K_GAP2          = 5
K_GEM           = 6
K_CANOPY        = 7
LINE            = 400
LAST_PLAIN      = 4
WHEEL_BACK      = 5
JUMP_AIR        = JUMP_PX * 256
BAT_HIGH        = 6             ; rows a high bat flies above a low one
ROOF_SEED       = $A7           ; the roof's LFSR at power-on
BAR_STEP        = 2             ; the bar: 2 a segment,
BAR_FULL        = 25            ; and a column of its 32 every 25

; Start: at power-on. Game 1, waiting.
        SUBROUTINE
Start
        lda #ROOF_SEED          ; the roof's teeth, across the screen
        sta roofR
        ldy #32
.teeth
        jsr RoofStep
        dey
        bne .teeth
        lda #WAIT
                                ; and into NewRun
; NewRun: A = the state to start in. The line from its seed, the cart at
; its start, and the segments the screen shows made.
        SUBROUTINE
NewRun
        pha
        ldx #RunEnd-RunFrom-1   ; the run's bytes to 0
        lda #0
        sta pose                ; standing
        sta frameCnt            ; a bat's flaps and the ghost's frames count from here,
.clear                          ; so a run is the same whenever it starts
        sta RunFrom,x
        dex
        bpl .clear
        pla
        sta gState
        ldx variation
        lda SeedLo,x
        sta randLo
        lda SeedHi,x
        sta randHi
        lda Wicks,x             ; the game's spare wicks
        sta wicks
        lda #HEARTS
        sta hearts
        lda #0                  ; the bar empty
        sta pfA+3
        sta pfB+3
        sta pfC+3
        sta pfD+3
        lda #255
        sta fuel                ; lamp starts full
        sta since
        sta since+1
        lda #GHOST_START        ; the ghost far behind
        sta ghostD
        lda #NUDGE_REST         ; the cart at its rest place
        sta nudP
        lda #<SPEED_START
        sta spdF
        lda #>SPEED_START
        sta spdI
                                ; and into Generate
; Generate: make the next segment if it has reached the right of the
; screen, genSeg * 32 <= px + 111. One a frame at most: a new run starts
; three behind, and catches up on plain rail in its first three frames.
; The segment's object takes the slot.
        SUBROUTINE
Generate
        lda genLo               ; the segment's place: genSeg * 32
        sta s2
        lda genHi
        ldx #5
.mul
        asl s2
        rol
        dex
        bne .mul
        sta s3
        clc                     ; is it px + 111 or less?
        lda posL
        adc #111
        tay
        lda posH
        adc #0
        cpy s2
        sbc s3
        bcs .make
        rts
.make
        jsr NextSeg             ; Y = the kind, s4 = bats' company
        beq .none
        ldx KindSlot,y          ; its slot: the pit's, or the air's
        sty slotK,x
        lda s2
        sta slotLo,x
        lda s3
        sta slotHi,x
        txa
        bne .none
        lda s4
        sta slotN
.none
        rts

; NextSeg: the generator's step, Gen.next() in the model. -> Y = the
; segment's kind, Z set for plain. genSeg goes up by one.
        SUBROUTINE
NextSeg
        jsr Rand16              ; A = randLo
        and #7
        tax
        ldy CodeKind,x
        cpy #K_GAP              ; a gap is double when bit 1 is set
        bne .notGap
        lda randHi
        and #2
        beq .cap
        ldy #K_GAP2
        bne .cap
.notGap
        cpy #K_BATL             ; a bat: high when bit 0 is set, and kept when
        bne .notBat             ; (hi >> 2) & 3 is under the game's quarters
        lda randHi
        lsr
        bcc .low
        ldy #K_BATH
.low
        lda randHi
        and #$0C
        ldx variation
        cmp BatKeep,x
        bcc .cap
.toPlain
        jmp .plain
.notBat
        cpy #K_GEM              ; fuel, kept when (hi >> 4) & 7 is under the
        bne .cap                ; game's eighths
        lda randHi
        and #$70
        ldx variation
        cmp FuelKeep,x
        bcs .toPlain
.cap
        lda genHi               ; the cap by distance, and the plain end
        beq .opening
        cmp #>(LINE-LAST_PLAIN)
        bcc .spacing
        lda genLo
        cmp #<(LINE-LAST_PLAIN)
        bcs .toPlain
        bcc .spacing
.opening
        lda genLo
        cmp FromSeg,y
        bcc .toPlain
.spacing
        tya
        beq .count
        ldx #3                  ; the stretch: 0 to 63, 64 to 127, 128 to 255, 256 on
        lda genHi
        bne .stretch
        lda genLo
        asl
        rol
        rol
        and #3
        tax
        cpx #3
        bne .stretch
        dex
.stretch
        stx s5
        lda Mix,x               ; the least segments since the other kind: the stretch's,
        cmp AfterPit,y          ; or more for what the cart ducks after a pit
        bcs .mix
        lda AfterPit,y
.mix
        sta s4
        ldx KindSlot,y          ; its own kind SPACING segments apart
        lda since,x
        cmp #SPACING
        bcc .plain
        txa
        eor #1
        tax
        lda since,x
        cmp s4
        bcc .plain
        txa
        eor #1
        tax
        lda #0                  ; an object: its count from 0
        sta since,x
        sta s4                  ; and bats' company: bits 3 and 4, or alone when
        jsr IsBat               ; that is over the stretch
        bcs .count
        lda randLo
        lsr
        lsr
        lsr
        and #3
        cmp s5
        beq .company
        bcs .count
.company
        cpy #K_BATL             ; low bats, which the cart jumps, come one at a
        bne .kept               ; time: a jump over two has two frames to start in
        lda #0
.kept
        sta s4
        jmp .count
.plain
        ldy #0
.count
        inc since
        bne .sat
        dec since
.sat
        inc since+1
        bne .sat1
        dec since+1
.sat1
        inc genLo
        bne .rts
        inc genHi
.rts
        tya
        rts

; Logic: overscan. The model's Game.frame().
        SUBROUTINE
Logic
        inc frameCnt
        jsr ReadSwitches        ; A: bit 0 RESET pressed, bit 1 SELECT
        sta s5
        lda SWCHA               ; the stick and the button: 1 is held
        eor #$FF
        sta downNow             ; bit 5 down
        and #$10                ; bit 4 up, to bit 6
        asl
        asl
        sta s0
        lda INPT4
        eor #$80
        and #$80
        ora s0                  ; bit 7 fire, bit 6 up
        tax
        eor inPrev
        stx inPrev
        and inPrev
        sta edges               ; pressed this frame
        lsr s5
        bcc .noReset
        lda #PLAY
        jmp NewRun
.noReset
        lsr s5
        bcc .noSelect
        lda variation
        clc
        adc #1
        cmp #GAMES
        bcc .game
        lda #0
.game
        sta variation
        lda #WAIT
        jsr NewRun
        lda #$80                ; the waiting screen first, with the game's number,
        sta frameCnt            ; then the title card
        rts
.noSelect
        lda gState
        cmp #PLAY
        beq .play
        cmp #CRASH
        beq .crash
        bit edges               ; waiting, or over: fire starts a run
        bpl .done
        lda #PLAY
        jmp NewRun
.crash
        dec timer
        bne .done
        lda hearts
        bne .rideOn
        lda #OVER
        sta gState
.done
        rts
.rideOn                         ; a heart left: on from where it fell. The track
        lda #0                  ; clear, the generator's counts from 0, so nothing
        ldx #3                  ; comes for SPACING segments
.clear
        sta since,x             ; since and slotK, two bytes each
        dex
        bpl .clear
        ldx #4
.land
        sta airLo,x             ; airLo, airHi, wait, upMem and grace
        dex
        bpl .land
        jsr Caught              ; lost to the ghost: the cart to its rest place and
        bcs .track              ; the ghost GHOST_BACK behind
        lda #NUDGE_REST
        sta nudP
        lda #0
        sta nudF
        sta nvel
        lda #GHOST_BACK
        bne .ghost
.track
        lda ghostD              ; to the track: the ghost GHOST_CRASH nearer, to 16 behind
        cmp #GHOST_CRASH+16
        bcc .near
        sbc #GHOST_CRASH
        bcs .ghost
.near
        cmp #16
        bcc .kept
        lda #16
.ghost
        sta ghostD
.kept
        lda #PLAY
        sta gState
        rts
.play
        lda #0
        sta decided
        jsr Ride
        lda decided             ; a frame that decides a jump makes no segment: it comes next frame
        bne .done
        jmp Generate

; Prepare: the kernel's inputs. The model's Game.prepare().
        SUBROUTINE
Prepare
        lda airHi               ; the cart's height: air >> 10
        lsr
        lsr
        tay
        lda #RIDE
        sec
        sbc JumpArc,y
        sta cartG
        lda nudP                ; the cart's x, and the sleepers' phase: the scroll / 4
        clc
        adc #CART_X
        sta cartX
        lda posL
        lsr
        lsr
        and #3
        sta sleep

        lda #0                  ; daylight over segments 392..399 ($3100..$31FF)
        sta s4                  ; s4 = day (0..4). litLo stays 0: the rail shows back to the left
        sta s3                  ; s3 = reach/back daylight boost
        lda posH
        cmp #$31
        bcc .noDay
        bne .fullDay            ; >= 400
        lda posL
        lsr
        lsr
        lsr
        lsr
        lsr
        tax                     ; s - 392 (0..7)
        lsr
        clc
        adc #1
        sta s4                  ; day = (s - 392) // 2 + 1
        inx
        txa
        asl
        asl
        sta s3                  ; boost = (s - 391) * 4
        lda posL
        bmi .fullLit            ; s >= 396: full width
        bpl .dayDone
.fullDay
        lda #4
        sta s4
        bne .fullLit
.noDay
.dayDone
        lda s4                  ; the rock is dark grey under ground, and lighter in daylight
        beq .rock
        lda #COL_ROCK
.rock
        ora #COL_ROOF
        sta rockCol
        lda gState
        cmp #CRASH
        bne .calcLit
.fullLit
        lda #31
        sta litHi
        bne .litDone
.calcLit
        lda cartX               ; cb = (cartX - 16) >> 2 (4..12)
        sec
        sbc #16
        lsr
        lsr
        sta s0
        lda fuel
        lsr
        lsr
        lsr
        lsr
        sta s2                  ; fuel >> 4 (0..15)
        lsr
        clc
        adc s2                  ; (fuel >> 4) + (fuel >> 5) (0..22)
        adc s0                  ; litHi = min(31, cb + 3 + 1 + (fuel>>4) + (fuel>>5) + boost)
        adc #4
        adc s3
        cmp #32
        bcc .hiOk
        lda #31
.hiOk
        sta litHi
.litDone
        lda litHi               ; s5 = lightHi16 = 31 + (litHi + 1) * 4 (67..159)
        clc
        adc #1
        asl
        asl
        adc #31
        sta s5

        lda #0                  ; the thing in the air, by the edge rule and the lamp's reach
        sta objX
        sta laneK
        sta pitX
        lda #<ObjBlank
        sta objPtr
        sta pitPtr
        ldy slotK
        bne .air
        jmp .objDone
.air
        lda ObjOff,y            ; x + 16 = slot + OFF + 48 - px
        ldx #AIR
        jsr Rel
        bne .objDone            ; off the screen
        ldx #0                  ; X = its copies: bats' company
        jsr IsBat
        bcs .alone
        ldx slotN
.alone
        lda s0
        cmp ShowLo,y
        bcc .objDone
        clc                     ; all of it on the rail
        adc CopyW,x
        cmp ShowHi,y
        beq .chkLight
        bcs .objDone
.chkLight
        lda s0
        jsr IsBat               ; bats hide beyond the light
        bcs .shown
        cmp s5
        beq .shown
        bcs .objDone
.shown
        sec
        sbc #16
        sta objX
        stx s1
        tya
        asl
        asl
        asl
        ora KindNus,y
        ora s1
        sta laneK
        lda KindPic,y
        jsr IsBat
        bcs .pic
        lda slotLo              ; a bat: a row higher every other 16 pixels it flies,
        lsr                     ; and BAT_HIGH higher for a high bat
        lsr
        lsr
        lsr
        and #1
        cpy #K_BATH
        bne .lowBat
        adc #BAT_HIGH-1         ; C set
.lowBat
        sta s0
        lda frameCnt            ; its flap: eight frames each
        and #8
        beq .flapA
        lda #<BatB
        bne .flap
.flapA
        lda #<BatA
.flap
        sec
        sbc s0
.pic
        sta objPtr
.objDone
        lda hearts              ; ridden out, which no run with no heart has: the
        beq .noCanopy           ; canopy hangs at the mine's mouth
        lda gState
        cmp #OVER
        bne .noCanopy
        lda #CANOPY_X
        sta objX
        lda #K_CANOPY<<3|5      ; twice as wide
        sta laneK
        lda #<ObjCanopy
        sta objPtr
.noCanopy
        ldy slotK+PIT           ; the pit: black, at every x. x + 16 = slot + 48 - px
        beq .pitDone
        lda #48
        ldx #PIT
        jsr Rel
        bne .pitDone            ; off the screen
        lda s0
        beq .pitDone
        cmp #160
        bcs .pitDone
        sbc #15                 ; C clear: less 16
        bcs .pitX
        adc #160                ; leaving at the left: x + 160
.pitX
        sta pitX
        lda KindPic,y
        sta pitPtr
.pitDone

        lda #0                  ; the ghost: always on the screen in a run, an eighth of
        sta ghostOn             ; its gap behind the cart's rest place, on odd frames,
        jsr GhostGap            ; or far behind on a frame in 4
        eor #$FF
        sec
        adc #CART_X+NUDGE_REST-15
        sta ghostX
        lda gState
        cmp #PLAY
        bne .noGhost
        ldx #1
        lda ghostD
        bpl .m
        ldx #3
.m
        stx s2
        lda frameCnt
        and s2
        cmp #1
        bne .noGhost
        sta ghostOn
.noGhost
        ldy #1                  ; the track's light from fuel, and daylight
        lda fuel
        beq .baseOk
        ldy #3
        cmp #32
        bcc .baseOk
        ldy #4
.baseOk
        tya                     ; base = 4 (fuel>=32), 3 (1..31), 1 (0)
        clc
        adc s4                  ; + day
        cmp #5
        bcc .mCap
        lda #4
.mCap
        tay
        lda LightMask,y
        sta mask
        lda gState
        cmp #CRASH
        bne .digits
        lda timer               ; a crash: the track flashes
        and #8
        beq .crashLit
        lda #$FF
.crashLit
        eor #$FF
        sta mask
.digits
        lda warn                ; channel 0 warnings: there is none but in a run
        beq .mute
        tay
        lsr
        lsr
        lsr
        lsr
        tax                     ; warnKind 1..5
        lda WarnC,x
        sta AUDC0
        lda WarnF,x
        sta AUDF0
        cpx #4                  ; bats (4, 5): a squeak twice, silent for timer 5..7
        bcc .onVol
        tya
        and #$0F
        cmp #5
        bcc .onVol
        cmp #8
        bcc .mute
.onVol
        lda WarnV,x
        bne .setVol
.mute
        lda #0
.setVol
        sta AUDV0
        rts

; Crash: a heart is lost, or all of them to the ghost, and the track
; flashes.
        SUBROUTINE
Crash
        dec hearts
        lda #CRASH
        sta gState
        lda #CRASH_FRAMES
        sta timer
        lda #0
        sta warn
        rts

; Caught: C clear if the ghost touches the cart: where it shows and the
; cart's place in its window come to the rest place or less.
        SUBROUTINE
Caught
        jsr GhostGap
        clc
        adc nudP
        cmp #NUDGE_REST+1
        rts

; Rel: s0 = slot X's place plus A, less the scroll. Z clear if it is not
; within 256 of it. Keeps Y.
        SUBROUTINE
Rel
        clc
        adc slotLo,x
        sta s0
        lda slotHi,x
        adc #0
        sta s1
        sec
        lda s0
        sbc posL
        sta s0
        lda s1
        sbc posH
        rts

; Side: Y = 0 with the cart at its rest place, 1 in front of it, 2 behind.
        SUBROUTINE
Side
        lda nudP
        cmp #NUDGE_REST
        bcc .behind
        bne .front
        lda nudF
        bne .front
        ldy #0
        rts
.front
        ldy #1
        rts
.behind
        ldy #2
        rts
DriftOf
        .byte 0, <-NUDGE_DRIFT, NUDGE_DRIFT

; Ride: a frame of the run. The model's Game.ride().
        SUBROUTINE
Ride
        bit edges
        bvc .noUp
        lda #JUMP_EARLY
        sta upMem
        bne .upDone
.noUp
        lda upMem
        beq .upDone
        dec upMem
.upDone
        inc fuelTick            ; lamp burns down 1 every FUEL_TICK frames
        lda fuelTick
        cmp #FUEL_TICK
        bcc .fuelDone
        lda #0
        sta fuelTick
        lda fuel
        beq .fuelDone
        dec fuel
        bne .fuelDone
        lda wicks               ; out: a spare wick relights it, once each
        beq .fuelDone
        dec wicks
        lda #WICK_FUEL
        sta fuel
.fuelDone
        lda fuel                ; the ghost: nearer as the fuel runs low, further as
        lsr                     ; it is high, by GhostRate[fuel / 32]
        lsr
        lsr
        lsr
        lsr
        tax
        lda GhostRate,x
        tay
        clc
        adc ghostF
        sta ghostF
        tya
        bmi .nearer
        bcc .ghostDone
        inc ghostD
        bne .ghostDone
        lda #$FF                ; held at 255 and 255 256ths
        sta ghostD
        sta ghostF
        bne .ghostDone
.nearer
        bcs .ghostDone          ; no borrow
        lda ghostD
        beq .at0
        dec ghostD
        bcc .ghostDone
.at0
        sta ghostF              ; held at 0
.ghostDone
        jsr Caught              ; it touches the cart: its gap closed, or the cart
        bcs .free               ; nudged back to it
        jmp Crash               ; it has reached the cart
.free
        clc                     ; the cart's back on the track: the scroll and the nudge
        lda posL
        adc nudP
        sta backL
        lda posH
        adc #0
        sta backH
        lda airLo               ; riding: on the rail, not in a jump
        ora airHi
        sta riding              ; 0 when riding
        lda slotK               ; what the latches say it touched in the air:
        bit hitU
        bpl .noAir
        cmp #K_GEM              ; lamp fuel flame: adds light and relights a dead lamp
        beq .fuel
        cmp #K_LOW              ; a dip or a bat ends the run
        bcc .noAir
        cmp #K_BATH+1
        bcs .noAir
.crash
        jmp Crash
.fuel
        clc
        lda fuel
        adc #FUEL_ADD
        bcc .fuelCap
        lda #255
.fuelCap
        sta fuel
        lda #0
        sta slotK
.noAir
        bit hit                 ; and under it: its wheels over the pit, while it rides
        bvc .noHole
        lda slotK+PIT
        beq .noHole
        lda riding
        bne .noHole
        inc grace
        lda grace
        cmp #LATE_GRACE+1
        bcs .crash
        bcc .jump
.noHole
        lda #0
        sta grace

.jump                           ; up on the rail jumps, or waits for the edge
        lda riding
        beq .onRail
        jmp .move
.onRail
        lda upMem
        beq .toWaiting
        lda wait
        beq .decide
.toWaiting
        jmp .waiting
.decide
        lda #0
        sta upMem
        inc decided
        jsr Edge                ; s1:s0 the edge, C set if the object is a hole
        bcc .jumpNow
        sec                     ; ahead = edge * 256 - (back * 256 + posF): 0 < it <= JUMP_EARLY * v
        lda s0
        sbc backL
        sta s2
        lda s1
        sbc backH
        bne .jumpNow            ; behind, or 256 or more ahead
        lda #0
        sec
        sbc posF
        sta s3                  ; s2:s3, hi:lo
        lda s2
        sbc #0
        sta s2
        bcc .jumpNow            ; behind
        ora s3
        beq .jumpNow            ; at it
        lda #0                  ; JUMP_EARLY * v, in s5:s4
        sta s4
        sta s5
        ldy #JUMP_EARLY
.times
        clc
        lda s4
        adc spdF
        sta s4
        lda s5
        adc spdI
        sta s5
        dey
        bne .times
        lda s4                  ; ahead <= it?
        cmp s3
        lda s5
        sbc s2
        bcc .jumpNow            ; JUMP_EARLY * v < ahead
        clc                     ; and back + JUMP_PX + 5 < the hole's end
        ldy slotK+PIT
        lda slotLo+PIT
        adc HoleEnd,y
        sta s2
        lda slotHi+PIT
        adc #0
        sta s3
        clc
        lda backL
        adc #JUMP_PX+WHEEL_BACK
        sta s4
        lda backH
        adc #0
        sta s5
        lda s4
        cmp s2
        lda s5
        sbc s3
        bcs .jumpNow
        lda #1
        sta wait
        bne .waiting
.jumpNow
        lda #<JUMP_AIR
        sta airLo
        lda #>JUMP_AIR
        sta airHi
.waiting
        lda wait                ; the edge reached: jump now
        beq .move
        jsr Edge
        clc                     ; ((back * 256 + posF) + v) / 256 >= edge
        lda posF
        adc spdF
        lda backL
        adc spdI
        sta s2
        lda backH
        adc #0
        sta s3
        lda s2
        cmp s0
        lda s3
        sbc s1
        bcc .move
        lda #0
        sta wait
        beq .jumpNow            ; and from there to .move, with nothing waiting

.move
        lda posL                ; the move
        sta s0
        clc
        lda posF
        adc spdF
        sta posF
        lda posL
        adc spdI
        sta posL
        bcc .sameH
        inc posH
.sameH
        sec                     ; the jump runs down by the speed, to 0
        lda airLo
        sbc spdF
        sta airLo
        lda airHi
        sbc spdI
        sta airHi
        bcs .landed
        lda #0
        sta airLo
        sta airHi
.landed
        lda s0                  ; the roof's teeth, a column every 4 pixels
        eor posL
        and #$FC
        beq .roofDone
        jsr RoofStep
.roofDone
        jsr Side                ; the nudge: its speed builds toward the stick's
        ldx #NUDGE_TOP
        lda downNow
        bmi .held               ; right: forward
        ldx #<-NUDGE_TOP
        asl
        bmi .held               ; left: back
        ldx DriftOf,y           ; let go: it drifts to rest
        jmp .target
.held
        ldy #0
.target
        txa
        sec
        sbc nvel                ; the target less the speed: NUDGE_ACC of it at the most
        bmi .slower
        cmp #NUDGE_ACC
        bcc .step
        lda #NUDGE_ACC
        bne .step
.slower
        cmp #<-NUDGE_ACC
        bcs .step
        lda #<-NUDGE_ACC
.step
        clc
        adc nvel
        sta nvel
        ldx #0                  ; the place: plus the speed * 4, in 256ths
        lda nvel
        bpl .ahead
        dex
.ahead
        stx s3
        asl
        rol s3
        asl
        rol s3
        clc
        adc nudF
        sta nudF
        lda s3
        adc nudP
        sta nudP
        bmi .toBack             ; behind the window
        cmp #NUDGE_RANGE
        bcc .inside
        bne .toFront
        lda nudF
        beq .inside
.toFront
        lda #NUDGE_RANGE
        bne .put
.toBack
        lda #0
.put
        sta nudP
        lda #0
        sta nudF
        sta nvel
.inside
        tya                     ; let go, and not at rest before: it stops at its
        beq .nudged             ; rest place when it reaches it
        sty s2
        jsr Side
        cpy s2
        beq .nudged
        lda #NUDGE_REST
        ldy #0
        beq .put
.nudged
        lda s0                  ; a new segment under the scroll
        eor posL
        and #$E0
        beq .sameSeg
        lda barAcc              ; the bar: 32 columns over the 400 segments
        clc
        adc #BAR_STEP
        cmp #BAR_FULL
        bcc .barDone
        sbc #BAR_FULL           ; C stays set: a column more, from the left
        ror pfA+3
        rol pfB+3
        ror pfC+3
        rol pfD+3
.barDone
        sta barAcc
        lda posL                ; every 16th raises the speed
        and #$E0
        bne .notStep
        lda posH
        lsr
        bcs .notStep
        clc
        lda spdF
        adc #<SPEED_STEP
        sta spdF
        lda spdI
        adc #>SPEED_STEP
        sta spdI
        lda spdF
        cmp #<SPEED_TOP
        lda spdI
        sbc #>SPEED_TOP
        bcc .notStep
        lda #<SPEED_TOP
        sta spdF
        lda #>SPEED_TOP
        sta spdI
.notStep
        lda posH                ; the 400th is daylight
        cmp #>(LINE*32)
        bcc .sameSeg
        lda #OVER
        sta gState
        lda #0
        sta warn
.sameSeg
        lda warn                ; tick active warning sound
        and #$0F
        beq .warnTickDone
        dec warn
        lda warn
        and #$0F
        bne .warnTickDone
        sta warn
.warnTickDone
        lda #0                  ; the pit's warning, a segment ahead of the cart
        sta s4
        ldx #PIT
        jsr Warn
        lda #0                  ; bats fly at the cart: s4 = how far this frame
        sta s4
        ldy slotK
        jsr IsBat
        bcs .flown
        ldx variation
        lda BatSpeed,x
        ldy posH                ; half speed for the first BAT_EARLY segments: a
        cpy #>(BAT_EARLY*32)    ; pixel every other frame at speed 1
        bcs .full
        sta s4
        lda frameCnt
        lsr
        lda s4
        adc #0
        lsr
.full
        sta s4
        sec
        lda slotLo
        sbc s4
        sta slotLo
        bcs .flown
        dec slotHi
.flown
        ldx #AIR                ; a dip's warning, a segment ahead, or a bat's,
        jsr Warn                ; BAT_WARN ahead
        ldy slotK               ; bats go once slot + 64 < px, well off the left
        jsr IsBat
        bcs .pose
        clc
        lda slotLo
        adc #64
        tax
        lda slotHi
        adc #0
        cpx posL
        sbc posH
        bcs .pose
        lda #0
        sta slotK
.pose
        ldy #0                  ; ducking: down held, on the rail
        lda downNow
        and #$20
        beq .duck
        lda airLo
        ora airHi
        bne .duck
        iny
.duck
        sty pose
        rts

; Warn: slot X's warning, if the cart's back has just come within its
; distance of the object: a segment for a pit or a dip, BAT_WARN for a bat.
; s4 = how far a bat flew this frame.
        SUBROUTINE
Warn
        ldy gState              ; PLAY is 1
        dey
        bne .gone
        ldy slotK,x
        lda WarnInit,y
        beq .gone
        lda #32
        jsr IsBat
        bcs .dist
        lda #BAT_WARN
.dist
        sta s5
        sec                     ; s1:s0 = trig = slotX - the distance
        lda slotLo,x
        sbc s5
        sta s0
        lda slotHi,x
        sbc #0
        sta s1
        sec                     ; old back - the bat's flight < trig
        lda backL
        sbc s4
        tay
        lda backH
        sbc #0
        cpy s0
        sbc s1
        bcs .gone
        clc                     ; trig <= d_new = px + nudP
        lda posL
        adc nudP
        sta s2
        lda posH
        adc #0
        sta s3
        lda s2
        cmp s0
        lda s3
        sbc s1
        bcc .gone
        ldy slotK,x
        cpy #K_GAP
        bne .set
        bit SWCHB
        bvs .gone               ; left difficulty A silences plain gaps
.set
        lda WarnInit,y
        sta warn
.gone
        rts

; Edge: s1:s0 = where the cart's back is when its front wheel reaches the
; pit, slot + EdgeOff. C set if there is a pit.
        SUBROUTINE
Edge
        ldy slotK+PIT
        bne .hole
        clc
        rts
.hole
        clc
        lda slotLo+PIT
        adc EdgeOff,y
        sta s0
        lda slotHi+PIT
        adc #$FF                ; the offset is less than 0
        sta s1
        sec
        rts
