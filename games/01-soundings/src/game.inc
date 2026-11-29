; game.inc: Soundings' rules. Ported from tools/soundings_model.py, which
; owns them: tools/gate8.py compares the two byte for byte after every
; frame. The comments name the model's lines.
;
;   Start     power-on: a new game, waiting
;   Logic     overscan: one frame of the model's step()
;   NewGame   the model's new_game()
;   NewBand   the model's new_band(): a band slot and its two rows
;   Strip     the status strip's six characters
;
; The temporaries are Text48's bytes, which are free in overscan.

PLAY            = 0             ; gState. The kernel set-up reads bit 7
WAIT            = 1
OVER            = $80
NONE            = 0             ; a band's thing
MINE            = 1
EEL             = 2
VENT            = 3
WRECK           = 5
RARE            = $80           ; in Things: only one time in four
O2_MINE         = 21            ; a mine or an eel: a third of the tank
O2_VENT         = 16            ; a vent: a quarter
O2_PING         = 2             ; a ping
VX_STEP         = 2             ; sixteenths of a pixel a frame: the drift
VX_MAX          = 24
SUB_TOP         = 28            ; the submarine's first pair, counted from the top
LOCK            = 30            ; frames fire is ignored after a run ends
GAP_MIN         = 6             ; columns between wall and pillar
MINE_ROOM       = 10            ; wall and pillar, in columns, beside which a mine may sit

t0              = T48Ptr
t1              = T48Ptr+1
nrW             = T48Ptr+2      ; NextRow: the wall's width,
nrP             = T48Ptr+3      ; the pillar's,
nrR             = T48Ptr+4      ; and the LFSR's low byte
zoneT           = T48Ptr+5
bandK           = T48Ptr+6
rA              = T48Ptr+7      ; NewBand: the first row's LFSR bytes
hA              = T48Ptr+8
startAs         = T48Ptr+9
oldX            = T48Ptr+10     ; the submarine's x before it moved
oldLo           = T48Ptr+11

WMin    .byte 2, 2, 2, 2, 6             ; the wall's width in columns, by zone
WMax    .byte 10, 10, 10, 10, 12
Things                          ; a band's thing, by zone and three bits of the LFSR
        .byte NONE, NONE, NONE, JELLY, VENT|RARE, WRECK|RARE, MINE|RARE, NONE
        .byte NONE, NONE, MINE, JELLY, VENT|RARE, WRECK|RARE, EEL|RARE, NONE
        .byte NONE, MINE, MINE, JELLY|RARE, VENT|RARE, WRECK|RARE, EEL, NONE
        .byte MINE, MINE, MINE, EEL, VENT|RARE, WRECK|RARE, EEL, NONE
        .byte MINE, MINE, EEL, EEL, VENT|RARE, WRECK|RARE, EEL, NONE

; Start: power-on. The model's power_on().
        SUBROUTINE
Start
        ldx #WAIT
        jmp NewGame

; Logic: one frame. The model's step(), and the switches as gate8.py has them.
        SUBROUTINE
Logic
        jsr ReadSwitches        ; RESET or SELECT, newly pressed: a new game, and
        beq .noSwitch           ; nothing moves this frame
        and #%10
        beq .sameGame
        inc variation           ; SELECT: the next game number, and it waits
        lda variation
        and #3
        sta variation
        ldx #WAIT
        jmp NewGame
.sameGame
        ldx #PLAY               ; RESET: the run starts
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

        lda gState
        beq .run
        lda lockT               ; no run on: fire starts one, once the lock has run out
        beq .mayStart
        dec lockT
        rts
.mayStart
        bit press
        bpl .rts
        ldx #PLAY
        jmp NewGame
.rts
        rts

; ---- the band the slots made room for last frame ------------------------
; Moving them and making it in one frame, with the rock tests, outlasted
; overscan. Slot 7 is still below the screen.
.run
        bit flags
        bvc .touched
        lda flags
        and #$BF
        sta flags
        ldx #BANDS-1
        jsr NewBand

; ---- what the submarine touched ----------------------------------------
.touched
        bit hit                 ; N a thing. Rock is solid (decision 40): the wall's
        bpl .noThing            ; bit is never set
        ldx #2                  ; the band of the submarine's first pair: (28 + scroll) / 12
        lda scroll
        cmp #8
        bcc .first
        inx
.first
        jsr TryBand
        bcs .noThing
        ldx #3                  ; and of its last: (35 + scroll) / 12
        lda scroll
        bne .last
        dex
.last
        jsr TryBand
.noThing
        lda frameCnt            ; breathing
        and #63
        bne .breathed
        lda #1
        jsr LoseO2
