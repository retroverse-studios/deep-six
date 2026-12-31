; Soundings. Deep Six No. 1.
;
; Milestones M2 and M4, in part: a dive that can be played. The generator
; makes the trench; the submarine steers with a little drift and dives at
; three rates; walls, mines, eels, vents, jellyfish and wrecks do what the
; spec says; oxygen, spare tanks, the depth, the floor at 6,000 fathoms
; and the mark. The walls are lit all the time: the ping and the dark are
; M3. There is no sound yet: M5.
;
; The rules are in game.inc, ported from tools/soundings_model.py.
;
; Built with SWEEP defined (make sweep), it is M1's kernel test instead
; (sweep.inc): no game, the trench scrolling by itself, the stick steering
; and filling and emptying the tank, everything made again at random each
; frame while fire is held, and SELECT holding the picture still.
;
; The status strip, at the bottom as in Piton (decision 20):
;   the game    characters 0-3 the depth in fathoms, 5 the spare tanks,
;               or the mark once a run is over
;   the test    characters 0-1 pairs scrolled within the band, 3-5 the
;               submarine's x
;
; Build with `make` in games/01-soundings.

        processor 6502
        include "vcs.h"
OVERSCAN_TIM    = 34            ; the strip ends overscan's first line at about cycle 40
        include "frame.inc"

COL_TEXT        = $0E           ; white
COL_SUB         = $1C           ; yellow: the figure's colour in every cart
COL_AMB         = $94           ; the walls by daylight, and by the submarine's lamp
COL_PING        = $90           ; the ping's light: this hue, at SonarLum's brightness
COL_FULL        = $9E           ; a jellyfish's light on its band
COL_OVER        = $04           ; once a run is over, the colour goes out of the walls
JELLY           = 4             ; a band's thing, the one kind the light needs to know
COL_O2_OK       = $C8           ; the gauge: green from half a tank up,
COL_O2_LOW      = $1A           ; yellow from a quarter,
COL_O2_OUT      = $44           ; red below that
O2_FULL         = 64
BANDS           = 8
ROWS            = 16
SUB_MIN         = 16
SUB_MAX         = 136

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series
swPrev          ds 1            ; switches.inc
ClearFrom                       ; a new game clears from here to ClearEnd, and mark
frameCnt        ds 1
pgCnt           ds 1            ; frameCnt's wraps: which page the wait shows
randLo          ds 1            ; rand.inc
randHi          ds 1
scroll          ds 1            ; pairs of band 0 scrolled away, 0 to 11
subX            ds 1            ; the submarine's left edge
oxygen          ds 1            ; 0 to 64
hit             ds 1            ; what the submarine touched last frame: bit 7 a thing, bit 6 the wall
depthHi         ds 1            ; fathoms, four BCD digits: the thousands are the zone
ping            ds 1            ; 0, or the ping's radius in rows, plus 1
gState          ds 1            ; PLAY 0, WAIT 1, OVER $80
        IFNCONST SWEEP
depthLo         ds 1
scrollAcc       ds 1            ; quarters of a pair toward the next
subLo           ds 1            ; the submarine's x, the fraction
vx              ds 1            ; and its speed across, signed, in sixteenths of a pixel a frame
tanks           ds 1            ; spare tanks
wrecks          ds 1
flags           ds 1            ; bit 7: a mine was touched. Bit 6: band slot 7 is to be made. Bit 5: resting on rock
snd0            ds 1            ; channel 0's count: its low four bits are the volume
firePrev        ds 1            ; last frame's fire: $80 held
press           ds 1            ; bit 7: fire was pressed this frame
        ENDIF
