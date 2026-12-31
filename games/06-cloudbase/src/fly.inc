; fly.inc: the flight, in overscan. Written from tools/air_model.py's
; Game.frame(), move() and push_off(), step for step, and held to them
; byte for byte by gate 8 (tools/gate8.py). The model's names are kept.
;
; Speeds are in 256ths a frame. vx is kept with $200 added, so that it is
; never below 0 and compares as an unsigned number: $200 is still.
;
; Fly's scratch is the kernel's: vertical blank sets those bytes again
; before every picture, so overscan may use them for anything.

VX_STILL        = $200
mode            = bg            ; 0 hands off, 1 brake, 2 bar, 3 big ears
turning         = cnt
tgtLo           = g0            ; the sideways speed the wing turns toward, + $200
tgtHi           = c0
llLo            = pf0           ; the lift under the left tip
llHi            = pf1
lrLo            = pf2           ; and the right
lrHi            = ctrl
colS            = npf0          ; Column's stage
weak            = npf1          ; and 1 if the column is weak there
spurL           = npf0          ; in_rock's limits for this band, in Move
spurR           = npf1
sinkLo          = npf2
sinkHi          = nctrl
tipX            = ev            ; ev's high byte stays: only the low is scratch
resLo           = g1p           ; LiftAt's answer: g1p's low byte, and
resHi           = pairsLeft
vyLo            = p0p           ; this frame's climb, up positive: the pointers'
vyHi            = c0p           ; low bytes, free once Columns is done with them
m1Lo            = g0            ; LiftAt's first column's lift, once the
m1Hi            = c0            ; target speed is done with
; The strip's bar, dA, is not scratch: Bars draws it again only
; when it changes.

HANDS           = 0
BRAKE           = 1
BAR             = 2
EARS            = 3
G_WAIT          = 0             ; the model's WAIT, PLAY, TOP and OVER
G_PLAY          = 1
G_TOP           = 3
G_OVER          = 4

; ---------------------------------------------------------------------
; Fly: Game.frame() after the switches, for one frame of play.
        SUBROUTINE
Fly
        lda dayF                ; tick_day
        bne .second
        lda dayP
        ora dayP+1
        bne .more
        lda #G_OVER             ; the day is over
        sta gState
        bne .bump
.more
        ldx variation           ; a second less: DayMul less
        lda dayP
        sec
        sbc DayMul,x
        sta dayP
        bcs .lo
        dec dayP+1
.lo
        jsr DayStep             ; the last quarter of the day: a tick on channel 0
        cmp #6                  ; each second, 6, 7 and 8 its volume and its tone,
        bcc .noTick             ; from a click to a hiss. Main clears it
        sta AUDC0
        sta AUDV0
.noTick
        lda band
        sta lastBand
        lda #SLOTS
        sta todo
.sameSky
        lda #60
        sta dayF
.second
        dec dayF
.bump
        lda bump
        beq .noBump
        dec bump
.noBump
        lda gState              ; the flash runs on the frame the day ends
        cmp #G_PLAY
        beq .input
        jmp Quiet
.input
        lda SWCHA               ; right $80, left $40, down $20, up $10: 0 held
        sta tmp
        and #$40
        bne .notLeft
        lda #$FF
        sta heading
        bne .heading
.notLeft
        lda tmp
        bmi .heading
        lda #1
        sta heading
.heading
        ldx #EARS               ; fire, then down, then up
        lda INPT4
        bpl .mode
        dex
        lda tmp
        and #$20
        beq .mode
        dex
        lda tmp
        and #$10
        beq .mode
        dex
.mode
        stx mode
        lda collapse
        beq .flying
        dec collapse            ; a collapsed wing falls, and its pilot waits
        lda #<[0 - COLLAPSE_SINK]
        sta vyLo
        lda #>[[0 - COLLAPSE_SINK] & $FFFF]
        sta vyHi
        lda #0
        sta liftLo
        sta liftHi
        sta pose
        jmp .move

