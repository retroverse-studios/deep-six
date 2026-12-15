; Cloudbase. Deep Six No. 6.
;
; M5: the run (SPEC.md section 11). The cartridge waits at the mine mouth;
; fire starts a run, and RESET starts one at any time. SELECT moves to the
; next of the three games and waits. The wing flies tools/air_model.py's
; air, frame for frame: src/fly.inc is the model's Game.frame() written
; out, and gate 8 holds the two to every byte. Left and right steer, up
; brakes, down is the speed bar, fire is big ears. Eagles fly at the wing
; in their band and collapse it; the rock flashes as it pushes the wing
; off; the sky's blues redden as the day goes; with the left difficulty
; switch at A the columns above the gorge are narrower. A run ends on top
; of the cloud, with the mark at $80, or when the day is out. There is no
; title, no sound and no ending screen yet: those are M6.
;
; The screen scrolls both ways, one colour a band, with the gorge's walls
; and spurs, the cloud caps, the birds circling in the cores, the wisps of
; the cloud, the wing with its pilot, and the strip's two bars, height and
; daylight. Nine band slots hold what the screen shows. What is fixed in a
; band is made once, when it comes on screen, and only the birds move
; from frame to frame (decision 76).
;
; The screen, lines 40 to 231:
;   40, 41      black: the way in
;   42 to 221   the sky, 90 pairs of lines: 7.5 bands of 12 pairs
;   222         black: the way out
;   223 to 226  the height bar
;   228 to 230  the daylight bar
;
; Build with `make` in games/06-cloudbase.

        processor 6502
        include "vcs.h"
        include "frame.inc"
        include "tune.inc"      ; the numbers the author tunes

PAIRS           = 90            ; the sky's pairs of lines
SLOTS           = 9             ; bands the sky can show: a part, seven, a part
PILOT_Y         = 30            ; the wing's top pair, counted up from the bottom: 2/3 down
START_BAND      = 3
TOP_BAND        = 171
GORGE_TOP       = 48
VALLEY_TOP      = 80
EAGLES_BOT      = 112
EAGLES_TOP      = 144
BAND_LINES      = 24

COL_ROCK        = $F4           ; the gorge's rock, brown
COL_WISP        = $0E           ; the cloud's wisps
COL_BAR         = $1A           ; the height bar: the series' yellow
COL_DAY         = $46           ; the daylight bar: the canopy's red
COL_EAGLE       = $20           ; an eagle, near black, brown in colour

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series
swPrev          ds 1            ; switches.inc
frameCnt        ds 1
band            ds 1            ; the wing's height: band, 3 to 250
line            ds 1            ; and scanline in the band, 0 to 23
pilotX          ds 1            ; the wing's middle, 0 to 159
pose            ds 1            ; 0 level, 1 left tip high, 2 right tip high
gState          ds 1            ; fly.inc: G_WAIT, G_PLAY, G_TOP or G_OVER, the model's states
hf              ds 1            ; the height's 256ths of a line
xf              ds 1            ; the wing's place's 256ths of a pixel
heading         ds 1            ; 1 east, $FF west
vxLo            ds 1            ; the sideways speed, 256ths, plus $200
vxHi            ds 1
liftLo          ds 1            ; the lift under the wing, last frame
liftHi          ds 1
collapse        ds 1            ; frames left of a collapse
bump            ds 1            ; frames left of the rock's flash
best            ds 1            ; the highest band reached
floor           ds 1            ; the lowest band the wing can sink to
fell            ds 1            ; bit 0 once the wing has fallen 9 bands from its best,
                                ; bit 1 once it has collapsed: for the mark