rowByte         ds ROWS         ; wall width << 3 | pillar code
bandX           ds BANDS        ; the band's thing: its left edge,
bandKind        ds BANDS        ; its kind in bits 0 to 2; the wider wall of its rows in 3 to 6; bit 7 an eel going left
ClearEnd
bandPos         ds BANDS        ; and its place packed for the kernel: fine shift, count
rowCol          ds ROWS         ; each row's light: its COLUPF, black in the dark. Made in vertical blank
thingCol        ds 1            ; the colour of the next band's thing, by the light on it
; the kernel's scratch
pf0             ds 1            ; the row on screen
pf1             ds 1
pf2             ds 1
pfCol           ds 1
rowW            ds 1            ; the next row's wall width
rowPil          ds 1            ; and its pillar's bits of PF2
rowNext         ds 1            ; the row after that one
g0              ds 1            ; the next pair's pictures
g1              ds 1
gfx1            ds 2            ; the band's thing's picture, less the pair it starts on
pairsLeft       ds 1            ; pairs left in the band, 11 to 0
bandIdx         ds 1
ev              ds 2            ; the event's address
tmp             ds 1
; The gauge's playfield bytes and colour. The kernel draws the gauge first
; and sets these five of its own bytes after it, so they cost no RAM.
gaugeA          = g0            ; left PF1
gaugeB          = g1            ; left PF2
gaugeC          = pairsLeft     ; right PF0
gaugeD          = bandIdx       ; right PF1
gaugeE          = tmp           ; right PF2
gaugeCol        = ev
T48Ptr          ds 12           ; text48.inc
T48Line         ds 1
T48Tmp          ds 1
RamEnd

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

        include "kernel.inc"    ; $F000: the Band kernel's pairs
        include "switches.inc"  ; in the room the kernel's page has left
        include "rand.inc"

        ALIGN 256
T48_LINES       = 1             ; Page sets Text48's height: 49 lines for the code
        include "text48.inc"    ; Text48's loops and the font
        include "font.inc"
; The title, SOUNDINGS, as six more glyphs straight after the font: codes 12
; to 17. Letters 4 pixels wide, the I one. Rows bottom first, as the font's.
GLYPH_LOGO      = 12
Logo
        .byte $1C,$02,$0C,$10,$0E
        .byte $63,$94,$94,$94,$64
        .byte $25,$A5,$AD,$B5,$A5
        .byte $CA,$2A,$2A,$2B,$CA
        .byte $4E,$52,$D6,$50,$4E
        .byte $E0,$10,$60,$80,$70
LogoEnd
        SAME_PAGE Font, LogoEnd-1
        IFNCONST SWEEP
PhaseShow                       ; the wait's eight turns: the title, the trench,
        .byte 1, 0, PAGE_HOW, PAGE_HOW  ; HOW TO PLAY, the manual's code, the trench
        .byte PAGE_CODE, PAGE_CODE, PAGE_CODE, 0
        ENDIF

; Touch: what the submarine touched in the trench, from the collision
; latches: bit 7 the band's thing, bit 6 the wall. Read by the kernel's
; last line, and by the title card's, so that hit is the same either way.
        SUBROUTINE
Touch
        lda CXPPMM
        asl
        lda CXP0FB
        ror
        and #$C0
        sta hit
        rts

        ALIGN 256
        include "kernel2.inc"   ; the way in, the oxygen gauge, line 219
        include "pages.inc"     ; the pages' numbers; their glyphs go at $FF00

        IFNCONST SWEEP
; Choose: in vertical blank, what this frame shows, in X: 0 the trench, 1
; the title card, or a page's offset in PageData. A dive shows the trench.
; The wait goes round eight turns of 128 frames, by PhaseShow. After a dive
; that reached the floor, every other turn shows the ending.
        SUBROUTINE
Choose
        ldx #0
        lda gState
        beq .rts                ; a dive
        bmi .over
        lda pgCnt
        asl
        bit frameCnt
        bpl .even
        ora #1
.even
        and #7
        tay
        ldx PhaseShow,y
.rts
        rts
.over
        bit frameCnt
        bpl .rts
        lda depthHi             ; 6,000 fathoms: only the floor, where End sets it
        cmp #$60
        bne .rts
        ldx #PAGE_END
        rts
        ENDIF

        ALIGN 256
; The walls' tables, then the things' pictures: 8 rows each, the bottom row
; first, with 4 blank rows before each one and after the last. The kernel
; reads a thing's picture with the pair counter, which runs on down past its
; bottom row for 4 pairs before the next band's picture takes over.
;
; The pictures come after the walls so that they sit in the upper part of
; this page: a picture's address less a pair, 92 at the most, is then still
; in the page, and the pointer's high byte never changes.
ShapePage
        include "tables.inc"    ; the walls, the pillars: 104 bytes
        ds 4, 0
SNone
        ds 8, 0
        ds 4, 0
SMine
        .byte %00100100
        .byte %01111110
        .byte %11111111
        .byte %01111110
        .byte %11111111
        .byte %01111110
        .byte %00100100
        .byte %00011000
        ds 4, 0