.flying                         ; the sideways speed: toward heading * VX[mode],
        txa                     ; from Target, east then west, by mode
        bit heading
        bpl .east
        ora #4
.east
        tay
        lda TargetLo,y
        sta tgtLo
        lda TargetHi,y
        sta tgtHi
        ldy #1                  ; turning: the speed is not yet the target's
        sec
        lda vxLo                ; d = vx - target
        sbc tgtLo
        tax
        lda vxHi
        sbc tgtHi
        bmi .below
        bne .down               ; 256 or more above it
        txa
        bne .near
        dey                     ; there already: not turning
        beq .speed
.near
        cpx #TURN_ACC+1         ; within TURN_ACC above it: to it
        bcc .toTarget
.down                           ; C is set: down by TURN_ACC
        lda vxLo
        sbc #TURN_ACC
        sta vxLo
        bcs .speed
        dec vxHi
        bcc .speed
.below
        cmp #$FF
        bne .up                 ; 257 or more below it
        cpx #256-TURN_ACC       ; within TURN_ACC below it: to it
        bcs .toTarget
.up                             ; C is clear: up by TURN_ACC
        lda vxLo
        adc #TURN_ACC
        sta vxLo
        bcc .speed
        inc vxHi                ; never 0: the speed is held plus $200
        bne .speed
.toTarget
        lda tgtLo
        sta vxLo
        lda tgtHi
        sta vxHi
.speed
        sty turning
        ldx mode
        lda SinkLo,x            ; sink = SINK[mode], more while turning
        sta sinkLo
        lda SinkHi,x
        sta sinkHi
        tya
        beq .straight
        clc
        lda sinkLo
        adc #<SINK_TURN
        sta sinkLo
        lda sinkHi
        adc #>SINK_TURN
        sta sinkHi
.straight
        jsr Columns             ; the lift under each tip
        lda pilotX
        sec
        sbc #TIP
        bcs .tipL
        adc #160
.tipL
        jsr LiftAt
        lda resLo
        sta llLo
        lda resHi
        sta llHi
        lda pilotX
        clc
        adc #TIP
        cmp #160
        bcc .tipR
        sbc #160
.tipR
        jsr LiftAt
        lda resLo
        sta lrLo
        lda resHi
        sta lrHi
        clc                     ; lift = (ll + lr) >> 1, rounded down
        lda llLo
        adc lrLo
        sta resLo
        lda llHi
        adc lrHi
        cmp #$80
        ror
        sta resHi
        ror resLo
.lift
        lda resLo
        sta liftLo
        lda resHi
        sta liftHi
        ldy #0
        sec                     ; the tilt: diff = lr - ll
        lda lrLo
        sbc llLo
        tax
        lda lrHi
        sbc llHi
        bmi .neg
        bne .right              ; 256 or more
        cpx #TILT
        bcc .pose
.right
        ldy #2
        bne .pose
.neg
        cmp #$FF
        bne .left               ; -257 or less
        cpx #[256 - TILT] + 1
        bcs .pose               ; above -TILT
.left
        ldy #1
.pose
        sty pose
        sec                     ; vy = lift - sink
        lda liftLo
        sbc sinkLo
        sta vyLo
        lda liftHi
        sbc sinkHi
        sta vyHi
        jsr Eagle               ; before the move: Columns made cM0 for this band
.move
        jsr Move
        lda gState
        cmp #G_PLAY
        bne Quiet
                                ; and on into Vario

; Vario: vario(vy), channel 1. Climbing by VARIO_QUIET or more, it beeps
; for BEEP_FRAMES: pitch 14 - r and every 32 >> (r / 2) frames, where
; r = min(7, (vy - VARIO_QUIET) / 64). Sinking by more than VARIO_QUIET,
; it drones, at min(5, 2 + (-vy - VARIO_QUIET - 1) / 256). Between, silent.
        IF VARIO_QUIET > 255
            ECHO "Vario takes VARIO_QUIET as a byte"
            ERR
        ENDIF
