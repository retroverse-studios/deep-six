; Rail Ghost. Deep Six No. 5.
;
; One track in a cave (decisions 71, 72 and 74). The cart rides a rail on
; a ledge of rock, under a roof with teeth, lit by its lamp's beam, and
; jumps the pits, ducks where the roof dips and dodges the bats, with the
; ghost behind. The line is made from each game's seed as the cart rides
; it. A pit, a dip, a bat or the ghost costs one of three hearts: the track
; flashes and the run goes on from there. SELECT picks the game. The rules are in game.inc, ported from
; tools/railghost_model.py, and gate 8 runs the two side by side. The
; numbers the author tunes are in tune.inc.
;
; Built with SWEEP defined (make sweep), it is the kernel's test instead
; (test.inc): fire makes everything again at random every frame it is held,
; for tools/lane_sweep.py.
;
; The screen: black lines 40 to 48; the rock over the tunnel, lines 49 to
; 91, solid but for a line of cracks every eighth; the roof's teeth, 92 to
; 103, three rows of four lines; the tunnel and the track, 27 pairs, 104
; to 157; the ground under the track, 158 to 185, and its underside's
; teeth, 186 to 197; the cavern under the ground, dark, to 219; and the
; strip: while a game waits, its number, and from the
; start of a run a bar that fills toward the mouth. The test shows the
; cart's pair and the lantern's level.
;
; Build with `make` in games/05-rail-ghost.

        processor 6502
        include "vcs.h"
OVERSCAN_TIM    = 34            ; the strip ends overscan's first line at about cycle 40
T48_NO_PREP     = 1             ; the strip's pointers are set under the band, not by T48Prep
        include "frame.inc"
        include "tune.inc"      ; the numbers the author tunes
        include "small.inc"     ; small tables, as macros to put in the gaps

COL_TEXT        = $0E           ; white
COL_FIG         = $1C           ; yellow: the figure's colour in every cart
COL_LANTERN     = $2C           ; the title card's lantern, lit, as Piton's
COL_ROCK        = $06           ; the rock, in the Hollow's grey: seen in daylight
COL_RAIL        = $8E
COL_SLEEPER     = $F4
COL_ROOF        = $02           ; the rock over the tunnel, its teeth and its dips: dark grey
COL_BAR         = $1A           ; the bar: the lamp's yellow
COL_HEART       = $44           ; the hearts under it: red
COL_CANOPY      = $46           ; the canopy at the mine's mouth: red
CANOPY_X        = 104           ; and its place
LOW_BLOCKS      = 3             ; blocks of ground under the track
COL_BAT         = $5C           ; a low bat, which the cart jumps: violet
COL_BATH        = $C8           ; a high bat, which it ducks: green
LANES           = 1             ; the kernel's bands: one track
CART_X          = 32            ; the cart's left edge at rest
G_MAX           = 36            ; the pair the cart's wheels are on: 0 is the
                                ; reposition pair, 36 shows only its helmet
RIDE            = 21            ; the wheels on the rail: pair 6 of the band, 21 below its top
TOP_LINES       = 9             ; black lines 40 to 48
ROCK_BLOCKS     = 5             ; the rock, lines 50 to 89: a line of cracks and
ROCK_SOLID      = 7             ; this many solid lines, twelve times
TOOTH_LINES     = 4             ; lines a row of the roof's teeth
AIR             = 0             ; the two slots: the thing in the air,
PIT             = 1             ; and the pit

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series
swPrev          ds 1            ; switches.inc
frameCnt        ds 1
randLo          ds 1            ; rand.inc
randHi          ds 1
cartG           ds 1            ; the pair the cart's wheels are on, 0 to G_MAX
cartX           ds 1            ; the cart's left edge: CART_X and the nudge
sleep           ds 1            ; the sleepers' phase, 0 to 3
litLo           ds 1            ; lamp's lit playfield blocks, 0 to 31 (x 16..143, 4 px each)
litHi           ds 1
pose            ds 1            ; 0 riding, 1 ducking
rockCol         ds 1            ; the rock's colour, before the masks
objX            ds 1            ; the thing in the air: its left edge, 0 to 159
laneK           ds 1            ; its kind << 3 | NUSIZ1
objPtr          ds 1            ; its picture's pointer, low byte
pitX            ds 1            ; the pit: its left edge, 0 to 159
pitPtr          ds 1            ; its picture's pointer, low byte
mask            ds 1            ; the track's light
pos             ds 1            ; objX packed for the reposition pair: fine shift << 4 | count
pos2            ds 1            ; pitX packed the same, for the second reposition pair
cnt2            ds 1            ; and its count alone
p1ptr           ds 2            ; player 1's pointer. Its high byte is set once
hit             ds 1            ; what the cart touched last frame, on and under the rail: bit 7 the
                                ; playfield, 6 the pit