.breathed
        lda oxygen
        bne .steer
        lda tanks
        bne .spare
        jmp End                 ; A = 0: the floor not reached
.spare
        dec tanks
        lda #O2_FULL
        sta oxygen

; ---- the ping -----------------------------------------------------------
; Fire, with none going: it starts, and costs. Its front then moves out a row
; every second frame, and it is over 8 steps after the front is at its reach.
.steer
        lda ping
        bne .pinging
        bit press
        bpl .steering
        inc ping
        lda #O2_PING
        jsr LoseO2
        jmp .steering
.pinging
        lda frameCnt
        lsr
        bcs .steering
        inc ping
        jsr Reach
        clc
        adc #9
        cmp ping
        beq .pingOver
        bcs .steering
.pingOver
        lda #0
        sta ping

; ---- steering, with a little drift --------------------------------------
.steering
        bit SWCHA               ; N right, V left: 0 = held
        bmi .notRight
        lda vx
        clc
        adc #VX_STEP
        bmi .setV
        cmp #VX_MAX+1
        bcc .setV
        lda #VX_MAX
        bne .setV
.notRight
        bvs .notLeft
        lda vx
        sec
        sbc #VX_STEP
        bpl .setV
        cmp #256-VX_MAX
        bcs .setV
        lda #256-VX_MAX
        bne .setV
.notLeft
        lda vx
        beq .setV
        bmi .slowL
        sec
        sbc #1
        jmp .setV
.slowL
        clc
        adc #1
.setV
        sta vx
        ldx subX                ; where it was, in case it meets rock
        stx oldX
        ldx subLo
        stx oldLo
        asl                     ; x += vx * 16, in 8.8
        asl
        asl
        asl
        sta t0
        lda vx
        cmp #$80
        ror
        cmp #$80
        ror
        cmp #$80
        ror
        cmp #$80
        ror
        sta t1
        lda subLo
        clc
        adc t0
        sta subLo
        lda subX
        adc t1
        sta subX
        cmp #SUB_MIN
        bcs .notLow
        lda #SUB_MIN
        sta subX
        lda #0
        sta subLo
        sta vx
        beq .rock
.notLow
        cmp #SUB_MAX
        bcc .rock
        lda #SUB_MAX
        sta subX
        lda #0
        sta subLo
        bit vx
        bmi .rock
        sta vx
.rock
        ldy scroll              ; rock: it stays where it was, and stops
        jsr Solid
        bcc .eels
        lda oldX
        sta subX
        lda oldLo
        sta subLo
        lda #0
        sta vx

; ---- eels, a pixel a frame between the walls of their band -------------
.eels
        ldx #BANDS-1
.eel
        lda bandKind,x
        and #7
        cmp #EEL
        bne .nextEel
        txa
        asl
        tay
        lda rowByte,y
        lsr
        lsr
        lsr
        sta t0
        lda rowByte+1,y
        lsr
        lsr
        lsr
        cmp t0
        bcs .wider
        lda t0
.wider
        asl
        asl
        sta t0                  ; 4 * the wider wall
        lda bandKind,x
        bmi .eelLeft
        inc bandX,x
        lda #152
        sec
        sbc t0
        cmp bandX,x
        beq .turnL
        bcs .nextEel
.turnL
        lda bandKind,x
        ora #$80
        sta bandKind,x
        bne .nextEel
.eelLeft
        dec bandX,x
        lda t0
        cmp bandX,x
        bcc .nextEel
        lda bandKind,x
        and #$7F
        sta bandKind,x
.nextEel
        dex
        bpl .eel

; ---- the dive ----------------------------------------------------------
        ldx #1                  ; half the rate with the stick up,
        lda SWCHA
        and #$10
        beq .rate
        ldx #4                  ; double with it down,
        lda SWCHA
        and #$20
        beq .rate
        ldx #2                  ; a pair every second frame
.rate
        txa
        clc
        adc scrollAcc
        sta scrollAcc
        cmp #4
        bcc .done
        ldy scroll              ; rock below: it rests there, and the dive waits
        iny                     ; until it is steered clear
        jsr Solid
        bcc .dive
        lda #3
        sta scrollAcc
        rts
.dive
        lda scrollAcc
        sec
        sbc #4
        sta scrollAcc
        inc scroll
        lda scroll
        cmp #6
        beq .row
        cmp #12
        bne .done
.row
        sed                     ; a row has gone by: 5 fathoms
        clc
        lda depthLo
        adc #5
        sta depthLo
        lda depthHi
        adc #0
        sta depthHi
        cld
        lda scroll
        cmp #12
        bne .floor
        lda #0
        sta scroll
        ldx #0