Vario
        lda vyLo                ; u = vy - VARIO_QUIET
        sec
        sbc #VARIO_QUIET
        tax
        lda vyHi
        sbc #0
        bmi .notUp
        cmp #2                  ; u / 64 is 8 or more: r is 7
        bcs .r7
        sta tmp
        txa
        asl
        rol tmp
        asl
        rol tmp
        lda tmp
        bpl .r                  ; always: r is 0 to 7
.r7
        lda #7
.r
        tay                     ; r
        eor #$FF                ; 14 - r
        sec
        adc #14
        sta AUDF1
        lda #4
        sta AUDC1
        tya
        lsr
        tay                     ; r / 2: the mask 31 >> (r / 2)
        lda #31
.mask
        dey
        bmi .masked
        lsr
        bpl .mask
.masked
        and frameCnt
        cmp #BEEP_FRAMES
        lda #0
        bcs .vol
        lda #8
        bne .vol
.notUp
        lda vyLo                ; d = vy + VARIO_QUIET
        clc
        adc #VARIO_QUIET
        lda vyHi
        adc #0
        bpl Quiet               ; d is 0 or more: near level
        eor #$FF                ; (-d - 1) / 256
        clc
        adc #2
        cmp #6
        bcc .drone
        lda #5
.drone
        sta AUDV1
        lda #12
        sta AUDC1
        lda #31
        sta AUDF1
        rts
Quiet
        lda #0
.vol
        sta AUDV1
        rts

; Collapse: collapse_wing(). For the mark, fell's bit 1.
        SUBROUTINE
Collapse
        lda #COLLAPSE_FRAMES
        sta collapse
        lda fell
        ora #2
        sta fell
        rts

; Eagle: eagle(). In an eagle's band, band EAGLE_ROW of an eagle column,
; the eagle circles the far side of the column, where SlotMove draws it:
; cM0 + 80 + Swing[(frame / 4 + band * 5) & 15]. A wing within EAGLE_HIT of
; it collapses, unless big ears are held or it has collapsed already.
; Before the move, so cM0 is this band's.
        SUBROUTINE
Eagle
        lda band
        cmp #EAGLES_BOT
        bcc .done
        cmp #EAGLES_TOP
        bcs .done
        and #15
        cmp #EAGLE_ROW
        bne .done
        jsr StageHash
        bpl .done               ; not an eagle column
        lda collapse
        bne .done
        lda mode
        cmp #EARS
        beq .done
        lda frameCnt            ; the phase: frame / 4 + band * 5
        lsr
        lsr
        sta tmp
        lda band
        asl
        asl
        clc
        adc band
        clc
        adc tmp
        and #15
        tay
        lda Swing,y             ; -9 to 9: 71 to 89 with the 80, and no
        clc                     ; more than 248 with the middle
        adc #80
        clc
        adc cM0
        cmp #160
        bcc .x
        sbc #160
.x
        sec                     ; its distance from the wing, round the screen
        sbc pilotX
        bcs .d
        adc #160
.d
        cmp #EAGLE_HIT+1
        bcc .hit
        cmp #160-EAGLE_HIT
        bcc .done
.hit
        jmp Collapse
.done
        rts

; ---------------------------------------------------------------------
; Move: move(). The wind, by the stage, and the climb.
        SUBROUTINE
Move
        jsr StageHash           ; the wind's push: none in the gorge's stages
        ldy #0
        cpx #3
        ldx #0
        bcc .calm
        lsr
        lsr
        lsr
        lsr
        and #3
        tax
        lda WindLo,x
        ldy WindHi,x
        tax
.calm                           ; X, Y: the push, low and high
        stx tmp
        clc                     ; vx - $200 + push
        lda vxLo
        adc tmp
        sta tmp
        tya
        adc vxHi
        sec
        sbc #>VX_STILL          ; the move's whole pixels in A, its 256ths in tmp
        tay
        clc
        lda xf
        adc tmp
        sta xf
        tya
        adc pilotX
        sta pilotX
        ldx band
        cpx #GORGE_TOP
        bcc .x                  ; the gorge's walls keep the wing in
        cmp #160                ; above it, the screen wraps
        bcc .x
        cmp #224
        bcs .under
        sbc #160-1              ; 160 to 223: C is clear
        sta pilotX
        bcs .x
