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
; Sound (decision 42). Channel 0 plays one byte: its low four bits to AUDC0 and
; its low five to AUDF0, with a count whose low four bits are the volume.
SND_PING        = $0C           ; the ping's first note: clean, 403 Hz
SND_PING2       = $1C           ; and its second, lower. Also the echo from below the floor
SND_HURT        = $08           ; a mine or an eel: a hiss, twice
SND_VENT        = $14           ; a vent: a clean note
SND_WRECK       = $04           ; a wreck: a high clean note
SND_ROCK        = $06           ; against rock, or resting on it: a knock, low when the rock is on the left
ROCK_HIGH       = 2             ; and at this pitch, over an octave higher, when it is on the right
TICK_LEFT       = 11            ; a mine's tick, by the side it is on
TICK_RIGHT      = 5
THROB_LEFT      = 19            ; and an eel's throb
THROB_RIGHT     = 9
SND_ALARM       = $04           ; under a quarter of a tank: a short high blip
SND_LOST        = $07           ; the run lost: a low buzz, twice
SND_FLOOR       = $0C           ; the floor reached: the ping's note, twice
ECHO_FROM       = $59           ; hundreds of fathoms from which a ping is answered from below
EAR_REACH       = 16            ; pixels across within which a mine below counts as ahead
HATCH           = 6             ; the hatch in the floor: a kind of thing
HATCH_X         = 76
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

; Logic: one frame. The model's step(), and the switches as gate8.py has them.
        SUBROUTINE
Logic
        ldy snd0                ; the driver: channel 0's count runs down, and its
        beq .silent             ; low four bits are the volume
        dey
        sty snd0
.silent
        sty AUDV0
        jsr ReadSwitches        ; RESET or SELECT, newly pressed: a new game, and
        beq .noSwitch           ; nothing moves this frame
        and #%10
        beq .sameGame
        inc variation           ; SELECT: the next game number, and it waits
        lda variation
        and #3
        sta variation
        ldx #WAIT
        jsr NewGame
        lda #$80                ; the strip shows the game's tanks first, and the title after
        sta frameCnt
        rts
.sameGame
        ldx #PLAY               ; RESET: the run starts
        jmp NewGame
.noSwitch
        inc frameCnt
        bne .noWrap
        inc pgCnt               ; which page the wait shows
.noWrap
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
        lda #0                  ; no run on: the hull is quiet
        sta AUDV1
        lda ping                ; the title's ping
        beq .noPing
        jsr PingStep
.noPing
        bit press               ; fire starts a run: at once from the title, and after
        bpl .rts                ; a run once the sound that ended it is over
        lda gState
        bpl .start
        lda snd0
        bne .rts
.start
        ldx #PLAY
        jmp NewGame
.rts
        rts

; ---- the band the slots made room for last frame ------------------------
; Moving them and making it in one frame, with the rock tests, outlasted
; overscan. Slot 7 is still below the screen.
.run
        bit flags               ; the bit is cleared where the eels would have moved
        bvc .touched
        ldx #BANDS-1
        jsr NewBand

; ---- what the submarine touched ----------------------------------------
.touched
        jsr Ear                 ; channel 1, for this frame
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
        lda oxygen              ; the alarm: under a quarter of a tank, a blip every
        cmp #O2_FULL/4          ; half second, when nothing else is sounding
        bcs .noAlarm
        lda snd0
        bne .noAlarm
        lda frameCnt
        and #31
        bne .noAlarm
        lda #SND_ALARM
        ldx #4
        jsr SndX
.noAlarm
        lda ping
        bne .pinging
        bit press
        bpl .steering
        inc ping
        lda #O2_PING
        jsr LoseO2
        lda #SND_PING
        jsr Snd
        jmp .steering
.pinging
        jsr PingStep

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
        lda #SUB_MIN            ; the edges of the trench are rock too
        sta subX
        lda #0
        sta subLo
        sta vx
        jsr Knock               ; C is clear: on the left
        bcc .rock
.notLow
        cmp #SUB_MAX
        bcc .rock
        lda #SUB_MAX
        sta subX
        lda #0
        sta subLo
        bit vx
        bmi .rock
        ldx vx
        beq .rock
        sta vx
        jsr Knock               ; C is set: on the right