SEel
        .byte %00000000
        .byte %00000110
        .byte %11001111
        .byte %11111111
        .byte %01111001
        .byte %00110000
        .byte %00000000
        .byte %00000000
        ds 4, 0
SVent
        .byte %11111111
        .byte %01111110
        .byte %00111100
        .byte %00011000
        .byte %00000000
        .byte %00010000
        .byte %00000100
        .byte %00100000
        ds 4, 0
SJelly
        .byte %01010101
        .byte %10101010
        .byte %01010101
        .byte %11111111
        .byte %11111111
        .byte %11011011
        .byte %01111110
        .byte %00111100
        ds 4, 0
SWreck
        .byte %11111111
        .byte %01111110
        .byte %00010000
        .byte %00010000
        .byte %00111000
        .byte %00010000
        .byte %00010000
        .byte %00000000
        ds 4, 0
SHatch                          ; on the floor: a collar, a spindle and a wheel
        .byte %11111111
        .byte %11111111
        .byte %01111110
        .byte %01111110
        .byte %00011000
        .byte %01111110
        .byte %00000000
        .byte %00000000
        ds 4, 0

ShapeTop                        ; by kind: the low byte of the picture's address, plus 8
        .byte <(SNone+8), <(SMine+8), <(SEel+8), <(SVent+8)
        .byte <(SJelly+8), <(SWreck+8), <(SHatch+8), <(SNone+8)
KindCol                         ; a thing's colour in the light:
        .byte $00, $36, $C8, $0E, $5A, $28, $0E, $00
KindDark                        ; and in the dark: a vent glows faintly, a jellyfish is
        .byte $00, $00, $00, $06, $5A, $00, $0A, $00    ; its own light and so is the hatch, the rest are unseen
ShapePageEnd
        IF (ShapePage / 256) != ((ShapePageEnd - 1) / 256)
            ECHO "the things' pictures do not fit their page"
            ERR
        ENDIF
        IF (SNone + 8 - 92) < ShapePage
            ECHO "the things' pictures are too low in their page"
            ERR
        ENDIF

        include "subrow.inc"    ; the submarine's picture by pair

; ---------------------------------------------------------------------
Reset
        COLD_START
        lda #9                  ; Text48's height for the first strip
        sta T48Line
        jsr Start

; Each frame: vertical blank makes the picture of the state overscan left,
; and overscan's logic makes the next state.
MainLoop
        FRAME_START
        jsr KernelSetup         ; the bands' places, the top row, the players, the gauge
        jsr Strip               ; the strip's six characters
        jsr T48Prep
        IFNCONST SWEEP
        jsr Choose              ; X: the trench, the title or a page
        dex
        bpl .notTrench
        ENDIF
        VBLANK_END              ; line 40, A = 0
        jmp BandKernel          ; lines 40 to 231
        IFNCONST SWEEP
.notTrench
        VBLANK_END              ; A = 0
        inx                     ; Choose's X again
        jsr Page                ; or the title card: lines 40 to 230, early in 231
        sta WSYNC               ; line 232
        jsr Touch               ; 30: what the footer reads, so that hit is the same
                                ; on every frame. Overscan starts where the strip's does
        ENDIF
KernelDone
        OVERSCAN_START          ; line 232
        jsr Logic
        OVERSCAN_END
        jmp MainLoop

; ---------------------------------------------------------------------
; KernelSetup: in vertical blank. What kernel.inc expects on entry.
        SUBROUTINE
KernelSetup
        jsr Light               ; every row's light, into rowCol
        ldx #BANDS-1            ; each band's place, packed for the reposition pair:
.pack                           ; fine shift << 4 | count. The pair strobes RESP1 at
        lda bandX,x             ; cycle 16 + 5 * count, which puts a player at
        lsr                     ; x = 15 * count - 15, and HMOVE moves it left by the
        lsr                     ; shift, -7 to 7. So count = (x + 22) / 15 and the shift
        lsr                     ; is 7 less the remainder. The tables hold the count and
        lsr                     ; remainder for x = 0, 16, 32 ...: the low four bits of
        tay                     ; x then add at most one more 15. A loop that took 15
        lda bandX,x             ; off at a time cost eight bands 400 cycles more
        and #$0F
        clc
        adc PackR,y
        cmp #15
        bcc .rem
        sbc #15