dayP            ds 2            ; the daylight left: its whole seconds times DayMul
dayF            ds 1            ; and frames of this one
colBand         ds 1            ; the band the wing's columns were found for
cM0             ds 1            ; the columns in it: middle,
cR0             ds 1            ; and LiftK's row, or $FF for none
cM1             ds 1
cR1             ds 1
pend            ds 1            ; the slot MakeSlot is to make, or $FF
eagX            ds 1            ; the eagle in the wing's band: its x, or $FF for none
eagB            ds 1            ; and that band
; The band slots, 0 the top of the screen. Bg and Pf have a byte past
; the ninth: the kernel reads the next band's as it ends each band.
sBg             ds SLOTS+1      ; the sky's colour
sPf             ds SLOTS+1      ; the playfield pattern
sPos            ds SLOTS        ; the thing's place, packed: fine shift << 4 | count
sKind           ds SLOTS        ; the thing: 0 none, 1 and 2 a bird's flaps, 3 a cap
sMid            ds SLOTS        ; a bird's column's middle, or a cap's place
lastBand        ds 1            ; the band the slots were made for
todo            ds 1            ; slots still to make after a restart
; The kernel's
pairsLeft       ds 1            ; pairs left in this band after this one, 11 to 0
bandIdx         ds 1            ; the slot being drawn
g0              ds 1            ; the wing's row for the next line A
c0              ds 1            ; and its colour
pf0             ds 1            ; this band's playfield, written on every line B
pf1             ds 1
pf2             ds 1
ctrl            ds 1            ; and CTRLPF: reflect, and whether it is in front
npf0            ds 1            ; the next band's, read on pairs 9 and 10
npf1            ds 1
npf2            ds 1
nctrl           ds 1
npfc            ds 1            ; its playfield colour
bg              ds 1            ; the sky's colour, written on every line A
cnt             ds 1            ; the reposition's count
p0p             ds 2            ; the wing's rows, by the pair count Y
c0p             ds 2            ; its colours, one pair ahead
g1p             ds 2            ; the band's thing's rows
ev              ds 2            ; the next line A's address
hA              ds 5            ; the height bar's five playfield bytes
dA              ds 5            ; the daylight bar's
hBar            ds 1            ; the columns hA shows
dBar            ds 1            ; and dA
; Scratch, for vertical blank and overscan
tmp             ds 1
tmp2            ds 1
; Overscan's scratch is the kernel's bytes that vertical blank sets again
; before every picture. fly.inc has more.
slotI           = g1p           ; the slot being made
bnd             = c0p           ; and its band
bHash           = p0p           ; the band's hash
sh              = npfc          ; the stage's hash
cmY             = bandIdx       ; ColMid keeps Y here
slotEnd         = pairsLeft
thingX          = g0            ; vertical blank's: slot 0's thing's x, before Prepare sets g0
busy            = ev            ; and 1 if this frame makes a slot, for Bars
barX            = ev            ; Bar's place in hA and dA
RamEnd
        IF RamEnd > $F6
            ECHO "RAM overflows the stack's 10 bytes"
            ERR
        ENDIF

; DAY_COLS: A = the daylight bar's columns, min(32, dayP / 256).
        MAC DAY_COLS
        lda dayP+1
        cmp #33
        bcc .dc
        lda #32
.dc
        ENDM

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

        include "gfx.inc"       ; $F000: the wing, the things, in one page
        include "tables1.inc"   ; and the patterns, in its last bytes
        include "tables.inc"    ; the sky's colours and the wing's, at a page's start
        include "lift.inc"
        include "pos.inc"
        include "switches.inc"

; ---------------------------------------------------------------------
Reset
        COLD_START
        lda #>Pics
        sta p0p+1
        sta g1p+1
        lda #>PilCol
        sta c0p+1
        lda #>PairsA
        sta ev+1
        lda #G_WAIT             ; power-on waits for fire
        jsr Restart
        lda #0                  ; the first frame's slots, all of them, before it starts
.first
        pha
        jsr StaticAt
        pla
        clc
        adc #1
        cmp #SLOTS
        bne .first
        lda #0
        sta todo
        lda sPf+SLOTS-1
        sta sPf+SLOTS
        lda sBg+SLOTS-1
        sta sBg+SLOTS

