; game.inc: Rail Ghost's rules, ported from tools/railghost_model.py. Each
; routine does what the model's method of the same name does, in the same
; order, and gate 8 compares the two every frame. The numbers the author
; tunes are in tune.inc.
;
; States: WAIT before a run, PLAY, CRASH while the lane flashes, OVER after.

WAIT            = 0
PLAY            = 1
CRASH           = 2
OVER            = 3
K_GAP           = 1
K_BEAM          = 2
K_JUP           = 3
K_JDOWN         = 4
K_LANTERN       = 5
K_GEM           = 6
K_BARRICADE     = 7
K_GAP2          = 8
LINE            = 400
FIRST_JUNCTION  = 40
QUIET_FROM      = 36
QUIET_TO        = 44
LAST_PLAIN      = 4
START_LANE      = 1
WHEEL_BACK      = 5
JUMP_AIR        = JUMP_PX * 256

; Start: at power-on. Game 1, waiting.
        SUBROUTINE
Start
        lda #COL_ROCK
        sta rockCol
        lda #3                  ; no ghost until M5
        sta ghostLane
        lda #WAIT
        jsr NewRun
        jmp Prepare

; NewRun: A = the state to start in. The line from its seed, the cart at
; its start, and the segments the screen shows made.
        SUBROUTINE
NewRun
        pha
        ldx #RunEnd-RunFrom-1   ; the run's bytes to 0
        lda #0
        sta pose                ; standing
.clear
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
        lda #255
        ldx #LANES-1
.lanes
        sta since,x
        dex
        bpl .lanes
        lda #<SPEED_START
        sta spdF
        lda #>SPEED_START
        sta spdI
        lda #START_LANE
        sta lane
        sta dest
                                ; and into Generate
; Generate: make the next segment if it has reached the right of the
; screen, genSeg * 32 <= px + 111. One a frame at most: a new run starts
; three behind, and catches up on plain rail in its first three frames.
; A segment's objects take their lanes' slots.
        SUBROUTINE
Generate
        clc                     ; (px + 111) / 32
        lda posL
        adc #111
        sta s0
        lda posH
        adc #0
        ldx #5
.div
        lsr
        ror s0
        dex
        bne .div
        sta s1                  ; s1:s0 is the last segment the screen reaches
        lda s0
        cmp genLo
        lda s1
        sbc genHi
        bcs .make               ; genSeg <= the last
        rts
.make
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
        jsr NextSeg
        ldx #LANES-1
.slot
        lda kinds,x
        beq .none
        sta slotK,x
        lda s2
        sta slotLo,x
        lda s3
        sta slotHi,x
.none
        dex
        bpl .slot
        rts

; NextSeg: the generator's step, Gen.next() in the model. kinds is the
; segment's three objects. genSeg goes up by one.
; jok,x bit 0: the lane's last object is a junction, and nothing has led in
; since. Bits 7..1: a waiting break in lane x (bit 7 set, bits 4..1 the pit
; kind shifted left 1), waiting for lane x+1 to clear.
        SUBROUTINE
NextSeg
        jsr Rand16              ; A = randLo
        tay
        lda genHi               ; quiet windows: 36..44 and the last four
        bne .hiCheck
        lda genLo
        cmp #QUIET_FROM
        bcc .gen
        cmp #QUIET_TO+1
        bcc .quiet
        bcs .gen
.hiCheck
        lda genLo
        cmp #<(LINE-LAST_PLAIN)
        bcc .gen
.quiet                          ; A = genLo; 40 can only come with genHi = 0
        ldx #0
        stx kinds
        stx kinds+1
        stx kinds+2
        stx s4
        cmp #FIRST_JUNCTION
        bne .toCount
        ldy #K_JDOWN            ; the first junction, placed in lane 1
        lda randHi
        and #8
        beq .down
        ldy #K_JUP
.down
        sty kinds+1
        jmp .farPass            ; s4 becomes 1 or 4, so .fire will not fire
.toCount
        jmp .countPass
.gen
        tya
        and #7
        sta kinds
        tya
        lsr
        lsr
        lsr
        and #7
        sta kinds+1
        lda randHi              ; (lo >> 6 | hi << 2) & 7
        asl
        asl
        sta s4
        tya
        rol
        rol
        rol
        and #3
        ora s4
        and #7
        sta kinds+2
        ldx #LANES-1