.rem
        sta tmp                 ; the remainder. C is set if a 15 came off
        lda PackQ,y
        adc #0
        sta bandPos,x           ; the count
        lda #7
        sec
        sbc tmp
        asl
        asl
        asl
        asl
        ora bandPos,x
        sta bandPos,x
        dex
        bpl .pack

        ldx #0                  ; the top row: row 0, or row 1 from pair 6 on
        lda scroll
        cmp #6
        bcc .row0
        inx
.row0
        jsr RowOf               ; its width and pillar, as pairs 5 and 11 leave them
        lda rowCol,x
        sta pfCol               ; and its light
        inx
        stx rowNext
        ldy rowW                ; and its playfield, as pairs 6 and 0 do
        lda WallPF0,y
        sta pf0
        lda WallPF1,y
        sta pf1
        lda WallPF2,y
        ora rowPil
        sta pf2

        ldx #1                  ; the colour pair 10 of the band above would have left:
        lda scroll              ; band 1's if the trench starts on pair 11, else band 0's
        cmp #11
        beq .tint
        dex
.tint
        jsr Tint
        sta thingCol
        ldx #0
        jsr Tint
        sta COLUP1              ; and band 0's own, for a thing already on the screen
        lda bandKind            ; its picture. Pair 3 of band 0 would have been pair
        and #7                  ; 81 + scroll
        tax
        lda scroll
        clc
        adc #PAIRS-3
        sta tmp
        lda ShapeTop,x
        sec
        sbc tmp
        sta gfx1
        lda #>ShapePage         ; the pictures sit high enough in their page
        sta gfx1+1              ; that this never changes

        lda subX                ; place the players
        ldx #0
        jsr PosObject
        lda bandX
        ldx #1
        jsr PosObject
        sta WSYNC
        sta HMOVE               ; 3
        lda #COL_SUB
        sta COLUP0
        lda #>PairW
        sta ev+1

; The gauge: n = oxygen / 2 columns, 0 to 32, across five playfield bytes.
; It takes far more than the 24 cycles HMCLR must wait after HMOVE.
        lda #COL_O2_OUT
        ldx oxygen
        cpx #O2_FULL/4
        bcc .colour
        lda #COL_O2_LOW
        cpx #O2_FULL/2
        bcc .colour
        lda #COL_O2_OK
.colour
        sta gaugeCol
        txa
        lsr
        cmp #33
        bcc .n
        lda #32
.n
        tax                     ; X = columns still to place
        jsr Seg8
        lda FillHi,y
        sta gaugeA              ; left PF1: columns 0 to 7, from its top bit
        jsr Seg8
        lda FillLo,y
        sta gaugeB              ; left PF2: 8 to 15, from its bottom bit
        ldy #4
        jsr SegN
        lda FillLo,y
        asl
        asl
        asl
        asl
        sta gaugeC              ; right PF0: 16 to 19, bits 4 to 7
        jsr Seg8
        lda FillHi,y
        sta gaugeD              ; right PF1: 20 to 27
        jsr Seg8                ; uses tmp, which is gaugeE, before it is set
        lda FillLo,y
        sta gaugeE              ; right PF2: 28 to 31
        sta HMCLR
        rts

; Seg8, SegN: take up to 8, or Y, columns from X. Y = how many, X = what is left.
        SUBROUTINE
Seg8
        ldy #8
SegN
        sty tmp
        cpx tmp
        bcs .full
        txa
        tay
        ldx #0
        rts
.full
        txa
        sec
        sbc tmp
        tax
        rts

FillHi  .byte $00, $80, $C0, $E0, $F0, $F8, $FC, $FE, $FF
FillLo  .byte $00, $01, $03, $07, $0F, $1F, $3F, $7F, $FF

; Tint: A = the colour of band X's thing: its own if its band's second row
; is lit, and if not what it shows in the dark. What pair 10 does in the kernel.
        SUBROUTINE
Tint
        txa
        asl
        tay
        lda bandKind,x
        and #7
        tax
        lda rowCol+1,y
        beq .dark
        lda KindCol,x
        rts
.dark
        lda KindDark,x
        rts

; Reach: A = how many rows a ping reaches: 8, or 4 in the Abyss and Hadal
; zones, and half that with the left difficulty switch at A. Takes X.
        SUBROUTINE