MainLoop
        FRAME_START
        jsr Prepare
        VBLANK_END
        sta AUDV0               ; A is 0: the day's tick, from overscan to here
        jmp Kernel
KernelDone
        OVERSCAN_START
        jsr Logic
        jsr Slots
        OVERSCAN_END
        jmp MainLoop

; Restart: new_run(A), A the state to start in. The wing at the mine
; mouth, the day full, for the game in variation, and no mark yet. The
; slots are made again: three on this frame, then one a frame.
        SUBROUTINE
Restart
        sta gState
        ldx variation
        lda DayLo,x
        sta dayP
        lda DayHi,x
        sta dayP+1
        lda #0
        sta dayF
        sta hf
        sta xf
        sta pose
        sta liftLo
        sta liftHi
        sta collapse
        sta bump
        sta fell
        sta mark
        sta AUDV1               ; the variometer silent
        lda #START_BAND
        sta band
        sta best
        sta floor
        sta lastBand
        lda #4
        sta line
        lda #28
        sta pilotX
        lda #1
        sta heading
        lda #<[VX_STILL + VX_HANDS]
        sta vxLo
        lda #>[VX_STILL + VX_HANDS]
        sta vxHi
        lda #SLOTS+1            ; the slots made again, from this frame
        sta todo
        lda #$FF
        sta colBand             ; the columns found again
        sta pend
        sta eagX                ; no eagle
        rts

; ---------------------------------------------------------------------
; Logic, in overscan: Game.frame()'s start. RESET starts a run; SELECT
; moves to the next game, to wait; waiting or over, fire pressed starts a
; run; playing, the wing flies a frame. swPrev's bit 7 keeps whether fire
; was held, which ReadSwitches leaves out of its answer.
        SUBROUTINE
Logic
        inc frameCnt
        lda swPrev
        sta tmp                 ; bit 7: fire held last frame
        jsr ReadSwitches        ; A: bit 0 RESET, bit 1 SELECT, pressed
        tay
        lda INPT4               ; bit 7 is 0 while fire is held
        eor #$80
        and #$80
        ora swPrev
        sta swPrev
        tya
        lsr
        bcc .noReset
        lda #G_PLAY
        jmp Restart
.noReset
        lsr
        bcc .noSelect
        ldx variation
        inx
        cpx #3
        bcc .game
        ldx #0
.game
        stx variation
        lda #G_WAIT
        jmp Restart
.noSelect
        lda gState
        cmp #G_PLAY
        bne .idle
        jmp Fly
.idle                           ; waiting, or over: fire pressed starts a run
        bit tmp
        bmi .done
        bit swPrev
        bpl .done
        lda #G_PLAY
        jmp Restart
.done
        rts

        include "fly.inc"

; Slots, in overscan, after Logic: a restart's own frame flies nothing,
; so three of its slots are made here, and the rest one a frame by MakeSlot.
        SUBROUTINE
Slots
        lda todo
        cmp #SLOTS+1
        bne .done
        lda #SLOTS
        sta todo
        ldx #3
.again
        stx slotEnd
        lda #SLOTS
        sec
        sbc todo
        jsr StaticAt
        dec todo
        ldx slotEnd
        dex
        bne .again
.done
        rts

; MakeSlot, in vertical blank after Shift: the slot Shift moved the
; others for, or one of a restart's.
        SUBROUTINE
MakeSlot
        lda todo
        beq .pend
        lda #SLOTS
        sec
        sbc todo
        jsr StaticAt
        dec todo
        beq .made
        rts
.pend
        lda pend
        bmi .none
        jsr StaticAt
        lda #$FF
        sta pend
.made
        lda sPf+SLOTS-1         ; the byte past the last slot: never shown
        sta sPf+SLOTS
        lda sBg+SLOTS-1
        sta sBg+SLOTS
.none
        rts

; BandHash: A = a band -> A = hash8(band, HASH_BAND),
; air_model's hash, worked out. Uses tmp and tmp2: its callers hold
; nothing in them.
        SUBROUTINE