.under
        adc #160-1              ; 224 to 255 is below 0: C is set
        sta pilotX
.x
        clc                     ; the climb: line and its 256ths, by vy
        lda hf
        adc vyLo
        sta hf
        lda line
        adc vyHi
        bmi .lower
        cmp #BAND_LINES
        bcc .line
        sbc #BAND_LINES         ; C is set
        inc band
        bne .line
.lower
        clc
        adc #BAND_LINES
        dec band
.line
        sta line
        jsr Floor
        lda band                ; a new best band
        cmp best
        bcc .notBest
        beq .notBest
        sta best
.notBest
        lda best                ; fallen more than 8 bands from the best
        sec
        sbc band
        cmp #9
        bcc .notFell
        lda fell
        ora #1
        sta fell
.notFell
        lda band
        cmp #TOP_BAND
        bcc .notTop
        lda #G_TOP
        sta gState
        ldy #1                  ; the mark: a pip for the top,
        jsr DayCols
        cmp #MARK_DAY
        bcc .dark
        iny                     ; one for a quarter of the day left,
.dark
        lda fell
        lsr
        bcs .fell
        iny                     ; one for never falling 9 bands,
.fell
        lsr
        bcs .collapsed
        iny                     ; and one for never collapsing
.collapsed
        sty mark
        rts
.notTop
        cmp #GORGE_TOP          ; rock: only the gorge has it
        bcs .done
        jsr Spurs
        jsr InRock
        bcc .done
        ldy #1                  ; push_off: turned away from the nearer wall
        lda pilotX
        cmp #80
        bcc .away
        ldy #$FF
.away
        sty heading
.out
        tya
        clc
        adc pilotX
        sta pilotX
        jsr InRock
        bcs .out
        lda #0
        sta xf
        sta hf
        lda #<VX_STILL
        sta vxLo
        lda #>VX_STILL
        sta vxHi
        lda line                ; down ROCK_DROP lines
        sec
        sbc #ROCK_DROP
        bcs .drop
        adc #BAND_LINES
        dec band
.drop
        sta line
        jsr Floor
        lda #BUMP_FRAMES
        sta bump
.done
        rts

; StageHash: X = the wing's stage, band / 16, and A its hash, N its bit 7.
        SUBROUTINE
StageHash
        lda band
        lsr
        lsr
        lsr
        lsr
        tax
        lda StageH,x
        rts

; Spurs: in_rock's limits for the wing's band: the wing's middle may go
; from 23 + spur to 135 - spur. No spurs in the first 16 bands.
        SUBROUTINE
Spurs
        ldx #23
        ldy #135
        lda band
        cmp #16
        bcc .none
        jsr BandHash            ; keeps X and Y
        and #8
        beq .none
        ldx #23+4               ; a spur: 4 in from each wall
        ldy #135-4
.none
        stx spurL
        sty spurR
        rts

; InRock: C set if the wing touches rock.
        SUBROUTINE
InRock
        lda pilotX
        cmp spurL
        bcc .rock
        lda spurR
        cmp pilotX              ; C clear if 135 - spur < x
        bcc .rock
        clc
        rts
.rock
        sec
        rts

; ---------------------------------------------------------------------
; Columns: columns(band), for the lift: each column's middle and its row
; of LiftK, or $FF where there is no second one. Kept while the band is
; the same: a frame that changes band does not make the next one too.
        SUBROUTINE
Columns
        lda band
        cmp colBand
        bne .new
        rts
.new
        sta colBand
        jsr BandHash            ; the band's wobble, for ColMid
        sta bHash
        lda band
        sta bnd
        lsr
        lsr
        lsr
        lsr
        sta tipX                ; its stage
        ldy #0                  ; weak: in the column's top 4 bands
        lda band
        and #15
        cmp #12
        bcc .strong
        iny