.lane
        lda since,x             ; spacing, and a junction's far end
        cmp #SPACING
        bcc .plain
        lda far,x
        bne .plain
        lda kinds,x
        cmp #K_BEAM             ; nothing hangs unless a pit is above it
        beq .plain
        cmp #K_JUP              ; no junction out of the top or the bottom lane
        bne .notUp
        cpx #0
        beq .plain
.notUp
        cmp #K_JDOWN
        bne .notDown
        cpx #LANES-1
        beq .plain
.notDown
        cmp #K_BARRICADE        ; a barricade: only after its lane's junction
        bne .notBar
        lda jok,x
        lsr
        bcc .plain
        lda since,x
        cmp #BARRICADE_AFTER+1
        bcs .plain
        bcc .cap
.notBar
        cmp #K_LANTERN          ; lanterns half as often
        bne .notLan
        lda randHi
        and #4
        beq .plain
        bne .cap
.notLan
        cmp #K_GAP              ; a double gap
        bne .cap
        lda randHi
        and #2
        beq .cap
        lda #K_GAP2
        sta kinds,x
.cap
        lda genHi               ; the cap by distance
        bne .reqCheck
        ldy kinds,x
        txa                     ; lane 0 pits drop pieces into lane 1: from segment 24
        bne .from
        cpy #K_GAP
        bne .from
        iny                     ; FromSeg[K_BEAM] = 24
.from
        lda genLo
        cmp FromSeg,y
        bcc .plain
.reqCheck
        cpx #LANES-1            ; an upper-lane pit waits for the lane under it
        beq .next
        lda kinds,x
        cmp #K_GAP
        beq .req
        cmp #K_GAP2
        bne .next
.req
        ldy jok,x
        bmi .plain              ; already waiting
        asl                     ; K_GAP(1)->$02, K_GAP2(8)->$10
        ora #$80
        ora jok,x
        sta jok,x
.plain
        lda #0
        sta kinds,x
.next
        dex
        bpl .lane

        ldx #LANES-2            ; keep a waiting pair's two lanes clear
.sup
        lda jok,x
        bpl .supNext
        lda #0
        sta kinds,x
        sta kinds+1,x
.supNext
        dex
        bpl .sup

.farPass
        ldy #0                  ; a junction's far end is plain rail
        sty s4                  ; bits 0 to 2: entered
        ldx #0
.far
        lda kinds,x
        cmp #K_JUP
        beq .up
        cmp #K_JDOWN
        bne .farNext
        sty kinds+1,x           ; down: the lane under it
        lda EnterBit+1,x
        bne .enter
.up
        sty kinds-1,x
        lda EnterBit-1,x
.enter
        ora s4
        sta s4
.farNext
        inx
        cpx #LANES
        bcc .far

        ldx #LANES-2            ; fire a waiting pair when both lanes are clear
.fire
        ldy jok,x
        bpl .fireNext
        lda since,x
        cmp #SPACING
        bcc .fireNext
        lda since+1,x
        cmp #SPACING
        bcc .fireNext
        lda far,x
        ora far+1,x
        ora kinds+1,x
        ora s4
        bne .fireNext
        sta jok,x               ; A = 0: clear the waiting break
        tya
        and #$7E
        lsr
        sta kinds,x
        lda #K_BEAM
        sta kinds+1,x
.fireNext
        dex
        bpl .fire

.countPass
        ldx #LANES-1            ; each lane's counters
.count
        lda far,x
        beq .farDone
        dec far,x
.farDone
        lda s4
        and EnterBit,x
        beq .notEntered
        lda #FAR_END-1
        sta far,x
        lsr jok,x               ; clear bit 0, keep any waiting break
        asl jok,x
.notEntered
        lda kinds,x
        beq .keep
        ldy #0
        sty since,x
        lsr jok,x
        asl jok,x
        cmp #K_JUP
        beq .isJ
        cmp #K_JDOWN
        bne .keep
.isJ
        inc jok,x
.keep
        inc since,x
        bne .sat
        dec since,x
.sat
        dex
        bpl .count
        inc genLo
        bne .rts
        inc genHi
.rts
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
        jsr NewRun
        jmp Prepare