hitU            ds 1            ; and over the rail: bit 7 the thing in the air
ghostOn         ds 1            ; 1: this frame draws the ghost, not the cart, and its latches do not count
ghostX          ds 1            ; the ghost's left edge, when it is drawn
pfA             ds 4            ; the playfield's bytes for the roof's three rows of teeth, 0 the
pfB             ds 4            ; lowest, and for the bar, 3: PF1 left, PF2 left, PF2 right and
pfC             ds 4            ; PF1 right
pfD             ds 4
roofR           ds 1            ; the roof's own LFSR
tmp             ds 1
T48Ptr          ds 12           ; text48.inc. The high bytes are set once and stay
litM            ds 7            ; the lamp's lit playfield masks, every other byte
T48Line         ds 1
T48Tmp          ds 1
        IFCONST SWEEP
digs            ds 6            ; the strip's six characters
light           ds 1            ; the test's lantern, 0 to 4
fuel            ds 1            ; the test's fuel, for the beam's colour
bptr            ds 2            ; the beam's bytes, which the game keeps in scratch
beamC           ds 1
beamS           ds 1
        ELSE
gState          ds 1            ; WAIT, PLAY, CRASH, OVER
inPrev          ds 1            ; last frame's fire (bit 7) and up (bit 6)
edges           ds 1            ; pressed this frame: fire bit 7, up bit 6
downNow         ds 1            ; bit 5: down held
riding          ds 1            ; scratch: 0 when on the rail
kind            ds 1            ; scratch: the object's kind
scr             ds 3            ; scratch
backL           = scr           ; in Ride, before Generate: the cart's back on the track
backH           = scr+1
decided         = scr+2         ; 1: Ride decided a jump this frame
bptr            = scr           ; the kernel's, set in vertical blank: the beam's rows,
beamC           = riding        ; its colour, and 33 less the cart's front column, or 0
beamS           = kind          ; for no beam
RunFrom                         ; NewRun clears from here to RunEnd
timer           ds 1            ; the crash's flash
genLo           ds 1            ; the next segment to make
genHi           ds 1
since           ds 2            ; segments since the last thing in the air, and the last pit
slotK           ds 2            ; the two slots, the air's and the pit's: the object's kind,
slotLo          ds 2            ; and its place along the line
slotHi          ds 2
slotN           ds 1            ; bats' company, as NUSIZ1: 0 one, 1 two close, 2 two apart, 3 three
posF            ds 1            ; the cart's back along the line: pixels and a fraction
posL            ds 1
posH            ds 1
spdF            ds 1            ; the speed, 256ths of a pixel a frame
spdI            ds 1
airLo           ds 1            ; 256ths of a pixel left of a jump
airHi           ds 1
wait            ds 1            ; 1: a jump waiting for a hole's edge
upMem           ds 1            ; frames up is still remembered
grace           ds 1            ; frames the wheels have been over a hole
nudF            ds 1            ; the nudge: pixels in front of the rest place, and a fraction
nudP            ds 1
nvel            ds 1            ; its speed, 64ths of a pixel a frame, signed
barAcc          ds 1            ; the bar's count: 2 a segment, a column every 25
fuel            ds 1            ; the lamp's fuel, 255 full to 0 empty
fuelTick        ds 1            ; frames until the next fuel tick
ghostD          ds 1            ; the ghost's gap to the cart's back: pixels and a fraction
ghostF          ds 1
wicks           ds 1            ; spare wicks left: each relights a dead lamp once
hearts          ds 1            ; hearts left
warn            ds 1            ; audio warning on channel 0: kind << 4 | frames left
RunEnd
        IF slotK != since+2 || airHi != airLo+1 || wait != airLo+2 || upMem != airLo+3 || grace != airLo+4
            ECHO "a heart lost clears since, slotK and airLo to grace in two runs"
            ERR
        ENDIF
        ENDIF