BandHash
        sta tmp2                ; n
        eor #HASH_BAND
        jsr .times5             ; a = (n ^ k) * 5 + $35
        adc #$35
        sta tmp
        lsr                     ; a ^= a >> 4
        lsr
        lsr
        lsr
        eor tmp
        jsr .times5             ; a = a * 5 + n
        adc tmp2
        sta tmp
        lsr                     ; a ^= a >> 3
        lsr
        lsr
        eor tmp
        rts
.times5                         ; A * 5, mod 256, with C clear
        sta tmp
        asl
        asl
        clc
        adc tmp
        clc
        rts

; ---- the slots ------------------------------------------------------
; A slot's band changes only when the view crosses into a new band, so
; what is fixed in a band is made once, by SlotStatic, and kept: when the
; view climbs a band the slots move down one and slot 0 is made; when it
; sinks, they move up and slot 8 is made. A restart makes them all: three
; on its own frame, then one a frame while the wing flies. Only the birds move from frame to frame: SlotMove places them.

; StaticAt: make slot A, whose band is lastBand + 5 - A. Uses everything.
        SUBROUTINE
StaticAt
        sta slotI
        IF TOP_BAND + 5 > 255
            ECHO "StaticAt: a slot's band must fit a byte"
            ERR
        ENDIF
        eor #$FF
        sec
        adc lastBand
        clc
        adc #5
        sta bnd
; SlotStatic: slot slotI from band bnd: its sky colour and playfield, and
; its thing: none; a cap, with its place; or a bird, with its column's
; middle, which SlotMove circles it round.
SlotStatic
        ldx slotI
        lda bnd
        lsr
        lsr
        lsr
        tay
        lda SkyCol,y            ; the sky: at dusk its blues turn toward red
        sta sBg,x               ; and darken, and the cloud's grey darkens.
        jsr Dusk                ; The gorge's haze stays
        beq .sky
        tay
        lda sBg,x
        bmi .blue               ; the blues and the haze; the grey is positive
        sec
        sbc DuskDim-1,y
        bcs .dark               ; the cloud is $0A or more: no borrow
.blue
        cmp #$A0
        bcs .sky                ; the haze, $F6 to $FA
        sec
        sbc DuskSub-1,y         ; never borrows: a blue's brightness is 6 or more
.dark
        sta sBg,x
.sky
        lda #0
        sta sKind,x
        lda #2                  ; no thing: the reposition still lands in its window
        sta sPos,x
        lda #PAT_ROCK
        ldy bnd
        cpy #START_BAND
        bcc .pat                ; under the mine mouth: rock
        lda #PAT_CLEAR
        cpy #TOP_BAND
        bcs .pat                ; over the cloud: clear sky
        tya
        jsr BandHash            ; the band's hash: its spur or wisp, wobble and bird
        sta bHash
        ldx slotI
        lsr
        lsr
        lsr
        and #1                  ; bit 3: a spur, as SPUR's 0, 4, 0, 4; or which wisp
        ldy bnd
        cpy #GORGE_TOP
        bcs .notGorge
        cpy #16
        bcs .spur
        lda #0                  ; no spurs in the first 16 bands: the gorge teaches
.spur
        clc
        adc #PAT_WALL
        bcc .pat
.notGorge
        cpy #EAGLES_TOP
        bcc .open
        sta tmp                 ; the cloud: which wisp, and by the band's parity
        tya                     ; reflected or repeated, so that wisps do not line up
        and #1
        asl
        ora tmp
        clc
        adc #PAT_WISP
        bne .pat
.open
        cpy #VALLEY_TOP         ; the blue: a wisp behind the wing in the
        bcc .clear              ; bands whose hash has bit 7, so that the
        cpy #EAGLES_BOT         ; climb shows; C is clear
        bcs .clear
        bit bHash
        bpl .clear
        tya                     ; which by the band's parity, so that wisps
        and #1                  ; in the bands next to each other do not stack
        adc #PAT_HAZE
        bne .pat