Reach
        lda depthHi
        lsr
        lsr
        lsr
        lsr
        tax
        lda ZoneTab,x
        cmp #3
        lda #8
        bcc .far
        lda #4
.far
        bit SWCHB
        bvc .easy
        lsr
.easy
        rts

; Light: every row's light, into rowCol. The model's light().
;   - once a run is over, grey;
;   - daylight in the Sunlight zone, and below it the dark;
;   - in the Twilight zone the submarine's lamp, on its row and one either side;
;   - a ping: the rows at each distance up to its reach, as its front passes
;     them and for seven steps after, by SonarLum;
;   - a jellyfish, on both rows of its band.
; Each is brighter than the one before it in that list, or as bright, so
; they are stored in that order. Runs before the strip's characters are
; made, so its temporaries can be Text48's bytes.
lZone           = T48Ptr
lRow            = T48Ptr+1      ; the submarine's row
lR              = T48Ptr+2      ; the ping's radius
lReach          = T48Ptr+3
lD              = T48Ptr+4
lUp             = T48Ptr+5      ; the rows at that distance
lDn             = T48Ptr+6
        SUBROUTINE
Light
        lda #COL_OVER
        bit gState
        bmi .fill
        lda depthHi
        lsr
        lsr
        lsr
        lsr
        tax
        lda ZoneTab,x
        sta lZone
        beq .day
        lda #0
        beq .fill
.day
        lda #COL_AMB
.fill
        ldx #ROWS-1
.row
        sta rowCol,x
        dex
        bpl .row
        bit gState
        bpl .lights
        rts                     ; over: grey, and nothing else
.lights
        ldy scroll
        lda SubRowTab,y
        sta lRow
        lda lZone               ; the lamp
        cmp #1
        bne .noLamp
        ldx lRow
        lda #COL_AMB
        sta rowCol-1,x
        sta rowCol,x
        sta rowCol+1,x
.noLamp
        lda ping
        beq .jelly
        sec
        sbc #1
        sta lR
        jsr Reach
        sta lReach
        ldy #0                  ; Y = steps since the front passed. The first lit
        lda lR                  ; distance is the radius, or the reach if the front
        sec                     ; is past it, and then the steps start that far on
        sbc lReach
        bcc .inside
        tay
        lda lReach
        bne .first
.inside
        lda lR
.first
        sta lD
        cpy #8
        bcs .jelly
        lda lRow                ; the rows at that distance, above and below
        sec
        sbc lD
        sta lUp
        lda lRow
        clc
        adc lD
        sta lDn
.step
        ldx lUp
        bmi .noUp               ; off the top
        lda SonarCol,y
        sta rowCol,x
.noUp
        inc lUp
        ldx lDn
        cpx #ROWS
        bcs .noDown             ; off the bottom
        lda SonarCol,y
        sta rowCol,x
.noDown
        dec lDn
        iny
        cpy #8
        beq .jelly
        dec lD
        bpl .step
.jelly
        ldx #BANDS-1
.band
        lda bandKind,x
        and #7
        cmp #JELLY
        bne .notJelly
        txa
        asl
        tay
        lda #COL_FULL
        sta rowCol,y
        sta rowCol+1,y
.notJelly
        dex
        bpl .band
.rts
        rts

SonarCol                        ; the ping's light by steps since its front passed: it
        .byte COL_PING|$E, COL_PING|$C, COL_PING|$A, COL_PING|$8        ; rises at once and
        .byte COL_PING|$6, COL_PING|$6, COL_PING|$4, COL_PING|$4        ; fades slowly, never
                                ; below daylight, so it is stored without a compare
SubRowTab                       ; the submarine's row: (31 + scroll) / 6, scroll 0 to 11
        .byte 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 7
ZoneTab                         ; by thousands of fathoms: Sunlight, Twilight, Midnight
        .byte 0, 1, 2, 2, 3, 4, 4       ; twice, Abyss, Hadal

PackQ                           ; (x + 22) / 15 and its remainder, for x = 0, 16 ... 144
        .byte 1, 2, 3, 4, 5, 6, 7, 8, 10, 11
PackR
        .byte 7, 8, 9, 10, 11, 12, 13, 14, 0, 1

; RowOf: row X's pillar bits and wall width, into rowPil and rowW. Keeps X.
        SUBROUTINE