RamEnd
; While the band is drawn Text48's bytes are the kernel's. The cart's
; pictures share the font's page, so two pointers keep their high bytes.
gptr            = T48Ptr        ; the cart's row
cptr            = T48Ptr+2      ; and its colour
g0              = T48Ptr+4      ; the row for line B
c0              = T48Ptr+6
klane           = T48Ptr+8      ; read, to wait three cycles
lmask           = T48Ptr+10     ; its mask
litL1           = litM          ; the lamp's lit playfield masks
litL2           = litM+2
litR2           = litM+4
litR1           = litM+6
sleepA          = T48Line       ; the sleepers' two bytes, set in vertical blank
sleepB          = T48Tmp
; In overscan the logic's scratch is Text48's too: the strip is drawn and
; the kernel has not begun.
s0              = T48Ptr
s1              = T48Ptr+2
s2              = T48Ptr+4
s3              = T48Ptr+6
s4              = T48Ptr+8
s5              = T48Ptr+10

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

        include "gfx.inc"       ; $F000: the font, the cart and its colours
; The rows' tables, in the font's page too: an indexed read that crossed a
; page would cost the kernel a cycle.
RowPF                           ; the playfield's byte on pair Y
        .byte 0, $FF, $FF, $FF          ; 0: black seam; 1 to 3: rock
        .byte $AA                       ; 4: the sleepers
        .byte $FF                       ; 5: the rail
        ds 21, 0                        ; 6 to 26: the tunnel. The wheels ride on 6
        IFCONST SWEEP
RowCol                          ; its colour, or 0 for the rock's. The game's is in gfx.inc
        .byte 0, 0, 0, 0, COL_SLEEPER, COL_RAIL
        ds 21, 0
        ENDIF
RowEnd
        SAME_PAGE Font, RowEnd-1
        IFNCONST SWEEP
; The ending's words, TO THE SKY, where Cloudbase begins: in the series'
; narrow letters (shared/tools/end_words.py), in the font's page, where
; Text48's pointers' high bytes stay.
EndText
        .byte $01,$01,$01,$01,$03
        .byte $38,$28,$28,$28,$B8
        .byte $12,$12,$13,$12,$3A
        .byte $B8,$A0,$B0,$A0,$B8
        .byte $32,$0A,$13,$22,$1A
        .byte $90,$90,$10,$A8,$A8
HeartPF                         ; PF1 for 0 to 3 hearts: a column each, a column apart
        .byte $00, $80, $A0, $A8
        SMALL_A                 ; to the end of the font's page
        ENDIF

        ALIGN 256
        include "kernel.inc"    ; the band
        include "footer.inc"
KindCol                         ; a kind's colour, ANDed with the light
        .byte $00, $00, COL_ROOF, COL_BAT, COL_BATH, $00, $1E, COL_CANOPY