.noReset
        lsr s5
        bcc .noSelect
        lda variation
        clc
        adc #1
        and #3
        sta variation
        lda #WAIT
        jsr NewRun
        jmp Prepare
.noSelect
        lda gState
        cmp #PLAY
        beq .play
        cmp #CRASH
        beq .crash
        bit edges               ; waiting, or over: fire starts a run
        bpl Prepare
        lda #PLAY
        jsr NewRun
        jmp Prepare
.crash
        dec timer
        bne Prepare
        lda #OVER
        sta gState
        jmp Prepare
.play
        lda #0
        sta decided
        jsr Ride
        lda decided             ; a frame that decides a jump makes no segment: the two
        bne Prepare             ; together leave overscan too little time. It comes next frame
        jsr Generate
                                ; and into Prepare

; Prepare: the kernel's inputs. The model's Game.prepare().
        SUBROUTINE
Prepare
        ldx lane                ; the cart's height
        lda LaneRide,x
        ldy slide
        beq .notSliding
        sta s0
        lda #LANE_CHANGE
        sec
        sbc slide
        tay
        lda dest
        cmp lane
        lda s0
        bcc .upward
        clc
        adc SlideG,y
        bcc .height
.upward
        sec
        sbc SlideG,y
        jmp .height
.notSliding
        sta s0
        lda airHi               ; air >> 10
        lsr
        lsr
        tay
        lda s0
        sec
        sbc JumpArc,y
.height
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

        ldx #LANES-1            ; each lane's object, by the edge rule
.obj
        lda #0
        sta objX,x
        sta laneK,x
        ldy slotK,x
        beq .objNext
        clc                     ; x + 16 = slot + OFF + 48 - px
        lda slotLo,x
        adc ObjOff,y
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
        bne .objNext            ; off the screen
        lda s0
        cmp ShowLo,y
        bcc .objNext
        cmp ShowHi,y
        beq .shown
        bcs .objNext
.shown
        sec
        sbc #16
        bcs .placed
        adc #160                ; a gap leaving at the left: x + 160
.placed
        sta objX,x
        tya
        asl
        asl
        asl
        ora KindNus,y
        sta laneK,x
.objNext
        dex
        bpl .obj

        lda #$FF                ; the masks: full, but for a crashed lane flashing
        sta mask
        sta mask+1
        sta mask+2
        lda gState
        cmp #CRASH
        bne .digits
        lda timer
        and #8
        beq .digits
        ldx crashLane
        lda #0
        sta mask,x
.digits
        lda segHi               ; the strip: four digits of distance, a blank, the game
        lsr
        lsr
        lsr
        lsr
        sta digs
        lda segHi
        and #$0F
        sta digs+1
        lda segLo
        lsr
        lsr
        lsr
        lsr
        sta digs+2
        lda segLo
        and #$0F
        sta digs+3
        lda #GLYPH_BLANK
        sta digs+4
        ldx variation
        inx
        stx digs+5
        rts

; Crash: the run ends here, and the lane flashes.
        SUBROUTINE
Crash
        lda #CRASH
        sta gState
        lda #CRASH_FRAMES
        sta timer
        lda lane
        sta crashLane
        rts

; Ride: a frame of the run. The model's Game.ride().
        SUBROUTINE
Ride
        bit edges               ; fire and up remembered
        bpl .noFire
        lda #FIRE_EARLY
        sta fireMem
        bne .fireDone
.noFire
        lda fireMem
        beq .fireDone
        dec fireMem
.fireDone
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
        clc                     ; the cart's back on the track: the scroll and the nudge
        lda posL
        adc nudP
        sta backL
        lda posH
        adc #0
        sta backH
        lda slide               ; riding: on the rail, not in a slide or a jump
        ora airLo
        ora airHi
        sta riding              ; 0 when riding
        ldx lane
        lda slotK,x
        sta kind
        lda slide               ; what the latches say it touched
        bne .noHole
        bit hit
        bvc .noHole
        lda kind
        cmp #K_GAP
        beq .hole
        cmp #K_GAP2
        beq .hole
        cmp #K_BEAM
        beq .crash
        cmp #K_BARRICADE
        beq .crash
        cmp #K_LANTERN
        beq .lantern
        cmp #K_GEM
        bne .noHole
        inc gems
        bne .take               ; gems stay under 256