.clear
        lda #PAT_CLEAR
.pat
        sta sPf,x
        ldy bnd                 ; things live from the valley to the eagles
        cpy #GORGE_TOP
        bcc .out
        cpy #EAGLES_TOP
        bcc .things
.out
        rts
.things
        lda bnd
        lsr
        lsr
        lsr
        lsr
        jsr ColMid
        ldx slotI
        sta sMid,x
        lda bnd
        and #15
        cmp #15
        bne .bird
        lda sMid,x              ; a cap on the top band of a stage's column
        sec
        sbc #16                 ; it is 32 wide
        bcs .capX
        adc #160
.capX
        cmp #128
        bcc .capIn
        lda #127                ; kept whole: it is four times as wide
.capIn
        cmp #8
        bcs .capOk
        lda #8                  ; the reposition reaches 8 to 157
.capOk
        sta sMid,x              ; a cap's place, where a bird keeps its middle
        tay
        lda PackT,y
        sta sPos,x
        lda #3
        sta sKind,x
        rts
.bird
        cpy #VALLEY_TOP         ; birds in the valley and the eagles' layer,
        bcc .birdLayer          ; in the bands whose hash has bit 2
        cpy #EAGLES_BOT
        bcs .eagles
        lda bHash               ; the blue: fewer, in the bands whose hash
        and #12                 ; has bits 2 and 3
        cmp #12
        bne .none
        beq .one
.eagles
        cmp #EAGLE_ROW          ; A: band & 15. An eagle column's eagle
        bne .birdLayer
        bit sh                  ; is in its band EAGLE_ROW
        bpl .birdLayer
        lda #4
        bne .kind
.birdLayer
        lda bHash
        and #4
        beq .none
.one
        lda #1
.kind
        sta sKind,x
.none
        rts

; Dusk: A = the sky's dusk step, (32 - the daylight's columns) / 4, 0 to 8,
; and Z set for 0. Keeps X and Y.
        SUBROUTINE
Dusk
        DAY_COLS
        eor #$FF
        sec
        adc #32
        lsr
        lsr
        rts

; The kernel and Prepare sit at the top of the ROM, the line A's at the
; start of KERNEL_PAGE, so the code below it has no gap.
KERNEL_PAGE     = $FB00
Code1End
        IF Code1End > KERNEL_PAGE
            ECHO "the code runs into the kernel's page by", [Code1End - KERNEL_PAGE]d, "bytes"
            ERR
        ENDIF
        ORG KERNEL_PAGE
        include "kernel.inc"    ; the line A's, in one page, then line B and the rest

; ---------------------------------------------------------------------
; Prepare, in vertical blank: the nine slots, the wing and the first
; band's thing placed, the kernel's pointers and its first band.
        SUBROUTINE
Prepare
        jsr Shift
        lda pend                ; a slot to make: no bar this frame.
        eor #$FF                ; pend is $FF when there is none
        ora todo
        sta busy
        jsr MakeSlot
        jsr SlotMove
        lda sPf+SLOTS-1         ; the byte past the last slot: never shown
        sta sPf+SLOTS
        lda sBg+SLOTS-1
        sta sBg+SLOTS

; The wing: player 0, twice as wide, its left edge 7 to the left of its
; middle. Its rows are at pairs 30 to 23 whatever the pose.
        lda pilotX
        sec
        sbc #7
        bcs .px
        adc #160
.px
        ldx #0
        jsr PosObject
        lda sKind               ; the top band's thing, in case the screen
        beq .noThing            ; starts below its reposition pair
        lda thingX
        ldx #1
        jsr PosObject