KindGlow                        ; $FF: not masked by the light (the roof's dips, and fuel, which shines)
        .byte $00, $00, $FF, $00, $00, $00, $FF, $FF
KindEnd
        SAME_PAGE KindCol, KindEnd-1

; The rest of the kernel's second page: tables and routines that can sit anywhere.
        IFCONST SWEEP
        SMALL_A
        SMALL_B
        SMALL_C
        ENDIF

        include "switches.inc"
        include "rand.inc"
        include "roof.inc"      ; the roof's teeth
        include "beam.inc"      ; the beam's rows

; MaskOf: A = a column bound (exclusive), X = the mask byte, 0, 2, 4 or 6,
; tmp = its first column. -> A, the byte's bits for columns before the bound.
        SUBROUTINE
MaskOf
        sec
        sbc tmp
        bpl .pos
        lda #0
.pos
        cmp #9
        bcc .in
        lda #8
.in
        cpx #2                  ; PF2 left and PF1 right count from bit 0
        beq .lsb
        cpx #6
        bne .msb
.lsb
        clc
        adc #9
.msb
        tay
        lda MaskTab,y
        rts
Dither                          ; every other column, by mask byte: PF1 left, PF2 left,
        .byte $AA, 0, $55, 0, $AA, 0, $55       ; PF2 right, PF1 right

        IFNCONST SWEEP
; IsBat: C clear if the kind in Y is a bat. Keeps A, X and Y.
        SUBROUTINE
IsBat
        cpy #K_BATL
        bcc .not
        cpy #K_BATH+1
        rts
.not
        sec
        rts

; GhostGap: A = how far behind the cart's rest place the ghost shows: an
; eighth of its gap.
        SUBROUTINE
GhostGap
        lda ghostD
        lsr
        lsr
        lsr
        rts

        ENDIF
; Pack: A = a player 1 x, 0 to 159 -> A = fine shift << 4 | count, for a
; reposition pair. RESP1 at cycle 13 + 5 * count, counts 3 to 12, puts a
; player at x = 15 * count - 24, and HMOVE then moves it by the remainder
; less 7: count = (x + 31) / 15. That reaches x 14 to 164. x 0 to 4 are 160
; to 164. For x 5 to 13, count 2 strobes RESP1 at cycle 23, inside the
; HMOVE blank, and the player is drawn 5 later than the sum says, measured
; in two emulators.
        SUBROUTINE
Pack
        cmp #14
        bcs .far
        cmp #5
        bcs .near
        adc #160
        bcc .far
.near
        sbc #5                  ; C was set
.far
        clc
        adc #31                 ; x + 31 is 16q + r, which is 15q + (q + r)
        tay
        and #$0F
        sta tmp
        tya
        lsr
        lsr
        lsr
        lsr
        tay                     ; q
        clc
        adc tmp                 ; q + r, at most 26
        cmp #15
        bcc .rem
        sbc #15
        iny
.rem
        cpy #13                 ; count 13 is past the line, for x 164 alone:
        bcc .count              ; count 12 and the remainder 15
        dey
        lda #15
.count
        sta tmp                 ; the remainder, 0 to 15
        lda #7                  ; HMP1 moves left by 7 less it, -8 to 7
        sec
        sbc tmp
        asl
        asl
        asl
        asl
        sta tmp
        tya                     ; the count, 2 to 12
        ora tmp
        rts


        IFNCONST SWEEP
        SMALL_B                 ; to the end of the kernel's second page
        ENDIF
        ALIGN 256
        include "objects.inc"   ; the objects' pictures, the bats' and the beam's, in one page
        IFNCONST SWEEP
; The title card's lantern, Piton's relic, handed on: ten rows, the bottom
; first, as Piton draws it. In the objects' page, where p1ptr points.
TitleLantern
        .byte $3C,$7E,$5A,$5A,$5A,$7E,$24,$18,0,0
        SMALL_C                 ; the ending's words took its room in the font's
TitleLanternEnd                 ; page: here, in one page with the objects
        SAME_PAGE ObjPics, TitleLanternEnd-1
        ENDIF


; ---------------------------------------------------------------------
Reset
        COLD_START
        lda #>Font              ; the high bytes of the six pointers, for good
        ldx #10
.high
        sta T48Ptr+1,x
        dex
        dex
        bpl .high
        lda #>ObjPics
        sta p1ptr+1
        jsr Start

; Each frame: vertical blank makes the picture of the state overscan left,
; and overscan's logic makes the next state.
MainLoop
        FRAME_START
        IFNCONST SWEEP
        jsr Prepare
        lda frameCnt            ; in the first 128 of every 256 frames: the title
        bmi .game               ; card while waiting, with the lantern Piton
        ldx #COL_LANTERN        ; hands on. Or, over with a heart left, at the
        ldy #<TitleLantern      ; mine's mouth: the ending, with the canopy and
        lda gState              ; TO THE SKY. The words in Text48's pointers,
        beq .title              ; the relic in p1ptr, its colour in T48Line,
        cmp #OVER               ; which Text48 sets for itself after the card
        bne .game               ; has read it
        lda hearts
        beq .game
        ldx #COL_CANOPY
        ldy #<(ObjCanopy+11)
        lda #<(EndText+25)
        bne .card               ; never 0: the words are not at the page's start
.title
        lda #<(Logo+25)
.card
        sty p1ptr               ; the kernel's: KernelSetup makes it again
        stx T48Line
        ldx #10
.name
        sta T48Ptr,x
        sec
        sbc #5
        dex
        dex
        bpl .name
        bmi .vb                 ; X is $FE: the card
.game
        ENDIF
        jsr KernelSetup
        IFNCONST SWEEP
        ldx #0
.vb
        ENDIF
        VBLANK_END              ; line 40, A = 0
        sta CXCLR               ; this frame's collisions start from nothing
        IFNCONST SWEEP
        txa
        beq .band
        lda #0
        jsr TitleCard           ; lines 40 to 230
        jmp BarTail             ; line 232, as the bar ends
.band
        ENDIF
        ldy #TOP_LINES-1
.top
        sta WSYNC               ; lines 40 to 48: black
        dey
        bpl .top
RockTop
        lda rockCol             ; line 49: the rock, dark grey, lighter in daylight
        sta COLUPF
        lda #$FF
        sta PF1
        sta PF2
        ldy #ROCK_BLOCKS        ; lines 50 to 89
        jsr RockBlocks
        lda pos                 ; line 89
        and #$0F
        tax
        jmp LaneKernel          ; lines 90 to 231

; RockBlocks: Y blocks of solid rock, 8 lines each: a line of cracks, the
; teeth's upper rows, 2 and 1 in turn, and 7 solid lines. Entered and left
; with the playfield solid.
RockBlocks
        tya
        and #1
        tax
        inx
        sta WSYNC
        jsr PFBody
        sta WSYNC               ; and solid lines
        lda #$FF
        sta PF1
        sta PF2
        ldx #ROCK_SOLID-2
.solid
        sta WSYNC
        dex
        bpl .solid
        dey
        bne RockBlocks
        rts
RockEnd
KernelDone
        OVERSCAN_START          ; line 232
        jsr Logic
        OVERSCAN_END
        jmp MainLoop

        include "pos.inc"       ; here, where its loop sits inside a page in both builds

; ---------------------------------------------------------------------
; KernelSetup: in vertical blank. What kernel.inc expects on entry.
        SUBROUTINE
KernelSetup
        lda cartX               ; the cart, or on a ghost frame the ghost
        ldx ghostOn
        beq .cartX
        lda ghostX
.cartX
        ldx #0
        jsr PosObject           ; a line
        sta WSYNC
        sta HMOVE
        lda objX                ; the thing in the air, for the first reposition pair
        jsr Pack
        sta pos
        lda pitX                ; and the pit, for the second
        jsr Pack
        sta pos2
        and #$0F
        sta cnt2

        ldx cartG               ; the beam: 33 less the cart's front column, the first
        IFCONST SWEEP           ; clear of it, (cartX + 4) / 4. None at the test's
        ldy #0                  ; other heights: the game's are all from BEAM_TOP
        cpx #BEAM_TOP           ; to the rail
        bcc .noBeam
        cpx #22
        bcs .noBeam
        ENDIF
        lda cartX
        clc
        adc #4
        lsr
        lsr
        eor #$FF
        clc
        adc #34
        tay
.noBeam
        sty beamS
        txa                     ; its rows at the cart's height
        clc
        adc #<(BeamRows-27)
        sta bptr
        lda #>BeamRows
        sta bptr+1
        sta HMCLR               ; long after HMOVE

        ldx #0                  ; litL1..litR1 from litLo..litHi, into T48Ptr+5,7,9,11:
.lit                            ; the lamp's reach, its last five columns dithered so the
        txa                     ; light fades into the dark. tmp = the byte's first column
        asl
        asl
        sta tmp
        lda litHi               ; the lit columns, litLo to litHi
        clc
        adc #1
        jsr MaskOf
        sta s0
        IFCONST SWEEP           ; the game's light always starts at the left edge
        lda litLo
        jsr MaskOf
        eor s0
        sta s0
        ENDIF
        lda litHi               ; solid before litHi - 4, every other column after
        sec
        sbc #4
        jsr MaskOf
        ora Dither,x
        and s0
        sta litL1,x
        inx
        inx
        cpx #8
        bcc .lit
        lda fuel                ; its colour, by the fuel: warm yellow, orange, then
        beq .beamC              ; dull red, and none with the lamp out
        rol
        rol
        rol
        and #3
        tay
        lda BeamCol,y
.beamC
        sta beamC

        lda cartG               ; the cart's pointers, after the .lit loop, whose s0 is
        ldy pose                ; gptr: its wheels from the reposition pair, 0, to 9
        clc                     ; pairs under the band, 36
        adc PoseLo,y            ; all in one page
        sta gptr
        lda cartG
        clc
        adc PoseColLo,y
        sta cptr
        lda ghostOn             ; a ghost frame: the cart riding, in pale blue
        beq .notGhost
        lda #<(CartRide+RIDE-27)
        sta gptr
        lda #<(ColGhost+RIDE-27)
        sta cptr
.notGhost
        ldy sleep               ; the sleepers' phase
        lda SleepA,y
        sta sleepA
        lda SleepB,y
        sta sleepB
        lda mask
        sta lmask
        lda pos
        sta HMP1
        lda #CT_REFLECT         ; the background, the playfield and player 1 are
                                ; clear: every frame leaves them so
        sta CTRLPF
        lda #5                  ; the cart twice as wide
        sta NUSIZ0
        rts

        include "text48.inc"    ; its loops check their own pages
        IFNCONST SWEEP
TITLE_COUNT     = frameCnt      ; the card's rainbow rolls with the frames
TITLE_HERO      = CartRide      ; the rider in his cart, from the wheels
TITLE_RELIC_PTR = p1ptr         ; the lantern, or the canopy: MainLoop points it,
TITLE_RELIC_COLV = T48Line      ; and sets its colour
TITLE_NO_REFP   = 1             ; nothing in this game reflects a player
        include "title.inc"     ; the series' title card
        ENDIF

; Below: lines 161 to 219, the ground under the track, its underside's
; teeth, and the cavern under it. Outside the kernel's pages: its lines
; wait for WSYNC. Entered on line 160 with the playfield solid.
        SUBROUTINE
Below
        sta WSYNC               ; line 161: line 160 has no time left
        ldy #LOW_BLOCKS         ; lines 162 to 185: the ground
        jsr RockBlocks
        ldx #2                  ; its underside: the teeth, as the roof's
        ldy #TOOTH_LINES
.tooth
        sta WSYNC               ; lines 186 to 197
        jsr PFBody
        dey
        bne .tooth
        ldy #TOOTH_LINES
        dex
        bpl .tooth
        sta WSYNC               ; line 198: the cavern, dark to the strip
        lda #0
        sta PF1
        sta PF2
        ldy #21
.foot
        sta WSYNC               ; lines 199 to 219
        dey
        bne .foot
        IFNCONST SWEEP
        lda gState              ; waiting: the game's number. From the start of a
        bne Bar                 ; run: the bar
        ENDIF
        jmp Strip
BelowEnd

        IFNCONST SWEEP
; The bar, lines 220 to 231: two rails, and between them four lines that
; fill from the left, a column of 32 for every 12.5 segments ridden, and
; under them the hearts.
        SUBROUTINE
Bar
        sta WSYNC               ; line 220
        lda #COL_BAR
        sta COLUPF
        sta WSYNC               ; line 221
        sta WSYNC               ; line 222: the upper rail
        lda #$FF
        sta PF1
        sta PF2
        ldx #3                  ; the bar's bytes
        ldy #4
.fill
        sta WSYNC               ; lines 223 to 226
        jsr PFBody
        dey
        bne .fill
        sta WSYNC               ; line 227: the lower rail
        lda #$FF
        sta PF1
        sta PF2
        sta WSYNC               ; line 228
        sty PF1
        sty PF2
        lda #COL_HEART          ; the hearts: a column each at the left, three
        sta COLUPF              ; lines
        ldx hearts
        lda HeartPF,x
        tax
        ldy #3
.heart
        sta WSYNC               ; lines 229 to 231
        stx PF1                 ; 3   for the left half only: the playfield is
        pha                     ; 6   reflected
        pla                     ; 10
        pha                     ; 13
        pla                     ; 17
        pha                     ; 20
        pla                     ; 24
        pha                     ; 27
        pla                     ; 31
        nop                     ; 33
        nop                     ; 35
        nop                     ; 37
        lda #0                  ; 39
        sta PF1                 ; 42  after pixel 47, before 112
        dey
        bne .heart
BarTail
        sta WSYNC               ; line 232
        ldx #5                  ; overscan starts where Text48 leaves it, near cycle 32
.wait
        dex
        bne .wait
        jmp KernelDone
BarEnd
        ELSE
Bar                             ; the test has no bar: an empty stretch, for the gates' table
BarEnd
        ENDIF


        IFCONST SWEEP
        include "test.inc"      ; the kernel's test
        ELSE
        include "tables.inc"    ; the jump's arc, from tune.inc
; By kind, 0 to 6: plain, gap, low hazard, low bat, high bat, double gap,
; fuel. 7 is the canopy, which only the kernel's tables know.
KindPic                         ; its picture's pointer: the bats have their own
        .byte <ObjBlank, <ObjGap, <ObjLow, <ObjBlank, <ObjBlank, <ObjGapDouble, <ObjGem
KindSlot                        ; its slot: the pit's, or the air's
        .byte AIR, PIT, AIR, AIR, AIR, PIT, AIR
FromSeg                         ; the first segment it may come on: the opening
        .byte 0, 8, 16, 24, 24, 24, 8
AfterPit                        ; the least segments after a pit: a dip, and bats, which fly at the cart
        .byte 0, 0, DIP_AFTER_PIT, BAT_AFTER_PIT, BAT_AFTER_PIT, 0, 0
Mix                             ; the least segments between a pit and a thing in the air, by the stretch
        .byte SPACING, MIX_1, MIX_2, MIX_3
ObjOff                          ; a thing in the air: its picture's place in its segment, plus 48
        .byte 48, 48, 48, 60, 60, 48, 60
ShowLo                          ; shown while x + 16 is from here,
        .byte 0, 0, 31, 32, 32, 0, 32
ShowHi                          ; to here, less its company's span: wholly on the rail
        .byte 0, 0, 127, 152, 152, 0, 152
KindNus                         ; NUSIZ1: a dip four wide, the others one
        .byte 0, 0, 7, 0, 0, 0, 0
CopyW                           ; the span bats' company adds: two close, two apart, three
        .byte 0, 16, 32, 32
EdgeOff                         ; where the cart's back is when the front wheel
        .byte 0, <-3, 0, 0, 0, <-11, 0  ; reaches the hole, from the segment
HoleEnd                         ; the hole's end, from the segment
        .byte 0, 25, 0, 0, 0, 33, 0
WarnInit                        ; (warnKind << 4) | duration, or 0
        .byte 0, $16, $36, $4A, $5A, $26, 0
CodeKind                        ; the LFSR's three bits, before the rules
        .byte 0, 1, 2, 3, 3, 6, 6, 0
GAMES           = 3             ; easy, normal and hard
SeedLo                          ; games 1 to 3, from tools/find_seeds.py
        .byte $4C, $60, $04
SeedHi
        .byte $F1, $D2, $1A
FuelKeep                        ; eighths of the fuel rolls each game keeps, times 16
        .byte FUEL_KEEP_1*16, FUEL_KEEP_2*16, FUEL_KEEP_3*16
BatKeep                         ; quarters of the bat rolls, times 4
        .byte BAT_KEEP_1*4, BAT_KEEP_2*4, BAT_KEEP_3*4
BatSpeed                        ; pixels a frame a bat flies at the cart
        .byte BAT_SPEED_1, BAT_SPEED_2, BAT_SPEED_3
Wicks                           ; and its spare wicks
        .byte WICKS_1, WICKS_2, WICKS_3
WarnC                           ; AUDC0 by warnKind 0..5
        .byte 0, 4, 4, 12, 4, 4
WarnF                           ; AUDF0
        .byte 0, 8, 5, 22, 6, 2
WarnV                           ; AUDV0
        .byte 0, 12, 12, 12, 10, 10
GhostRate                       ; the ghost's gap, 256ths of a pixel a frame, by fuel / 32
        .byte <-GHOST_C0, <-GHOST_C1, <-GHOST_C2, <-GHOST_C3, GHOST_O4, GHOST_O5, GHOST_O6, GHOST_O7
        include "game.inc"      ; the game
        ENDIF
CodeEnd

        ECHO "ROM bytes free:", [$FFE0 - CodeEnd]d, "below $FFE0"
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"
        ECHO "Band kernel:", [LanesEnd - LaneKernel]d, "bytes, its footer", [FooterEnd - Footer]d, "; the objects' page", [ObjPicsEnd - ObjPics]d

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