.bandUp
        lda bandX+1,x
        sta bandX,x
        lda bandKind+1,x
        sta bandKind,x
        inx
        cpx #BANDS-1
        bne .bandUp
        ldx #0
.rowUp
        lda rowByte+2,x
        sta rowByte,x
        inx
        cpx #ROWS-2
        bne .rowUp
        lda depthHi
        cmp #$60
        bcs .floor
        lda flags               ; slot 7 is made next frame
        ora #$40
        sta flags
        rts
.floor
        lda depthHi             ; 6,000 fathoms: the floor. After the slots have moved,
        cmp #$60                ; so that the run ends in a state the kernel can draw
        bcc .done
        lda #1
        jmp End
.done
        rts

; TryBand: band X's thing, if the submarine is within 8 pixels of it across.
; C set if it was. A jellyfish does nothing; the rest are gone once touched.
        SUBROUTINE
TryBand
        lda bandKind,x
        and #7
        beq .no
        tay
        lda bandX,x
        sec
        sbc subX
        bcs .dist
        eor #$FF
        adc #1
.dist
        cmp #8
        bcs .no
        cpy #JELLY
        beq .yes
        lda #NONE
        sta bandKind,x
        cpy #VENT
        bne .notVent
        lda oxygen
        clc
        adc #O2_VENT
        cmp #O2_FULL+1
        bcc .vent
        lda #O2_FULL
.vent
        sta oxygen
        bne .yes
.notVent
        cpy #WRECK
        bne .hurt
        inc wrecks
        bne .yes
.hurt
        lda #O2_MINE            ; a mine or an eel
        jsr LoseO2
        cpy #MINE
        bne .yes
        lda flags
        ora #$80
        sta flags
.yes
        sec
        rts
.no
        clc
        rts

; Solid: would the submarine's 8-pixel box at subX, with Y pairs scrolled, be
; in rock? C set if so. Its picture is on pairs 28 to 34, so the rows whose
; rock can be on its lines are (27 + Y) / 6 to (34 + Y) / 6: two, or three.
        SUBROUTINE
Solid
        ldx RowFirst,y
        lda RowLast,y
        sta t1
.row
        lda rowByte,x
        and #$F8
        lsr                     ; 4 * the wall's width
        sta t0
        lda subX
        cmp t0
        bcc .in                 ; left of the left wall's edge
        lda #152
        sec
        sbc t0
        cmp subX
        bcc .in                 ; right of the right wall's
        lda rowByte,x
        and #7
        beq .next
        asl
        asl
        sta t0                  ; 4 * the pillar's
        lda #72
        sec
        sbc t0
        cmp subX
        bcs .next               ; clear of it on the left
        lda #80
        clc
        adc t0
        cmp subX
        bcc .next               ; or on the right
        beq .next
.in
        sec
        rts
.next
        cpx t1
        beq .clear
        inx
        bne .row
.clear
        clc
        rts

RowFirst                        ; (27 + scroll) / 6, scroll 0 to 12
        .byte 4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6
RowLast                         ; (34 + scroll) / 6
        .byte 5, 5, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7

; LoseO2: oxygen -= A, not below 0. Keeps X and Y.
        SUBROUTINE
LoseO2
        sta t0
        lda oxygen
        sec
        sbc t0
        bcs .ok
        lda #0
.ok
        sta oxygen
        rts

; End: A = 1 if the floor was reached. The mark: that, and one each for half
; a tank or more, three wrecks or more, and no mine touched. At least 1.
        SUBROUTINE
End
        ldx oxygen
        cpx #O2_FULL/2
        adc #0
        ldx wrecks
        cpx #3
        adc #0
        bit flags
        bmi .mined
        adc #1                  ; C is clear: the sums above are small
.mined
        cmp #0
        bne .some
        lda #1
.some
        sta mark
        lda #OVER
        sta gState
        lda #LOCK
        sta lockT
        rts

; NewGame: the top of the trench and a full tank. X = the state it starts
; in: PLAY, or WAIT at power-on and after SELECT.
        SUBROUTINE
NewGame
        stx startAs
        ldx #ClearEnd-ClearFrom-1
        lda #0
        sta mark
.clear
        sta ClearFrom,x
        dex
        bpl .clear
        lda #$5D                ; the model's SEED: the trench is the same every game
        sta randLo
        lda #O2_FULL
        sta oxygen
        lda #76
        sta subX
        lda #$80
        sta firePrev            ; fire has to be let go before it counts
        ldx variation
        inx
        stx tanks
        ldx #ROWS-1             ; the first screen is open water with nothing in it:
        lda #2<<3               ; the trench comes up from below