.noThing
        sta WSYNC
        sta HMOVE
        lda #5
        sta NUSIZ0              ; the wing: twice as wide
        lda #1
        sta VDELP1              ; the thing's rows go in on line B, shown on line A
        ldx pose
        lda PoseLo,x
        sta p0p
        lda PoseRef,x
        sta REFP0
        lda #<(PilCol-24)
        sta c0p
        lda #0
        sta bandIdx
        lda line                ; the top pair is pair 11 - line / 2 of its band
        lsr
        sta pairsLeft
        ldx sKind               ; the top band's thing: its pointer as pair 3 would
        lda KShape,x            ; have set it, where pair 3's Y is 87 + its pair
        sec
        sbc #87
        sec
        sbc #11
        clc
        adc pairsLeft           ; less (11 - pairsLeft)
        sta g1p                 ; gfx1 = shape + 8 - Y3, from tables at $x0A0 on: no borrow
        lda KCol,x
        sta COLUP1
        lda KNus,x
        sta NUSIZ1
        ldx #3                  ; the top band's playfield, and the next band's:
.pf                             ; a screen that starts on pair 10 or 11 misses
        lda PatOff,x            ; the pairs that read it
        clc
        adc sPf
        tay
        lda PatPF0,y
        sta pf0,x
        lda PatOff,x
        clc
        adc sPf+1
        tay
        lda PatPF0,y
        sta npf0,x
        dex
        bpl .pf
        ldx sPf
        lda PatCol,x
        eor bump                ; the rock flashes while it pushes the wing off
        sta npfc
        lda sBg
        sta bg
        lda sPos                ; if the screen starts on the reposition pair
        and #$0F
        sta cnt
        ldy #PAIRS              ; the top pair's wing row, and its colour: c0p is a pair ahead
        lda (p0p),y
        sta g0
        iny
        lda (c0p),y
        sta c0
        sta HMCLR               ; long past 24 cycles after HMOVE
        jmp Bars

; SlotMove, in vertical blank: each bird's place and flap this frame.
; It circles its column's middle: mid + Swing[(frame / 4 + band * 5) & 15].
; An eagle circles the far side, mid + 80, and is twice as wide; the one
; in the wing's band, while it flies at the wing, is at eagX. Slot 0's
; thing's place goes to thingX, for PosObject.
eagSlot         = pairsLeft     ; the slot of the eagle that flies at the wing
        SUBROUTINE
SlotMove
        lda #$FF
        ldx eagX
        inx
        beq .noEagle            ; eagX is $FF: none
        lda lastBand            ; its band's slot: lastBand + 5 - eagB
        clc
        adc #5
        sec
        sbc eagB
.noEagle
        sta eagSlot
        lda sMid                ; slot 0: a cap's place, or a bird's for now
        sta thingX
        lda frameCnt
        lsr
        lsr
        sta tmp                 ; frame / 4
        lda band                ; slot 0's band is band + 5
        clc
        adc #5
        sta tmp2
        asl
        asl
        adc tmp2                ; band * 5, mod 256: C does not matter
        clc
        adc tmp
        sta tmp                 ; the phase, for slot 0; each slot down is 5 less
        ldx #0
.slot
        lda sKind,x
        beq .next
        cmp #3
        beq .next
        and #4
        sta tmp2                ; 4 for an eagle
        lda tmp
        and #15
        tay
        lda Swing,y             ; mid + swing, round the screen
        bmi .left
        clc
        adc sMid,x
        cmp #160                ; at most 159 + 9: no carry
        bcc .placed
        sbc #160
        bcs .placed
.left
        clc
        adc sMid,x
        bcs .placed             ; a negative swing that did not borrow
        adc #160
.placed
        ldy tmp2
        beq .bird
        cpx eagSlot             ; an eagle: flying at the wing,
        bne .far
        lda eagX
        jmp .eagle
.far
        clc                     ; or circling the far side
        adc #80
        cmp #160
        bcc .eagle
        sbc #160
.eagle
        sec
        sbc #4                  ; twice as wide: 4 more to the left
        bcs .bird
        adc #160
.bird
        sec
        sbc #4                  ; the bird is 8 wide
        bcs .bx
        adc #160