RowOf
        lda rowByte,x
        and #7
        tay
        lda PillarPF2,y
        sta rowPil
        lda rowByte,x
        lsr
        lsr
        lsr
        sta rowW
        rts

        IFCONST SWEEP
        include "sweep.inc"     ; the kernel test's logic
        ELSE
        include "game.inc"      ; the game's
        ENDIF

        include "pos.inc"

; The title card's figure and relic: the series' figure, as in Downclimb and
; Piton, ten rows with the boots first, and the hatch from the trench floor.
Figure
        .byte %01100110         ; boots
        .byte %00100100         ; legs
        .byte %00100100
        .byte %00011000         ; body
        .byte %00011000
        .byte %00111100         ; shoulders
        .byte %00011000         ; head
        .byte %00100100         ; arms
        .byte %00100100
        .byte %00011000         ; hands
TITLE_HERO      = Figure
TITLE_RELIC     = SHatch        ; and the four blank rows after it
TITLE_RELIC_COL = $0E
TITLE_COUNT     = frameCnt
        include "title.inc"     ; the series' title card

        IFNCONST SWEEP
; Page: the page whose offset in PageData is X, in place of a kernel, or the
; title card when X is 1. Early in line 40 with A = 0, it returns early in
; line 231, as TitleCard does.
; pages.inc says how PageData is laid out. The timer, set here, ends the
; page, so its lines need not be counted. Uses A, X, Y, tmp and Text48's
; bytes: none of them matters to the trench in a frame that shows a page.
PAGE_TIM        = 226           ; 226 * 64 cycles: to about cycle 48 of line 230
QR_QUIET        = 8             ; light lines above and below the code
QR_LIGHT        = $0E
        SUBROUTINE
Page
        cpx #1
        bne .page
        jmp TitleCard
.page
        sta COLUBK              ; black
        ldy #PAGE_TIM
        sty TIM64T
        lda #>Glyphs            ; every glyph is in the one page
        ldy #10
.hi
        sta T48Ptr+1,y
        dey
        dey
        bpl .hi
        ldy PageData,x          ; the top margin
        stx tmp                 ; where it is in PageData: Text48 uses X
        jsr Wait
.next
        ldx tmp
.line
        dex
        lda PageData,x          ; the line's height, or 0 at the end
        beq .done
        sta T48Line
        ldy #10
.glyph
        dex
        lda PageData,x          ; its glyphs, the last first
        sta T48Ptr,y
        dey
        dey
        bpl .glyph
        stx tmp
        lda T48Line
        cmp #9
        bne .code
        sta WSYNC
        bit $80                 ; 3
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  twelve lines, and early in the 13th
        ldy #2
        jsr Wait
        beq .next               ; Wait leaves Z set
.code
        sta WSYNC               ; the code: dark squares on light, light all
        lda #QR_LIGHT           ; across, with light lines above and below
        sta COLUBK
        ldy #QR_QUIET
        jsr Wait
        sta WSYNC
        bit $80                 ; 3
        lda #0                  ; 5
        jsr Text48              ; 11  52 lines, and early in the 53rd
        ldy #QR_QUIET
        jsr Wait
        sty COLUBK              ; Y is 0: black again, in the blanking
        beq .next
.done
        bit TIMINT
        bpl .done
        sta WSYNC
        rts
        PAGEDATA                ; read with X: one page, so no read costs a cycle more
        SAME_PAGE PageData, PageDataEnd-1
        ENDIF
PageCodeEnd

        IFNCONST SWEEP
        ALIGN 256
        GLYPHS                  ; Text48 reads them with (zp),y: one page
        IF Glyphs != $FF00
            ECHO "the glyphs are not at $FF00"
            ERR
        ENDIF
        ENDIF
CodeEnd

; Nothing may read $FFE0 to $FFF9, where bankswitched cartridges keep their
; switches: gate 1. The Makefile stops the build if CodeEnd is past $FFE0.
        IFCONST SWEEP
        ECHO "ROM bytes free:", [$FFE0 - CodeEnd]d, "below $FFE0"
        ELSE
        ECHO "ROM bytes free:", [$FF00 - PageCodeEnd + $FFE0 - CodeEnd]d, "below $FFE0:", [$FF00 - PageCodeEnd]d, "before the glyphs and", [$FFE0 - CodeEnd]d, "after them"
        ENDIF
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