.strong
        sty weak
        lda tipX
        jsr Column
        stx cM0
        sty cR0
        ldx #$FF                ; the next stage's column reaches 6 bands down
        stx cR1
        lda band
        and #15
        cmp #10
        bcc .one
        ldy tipX
        iny
        cpy #16
        bcs .one
        lda #0
        sta weak                ; never weak there
        tya
        jsr Column
        stx cM1
        sty cR1
.one
        rts

; Column: column(stage A, band bnd) -> X its middle, Y its row of LiftK.
; weak is 1 if weak. Uses tmp, tmp2, colS, sh.
        SUBROUTINE
Column
        cmp #3
        bcs .air
        lda #GORGE_STRENGTH     ; the gorge: on the seam, wide, upright
        sec
        sbc weak
        tay                     ; WIDE: row by 0 * 4 + strength
        lda LiftRow,y
        tay
        ldx #0
        rts
.air
        sta colS
        jsr ColMid
        pha
        ldx #0                  ; narrow: the eagles', and half the blue's
        lda colS
        cmp #EAGLES_BOT/16
        bcs .eagles
        cmp #VALLEY_TOP/16
        bcc .medium
        bit sh
        bvc .medium
        inx
        bne .medium
.eagles
        cmp #EAGLES_TOP/16
        bcs .medium
        inx
.medium                         ; X: 1 if narrow
        txa
        clc
        adc #2
        sec
        sbc weak
        sta tmp                 ; strength
        txa
        clc
        adc #1                  ; the profile: MEDIUM, or NARROW
        asl
        asl
        adc tmp
        tay
        lda LiftRow,y
        tay
        pla
        tax
        rts

; ---------------------------------------------------------------------
; LiftAt: lift_at(band, A) from the columns Columns found -> resHi:resLo.
; Uses X.
        SUBROUTINE
LiftAt
        sta tipX
        lda cM0
        ldy cR0
        jsr .one
        ldy cR1
        cpy #$FF
        beq .done
        lda resLo
        sta m1Lo
        lda resHi
        sta m1Hi
        lda cM1
        jsr .one
        lda resLo               ; the stronger: the second's less the first's,
        cmp m1Lo                ; signed
        lda resHi
        sbc m1Hi
        bvc .vc
        eor #$80
.vc
        bpl .done               ; the second is as strong or more
        lda m1Lo
        sta resLo
        lda m1Hi
        sta resHi
.done
        rts
; .one: one column's lift at tipX: middle A, row Y.
.one
        sec
        sbc tipX
        bcs .pos
        eor #$FF
        adc #1                  ; |x - mid|
.pos
        cmp #81
        bcc .near
        eor #$FF                ; 160 - d, the other way round
        sec
        adc #160
.near
        ldx band                ; the gorge stays as it is: it is the lesson
        cpx #GORGE_TOP
        bcc .wide
        ldx variation           ; the games to WIDE_GAMES: the distance counts
        cpx #WIDE_GAMES         ; 3/4, the columns wider. The left difficulty
        bit SWCHB               ; at A: it counts 1 5/16 times. Both: about
        bcs .normal             ; 1, so neither. BIT keeps C
        bvs .wide
        tax
        lsr
        lsr
        sta tmp
        txa
        sec
        sbc tmp
        bcs .wide               ; always: d - d/4 does not borrow
.normal
        bvc .wide
        tax
        lsr
        lsr
        sta tmp
        lsr
        lsr
        clc
        adc tmp
        stx tmp
        adc tmp
.wide
        lsr
        lsr                     ; 4 pixels a step
        cmp #16
        bcs .none
        sta tmp
        tya
        clc
        adc tmp
        tay
        ldx #0                  ; LiftK * 8, signed
        lda LiftK,y
        bpl .plus
        dex
.plus
        stx resHi
        asl
        rol resHi
        asl
        rol resHi
        asl
        rol resHi
        sta resLo
        rts
.none
        lda #0
        sta resLo
        sta resHi
        rts