.lantern
        inc lanterns
.take
        lda #0
        sta slotK,x
        beq .noHole
.crash
        jmp Crash
.hole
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
        jsr Edge                ; s1:s0 the edge, C set if the lane holds a hole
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
        ldy kind
        lda slotLo,x
        adc HoleEnd,y
        sta s2
        lda slotHi,x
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
        lda #<JUMP_AIR
        sta airLo
        lda #>JUMP_AIR
        sta airHi
        lda #0
        sta wait

.move
        lda posL                ; the move
        sta s0
        lda posH
        sta s1
        clc
        lda posF
        adc spdF
        sta posF
        lda posL
        adc spdI
        sta posL
        lda posH
        adc #0
        sta posH
        lda airLo               ; the jump runs down by the speed
        ora airHi
        beq .landed
        sec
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
        lda slide
        beq .slid
        dec slide
        bne .slid
        lda dest
        sta lane
.slid
        ldx #NUDGE_TOP          ; the nudge: its speed builds toward the stick's
        lda downNow
        bmi .target             ; right: forward
        ldx #<-NUDGE_TOP
        asl
        bmi .target             ; left: back
        ldx #0
        lda nudP
        ora nudF
        beq .target
        ldx #<-NUDGE_DRIFT      ; let go: it drifts back to rest
.target
        stx s2
        txa
        sec
        sbc nvel                ; the target less the speed
        beq .velDone
        bmi .slower
        cmp #NUDGE_ACC
        bcc .snap
        lda nvel
        clc
        adc #NUDGE_ACC
        sta nvel
        jmp .velDone
.slower
        cmp #<-NUDGE_ACC
        bcs .snap
        lda nvel
        sec
        sbc #NUDGE_ACC
        sta nvel
        jmp .velDone
.snap
        lda s2
        sta nvel
.velDone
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
        bmi .toRest             ; behind the rest place
        cmp #NUDGE_RANGE
        bcc .nudged
        bne .toFront
        lda nudF
        beq .nudged
.toFront
        lda #NUDGE_RANGE
        sta nudP
        lda #0
        sta nudF
        sta nvel
        beq .nudged
.toRest
        lda #0
        sta nudP
        sta nudF
        sta nvel
.nudged
        lda s0                  ; a new segment under the scroll
        eor posL
        and #$E0
        beq .sameSeg
        sed
        clc
        lda segLo
        adc #1
        sta segLo
        lda segHi
        adc #0
        sta segHi
        cld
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
.sameSeg
        lda slide               ; a junction's ramp crossed: the old back < slot <= the back
        bne .pose
        ldx lane
        lda slotK,x
        cmp #K_JUP
        beq .junction
        cmp #K_JDOWN
        bne .pose
.junction
        sta kind
        lda backL
        cmp slotLo,x
        lda backH
        sbc slotHi,x
        bcs .pose               ; the old back >= slot
        clc
        lda posL
        adc nudP
        sta s2
        lda posH
        adc #0
        sta s3
        lda s2
        cmp slotLo,x
        lda s3
        sbc slotHi,x
        bcc .pose               ; the back < slot
        inc junctions
        lda airLo
        ora airHi
        bne .pose
        lda fireMem
        beq .pose
        ldy lane                ; up a lane or down a lane
        dey
        lda kind
        cmp #K_JUP
        beq .to
        iny
        iny
.to
        sty dest
        lda #LANE_CHANGE
        sta slide
        lda #0
        sta fireMem
        sta wait
.pose
        ldy #0                  ; ducking: down held, on the rail
        lda downNow
        and #$20
        beq .duck
        lda slide
        ora airLo
        ora airHi
        bne .duck
        iny
.duck
        sty pose
        rts

; Edge: s1:s0 = where the cart's back is when its front wheel reaches the
; hole in its lane, slot + EdgeOff. C set if the lane's object is a hole.
        SUBROUTINE
Edge
        ldx lane
        ldy slotK,x
        cpy #K_GAP
        beq .hole
        cpy #K_GAP2
        beq .hole
        clc
        rts
.hole
        clc
        lda slotLo,x
        adc EdgeOff,y
        sta s0
        lda slotHi,x
        adc #$FF                ; the offset is less than 0
        sta s1
        sec
        rts