.rock
        ldy scroll              ; rock: it stays where it was, and stops
        jsr Solid
        bcc .eels
        lda oldX
        sta subX
        lda oldLo
        sta subLo
        lda #$7F
        cmp vx                  ; C set: it was going right, and the rock is there
        lda #0
        sta vx
        jsr Knock

; ---- eels, a pixel a frame between the walls of their band -------------
; Not on a frame that made a band: with eight eels the two together outlast
; overscan. Where an eel turns is in its band's byte, put there when the band
; was made: working it out from the rows each frame cost 31 cycles an eel.
.eels
        bit flags
        bvc .swimming
        lda flags
        and #$BF
        sta flags
        jmp .sink
.swimming
        ldx #BANDS-1
.eel
        lda bandKind,x
        and #7
        cmp #EEL
        bne .nextEel
        lda ping                ; in the Hadal zone an eel turns toward a ping, as it starts
        cmp #1
        bne .swim
        lda depthHi
        cmp #$50
        bcc .swim
        lda subX
        cmp bandX,x             ; C clear: the eel is to the right, and goes left
        lda bandKind,x
        and #$7F
        bcs .turned
        ora #$80
.turned
        sta bandKind,x
.swim
        lda bandKind,x
        and #$78
        lsr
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
.sink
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
        bcc .knocked
        ldy scroll              ; rock below: it rests there, and the dive waits
        iny                     ; until it is steered clear
        jsr Solid
        bcc .dive
        ldx subX                ; the knock says which side the rock is on, so the way
        cpx #76                 ; off is the other: a wall's ledge is on its wall's
        adc #0                  ; side, a pillar's on the side of its middle
        lsr                     ; C set: on the right
        lda #3
        sta scrollAcc
        lda flags
        ora #$20
        sta flags
                                ; and into Knock
; Knock: the sound of rock, if nothing else is sounding. C set: the rock is on
; the right, and it is over an octave higher. Keeps C.
Knock
        lda snd0
        bne .knocked
        lda #SND_ROCK
        jsr Snd
        bcc .knocked
        lda #ROCK_HIGH
        sta AUDF0
.knocked
        rts
.dive
        lda flags
        and #$DF
        sta flags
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
        bne .done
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
        lda flags               ; slot 7 is made next frame
        ora #$40
        sta flags
.done
        rts

; PingStep: a ping that is going. Its front moves out a row every second
; frame, and it is over 8 steps after the front is at its reach.
PingStep
        lda frameCnt
        lsr
        bcs .pinged
        inc ping
        lda ping
        cmp #9
        bne .second
        lda #SND_PING2          ; its second note, 16 frames after the first
        jsr Snd
.second
        jsr Reach
        clc
        adc #9
        cmp ping
        beq .pingOver
        bcs .pinged
.pingOver
        lda #0
        sta ping
        lda depthHi             ; near the floor it is answered, from below
        cmp #ECHO_FROM
        bcc .pinged
        lda #SND_PING2
        ldx #9
        jmp SndX
.pinged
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
        cpy #HATCH
        bne .gone
        pla                     ; the hatch: the floor is reached, and the run and this
        pla                     ; frame end here
        lda #1
        jmp End
.gone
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
        lda #SND_VENT
        bne .sound
.notVent
        cpy #WRECK
        bne .hurt
        inc wrecks
        lda #SND_WRECK
.sound
        jsr Snd
        sec
        rts
.hurt
        lda #O2_MINE            ; a mine or an eel
        jsr LoseO2
        lda #SND_HURT
        jsr Snd2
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
; in rock? C set if so, with A 0 for a wall and 1 for a pillar. Its picture is on pairs 28 to 34, so the rows whose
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
        lda #1                  ; in a pillar
        .byte $2C               ; bit abs: steps over the lda. It reads RAM
.in
        lda #0                  ; in a wall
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
        tay                     ; kept for the sound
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
        lda #0
        sta ping
        lda #SND_LOST           ; and fire waits for the sound to finish (decision 28)
        cpy #0
        beq .lost
        lda #0                  ; the hatch is at 6,000 fathoms
        sta depthLo
        lda #$60
        sta depthHi
        lda #SND_FLOOR
.lost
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

; Ear: channel 1, what the hull hears, worked out afresh every frame of a dive.
; The sounds take turns by the frame count, so that one does not hide another.
;   the nearest mine in the submarine's band or the three below it, within 16
;       pixels across: a tick, 2 frames in every 4, 8, 16 or 32 by how near
;   else, 16 frames in every 32, the nearest eel in its band, the two below
;       or the one above: a throb
;   else the hull's drone, lower at the slow rate and higher at the double,
;       and quiet while it rests on rock
; A tick or a throb is low if the thing is to the left and high if it is to
; the right or dead ahead, an octave apart.
        SUBROUTINE