.bx
        cmp #8                  ; places 8 to 157 only: the reposition reaches those
        bcs .notLow
        lda #8
.notLow
        cmp #158
        bcc .inX
        lda #157
.inX
        cpx #0
        bne .notTop
        sta thingX
.notTop
        tay
        lda PackT,y
        sta sPos,x
        ldy tmp2                ; its picture: a bird's is 1, an eagle's 4
        bne .flapper
        iny
.flapper                        ; its flap: wings up, then level, every 8
                                ; frames, so it reads as a bird and not an arrow
        lda frameCnt
        and #8
        beq .flap
        iny
.flap
        sty sKind,x
.next
        lda tmp
        sec
        sbc #5
        sta tmp
        inx
        cpx #SLOTS
        bne .slot
        rts

; ColMid: the middle of stage A's column in band bnd, as air_model's
; column(): t = (base + wind * LEAN * (band - first) + wobble) mod
; 2 * COL_SPAN, where first = 16 * stage - 6, folded back above COL_SPAN,
; and the middle is COL_EDGE + t. For stages 3 and up. bHash is band bnd's hash.
; -> A. Keeps Y. Uses X, tmp, tmp2, and leaves the stage's hash in sh.
        IF LEAN != 2
            ECHO "ColMid doubles for LEAN: it must be 2"
            ERR
        ENDIF
        IF 2 * COL_SPAN > 251 || 2 * COL_SPAN < 150 + 4 * 21 + 4 - 2 * COL_SPAN || COL_EDGE + COL_SPAN > 159
            ECHO "ColMid folds once in a byte: COL_SPAN does not fit"
            ERR
        ENDIF
        SUBROUTINE
ColMid
        sty cmY
        tax
        lda StageH,x
        sta sh
        txa                     ; d = band - first = band - 16 * stage + 6
        asl
        asl
        asl
        asl
        eor #$FF
        sec
        adc bnd
        clc
        adc #6
        sta tmp2
        lda sh
        lsr
        lsr
        lsr
        lsr
        and #3
        tax                     ; the wind: -2, -1, +1, +2
        lda tmp2                ; LEAN * |wind| * d: LEAN is 2
        asl
        cpx #1
        beq .w1
        cpx #2
        beq .w1
        asl                     ; |wind| 2
.w1
        sta tmp
        lda sh                  ; base = (h & 15) * 10
        and #15
        asl
        sta tmp2
        asl
        asl
        adc tmp2                ; C is clear
        sta tmp2
        lda tmp
        cpx #2
        bcs .east
        eor #$FF                ; west: base - lean, mod 2 * COL_SPAN
        sec
        adc tmp2
        bcs .wob
        adc #2*COL_SPAN         ; C is clear
        jmp .wob
.east
        clc
        adc tmp2
        cmp #2*COL_SPAN
        bcc .wob
        sbc #2*COL_SPAN
.wob
        sta tmp2
        lda bHash               ; the wobble: -4, 0, +4, 0 by bits 0 and 1
        and #3
        tax
        lda tmp2
        cpx #0
        bne .up
        sec                     ; -4, mod 2 * COL_SPAN
        sbc #4
        bcs .fold
        adc #2*COL_SPAN         ; C is clear; 220 to 223, never 0
        bne .fold
.up
        clc
        adc Wobble,x            ; 0 or +4
        cmp #2*COL_SPAN
        bcc .fold
        sbc #2*COL_SPAN
.fold
        cmp #COL_SPAN+1         ; above COL_SPAN: 2 * COL_SPAN - t
        bcc .edge
        eor #$FF
        adc #2*COL_SPAN         ; C is set: 255 - t + 2 * COL_SPAN + 1
.edge
        clc
        adc #COL_EDGE
        ldy cmY
        rts