.row
        sta rowByte,x
        dex
        bpl .row
        ldx #BANDS-1
        lda #72
.band
        sta bandX,x
        dex
        bpl .band
        lda startAs
        sta gState
        rts

; NewBand: band slot X and its rows 2X and 2X + 1, from the row above them.
        SUBROUTINE
NewBand
        stx bandK
        txa
        asl
        tay                     ; Y = 2X, kept throughout
        lda depthHi             ; the zone
        lsr
        lsr
        lsr
        lsr
        tax
        lda ZoneTab,x
        sta zoneT
        lda rowByte-1,y
        jsr NextRow
        sta rowByte,y
        lda nrR
        sta rA
        lda randHi
        sta hA
        lda rowByte,y
        jsr NextRow
        sta rowByte+1,y

        lda rA                  ; its thing: three bits of the first row's byte
        lsr
        lsr
        lsr
        lsr
        lsr
        sta t0
        lda zoneT
        asl
        asl
        asl
        ora t0
        tax
        lda Things,x
        bpl .kind
        and #7                  ; rare: one time in four
        sta t0
        lda hA
        and #3
        beq .rare
        lda #NONE
        beq .kind
.rare
        lda t0
.kind
        ldx bandK
        sta bandKind,x

        lda rowByte,y           ; its place: the wider wall and pillar of its two rows
        lsr
        lsr
        lsr
        sta nrW
        lda rowByte+1,y
        lsr
        lsr
        lsr
        cmp nrW
        bcc .w
        sta nrW
.w
        lda rowByte,y
        and #7
        sta nrP
        lda rowByte+1,y
        and #7
        cmp nrP
        bcc .p
        sta nrP
.p
        lda nrP                 ; no mine in a gap under 40 pixels
        beq .place
        clc
        adc nrW
        cmp #MINE_ROOM+1
        bcc .place
        lda bandKind,x
        cmp #MINE
        bne .place
        lda #NONE
        sta bandKind,x
.place
        lda nrP                 ; in the left half's gap, 4w + 8 to 72 - 4p,
        asl
        asl
        sta t0
        lda #72
        sec
        sbc t0
        sta t0
        lda hA
        lsr
        lsr
        and #$3F
        sta t1
        lda nrW
        asl
        asl
        clc
        adc #8
        adc t1
.fit
        cmp t0
        bcc .fits
        beq .fits
        sbc #8
        bcs .fit
.fits
        bit hA                  ; or mirrored
        bpl .left
        sta t1
        lda #152
        sec
        sbc t1
.left
        sta bandX,x
        rts

; NextRow: A = a row's byte -> A = the next row's: a step of its wall and of
; its pillar, from the LFSR, kept to the zone's limits. nrR = the LFSR's low
; byte. Keeps Y.
        SUBROUTINE
NextRow
        pha
        lsr
        lsr
        lsr
        sta nrW
        sta t1                  ; the width it had
        pla
        and #7
        sta nrP
        jsr Rand16
        sta nrR
        and #3
        beq .narrow
        cmp #3
        bne .wDone
        inc nrW
        bne .wDone
.narrow
        dec nrW
.wDone
        ldx zoneT
        lda nrW
        cmp WMin,x
        bcs .notUnder
        lda t1                  ; under the zone's least: a column a row toward it
        clc
        adc #1
.notUnder
        cmp WMax,x
        bcc .wOk
        lda WMax,x
.wOk
        sta nrW
        lda nrR                 ; the pillar: wider one time in eight, narrower two
        lsr
        lsr
        and #7
        beq .pUp
        cmp #3
        bcs .pDone
        lda nrP
        beq .pDone
        dec nrP
        bpl .pDone
.pUp
        inc nrP
.pDone
        lda #20-GAP_MIN         ; p = min(p, 4, 14 - w)
        sec
        sbc nrW
        cmp #5
        bcc .limit
        lda #4
.limit
        cmp nrP
        bcs .pOk
        sta nrP
.pOk
        lda nrW
        asl
        asl
        asl
        ora nrP
        rts

; Strip: the depth in fathoms, four digits, a blank, and the spare tanks;
; once a run is over, its mark in their place.
        SUBROUTINE
Strip
        lda depthHi
        ldx #0
        jsr T48Bcd
        lda depthLo
        ldx #4
        jsr T48Bcd
        lda #GLYPH_BLANK
        sta T48Ptr+8
        lda tanks
        bit gState
        bpl .tanks
        lda mark
.tanks
        sta T48Ptr+10
        rts