Ear
        ldx #2                  ; its band: (31 + scroll) / 12
        lda scroll
        cmp #5
        bcc .band
        inx
.band
        stx t0
        ldy #0
.mine
        lda bandKind,x
        and #7
        cmp #MINE
        bne .notMine
        lda bandX,x
        sec
        sbc subX
        bcs .across
        eor #$FF
        adc #1
.across
        cmp #EAR_REACH
        bcs .notMine
        lda frameCnt            ; the nearest: its tick, and between ticks the rest
        and EarMask,y
        cmp #2
        bcs .eels
        lda bandX,x
        cmp subX                ; C clear: it is to the left
        lda #TICK_LEFT
        bcc .tick
        lda #TICK_RIGHT
.tick
        ldy #4
        ldx #6
        bne .out
.notMine
        inx
        iny
        cpy #4
        bne .mine
.eels
        lda frameCnt
        and #16
        beq .hull
        ldx t0
        ldy #3
.eel
        lda bandKind,x
        and #7
        cmp #EEL
        beq .throb
        inx
        dey
        bne .eel
        ldx t0                  ; and the band above
        dex
        lda bandKind,x
        and #7
        cmp #EEL
        bne .hull
.throb
        lda bandX,x
        cmp subX
        lda #THROB_LEFT
        bcc .side
        lda #THROB_RIGHT
.side
        ldy #6
        ldx #4
.out
        sta AUDF1
        sty AUDC1
        stx AUDV1
        rts
.hull
        lda flags               ; the drone, unless it is resting
        and #$20
        eor #$20
        lsr
        lsr
        lsr
        lsr                     ; 2, or 0
        sta AUDV1
        beq .rts
        lda #12
        sta AUDC1
        ldx #31                 ; lower at the slow rate,
        lda SWCHA
        and #$10
        beq .pitch
        ldx #21                 ; higher at the double,
        lda SWCHA
        and #$20
        beq .pitch
        ldx #27
.pitch
        stx AUDF1
.rts
        rts

EarMask .byte 3, 7, 15, 31

; Start: power-on. The model's power_on(): a new game, waiting.
Start
        ldx #WAIT
                                ; and into NewGame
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
        beq .started
        inc ping                ; waiting: the series' ping, which is the title
        lda #SND_PING
        jmp Snd
.started
        rts

; NewBand: band slot X and its rows 2X and 2X + 1, from the row above them.
        SUBROUTINE
NewBand
        stx bandK
        txa
        asl
        tay                     ; Y = 2X, kept throughout
        lda depthHi             ; from 5,960 fathoms a band is the floor: solid rock. The
        cmp #$59                ; submarine comes to rest on it at 6,000
        bcc .open
        bne .floor
        lda depthLo
        cmp #$60
        bcc .open
.floor
        lda #20<<3
        sta rowByte,y
        sta rowByte+1,y
        lda #NONE
        sta bandKind,x
        lda #HATCH_X
        sta bandX,x
        rts
.open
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
        lda nrW                 ; the wider wall, kept in bits 3 to 6: where an eel turns
        asl
        asl
        asl
        ora bandKind,x
        sta bandKind,x
        lda depthHi             ; the last band above the floor has the hatch in the middle
        cmp #$59                ; of it, and no pillar
        bne .made
        lda depthLo
        cmp #$50
        bcc .made
        lda rowByte,y
        and #$F8
        sta rowByte,y
        lda rowByte+1,y
        and #$F8
        sta rowByte+1,y
        lda #HATCH_X
        sta bandX,x
        lda #HATCH
        sta bandKind,x
.made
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
; once a run is over, its mark in their place. Waiting, it takes turns with
; the title.
        SUBROUTINE
Strip
        lda gState              ; waiting: the title for two seconds, then the depth and the
        lsr                     ; game's spare tanks for two, by the frame count's top bit
        bcc .depth
        bit frameCnt
        bmi .depth
        ldx #10
        lda #GLYPH_LOGO+5
.logo
        sta T48Ptr,x
        sec
        sbc #1
        dex
        dex
        bpl .logo
        rts
.depth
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