; Bars: the strip's two bars, 32 columns of 4 pixels across five playfield
; bytes: the height, from band 3 to 251, and the daylight left. dayP is
; the seconds left times DayMul, 8192 / DAY rounded up, so its high byte
; is the daylight's columns. A bar is drawn again only when it changes, one
; bar a frame, and not on a frame that makes a slot.
        SUBROUTINE
Bars
        lda busy
        bne .none
        lda band
        sec
        sbc #START_BAND
        lsr
        lsr
        lsr
        sta tmp
        lsr
        clc
        adc tmp                 ; 168 bands in 31 columns: 3/16 of the climb
        cmp hBar
        beq .day
        sta hBar
        ldx #0
        beq Bar
.day
        lda dayP+1              ; the daylight: at most 32 columns
        cmp #33
        bcc .dayOk
        lda #32
.dayOk
        cmp dBar
        beq .none
        sta dBar
        ldx #5
        bne Bar
.none
        rts

; Bar: A = columns, 0 to 32, into hA + X to hA + X + 4: left PF1 from its
; top bit, left PF2 from its bottom bit, then the right half's PF0, PF1
; and PF2 the same way. Uses Y, tmp, tmp2.
Bar
        stx barX
        sta tmp2                ; columns still to place
        ldy #0
.seg
        lda tmp2
        cmp SegSize,y
        bcc .few
        lda SegSize,y
.few
        sta tmp                 ; columns in this byte
        lda tmp2
        sec
        sbc tmp
        sta tmp2
        lda SegBase,y
        clc
        adc tmp
        tax
        lda Fill,x
        ldx barX
        sta hA,x
        inc barX
        iny
        cpy #5
        bne .seg
        rts

; Shift, at the start of vertical blank: keep the slots in step with the
; band. It moves them, and MakeSlot then makes the new one.
        SUBROUTINE
Shift
        lda todo
        bne .done
        lda band
        cmp lastBand
        beq .done
        bcc .sank
        sbc #1                  ; C is set
        cmp lastBand
        bne .jump
        ldx #SLOTS-1            ; up a band: each slot takes the one above's
.down
        lda sBg-1,x
        sta sBg,x
        lda sPf-1,x
        sta sPf,x
        lda sMid-1,x
        sta sMid,x
        lda sKind-1,x
        sta sKind,x
        lda sPos-1,x
        sta sPos,x
        dex
        bne .down
        lda band
        sta lastBand
        lda #0
        beq .make
.sank
        adc #1                  ; C is clear
        cmp lastBand
        bne .jump
        ldx #0                  ; down a band: each slot takes the one below's
.up
        lda sBg+1,x
        sta sBg,x
        lda sPf+1,x
        sta sPf,x
        lda sMid+1,x
        sta sMid,x
        lda sKind+1,x
        sta sKind,x
        lda sPos+1,x
        sta sPos,x
        inx
        cpx #SLOTS-1
        bne .up
        lda band
        sta lastBand
        lda #SLOTS-1
.make
        sta pend
.done
        rts
.jump                           ; more than a band at once: make them all again
        lda band
        sta lastBand
        lda #SLOTS
        sta todo
        rts

; Prepare's: the four pattern tables' offsets, here for want of room below the kernel
PatOff  .byte 0, PatPF1-PatPF0, PatPF2-PatPF0, PatCtl-PatPF0 ; for Prepare, with pf0 to ctrl in order
        IF (pf1 != pf0+1) || (pf2 != pf0+2) || (ctrl != pf0+3) || (npf1 != npf0+1) || (npf2 != npf0+2) || (nctrl != npf0+3)
            ECHO "Prepare needs pf0 to ctrl, and npf0 to nctrl, in order"
            ERR
        ENDIF

CodeEnd
        ECHO "ROM bytes free:", [KERNEL_PAGE - Code1End + $FFE0 - CodeEnd]d, "below $FFE0:", [KERNEL_PAGE - Code1End]d, "below the kernel and", [$FFE0 - CodeEnd]d, "above it"

; ---------------------------------------------------------------------
        ORG $FFFA
        .word Reset, Reset, Reset
