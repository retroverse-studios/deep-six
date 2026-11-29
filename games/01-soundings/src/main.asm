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
COL_WALL        = $94           ; the walls, lit: M3 makes this the ping's light
COL_OVER        = $04           ; and once a run is over: the colour goes out of them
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
randLo          ds 1            ; rand.inc
randHi          ds 1
scroll          ds 1            ; pairs of band 0 scrolled away, 0 to 11
subX            ds 1            ; the submarine's left edge
oxygen          ds 1            ; 0 to 64
hit             ds 1            ; what the submarine touched last frame: bit 7 a thing, bit 6 the wall
        IFNCONST SWEEP
scrollAcc       ds 1            ; quarters of a pair toward the next
subLo           ds 1            ; the submarine's x, the fraction
vx              ds 1            ; and its speed across, signed, in sixteenths of a pixel a frame
tanks           ds 1            ; spare tanks
depthLo         ds 1            ; fathoms, four BCD digits
depthHi         ds 1
wrecks          ds 1
flags           ds 1            ; bit 7: a mine was touched. Bit 6: band slot 7 is to be made
gState          ds 1            ; PLAY 0, WAIT 1, OVER $80
lockT           ds 1            ; frames until fire can start a run
firePrev        ds 1            ; last frame's fire: $80 held
press           ds 1            ; bit 7: fire was pressed this frame
        ENDIF
rowByte         ds ROWS         ; wall width << 3 | pillar code
bandX           ds BANDS        ; the band's thing: its left edge,
bandKind        ds BANDS        ; its kind in bits 0 to 2; bit 7 an eel going left
ClearEnd
bandPos         ds BANDS        ; and its place packed for the kernel: fine shift, count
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

        ALIGN 256
        include "text48.inc"    ; Text48's loops and the font
        include "font.inc"

        ALIGN 256
        include "kernel2.inc"   ; the way in, the oxygen gauge, line 219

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

ShapeTop                        ; by kind: the low byte of the picture's address, plus 8
        .byte <(SNone+8), <(SMine+8), <(SEel+8), <(SVent+8)
        .byte <(SJelly+8), <(SWreck+8), <(SNone+8), <(SNone+8)
KindCol
        .byte $00, $36, $C8, $0E, $5A, $28, $00, $00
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
        jsr Start

; Each frame: vertical blank makes the picture of the state overscan left,
; and overscan's logic makes the next state.
MainLoop
        FRAME_START
        jsr KernelSetup         ; the bands' places, the top row, the players, the gauge
        jsr Strip               ; the strip's six characters
        jsr T48Prep
        VBLANK_END              ; line 40, A = 0
        jmp BandKernel          ; lines 40 to 231
KernelDone
        OVERSCAN_START          ; line 232
        jsr Logic
        OVERSCAN_END
        jmp MainLoop

; ---------------------------------------------------------------------
; KernelSetup: in vertical blank. What kernel.inc expects on entry.
        SUBROUTINE
KernelSetup
        ldx #BANDS-1            ; each band's place, packed for the reposition pair
.pack
        lda bandX,x
        jsr Pack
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
        lda #COL_WALL
        IFNCONST SWEEP
        bit gState
        bpl .lit
        lda #COL_OVER           ; the run is over
.lit
        ENDIF
        sta pfCol

        lda bandKind            ; band 0's thing: its colour and its picture. Pair 3
        and #7                  ; of band 0 would have been pair 81 + scroll
        tax
        lda KindCol,x
        sta COLUP1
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

; Pack: A = x, 16 to 151 -> A = the place packed: fine shift << 4 | count.
; The reposition pair strobes RESP1 at cycle 16 + 5 * count, which puts a
; player at x = 15 * count - 15, and HMOVE then moves it left by the fine
; shift, -7 to 7. So count = (x + 22) / 15 and the shift is 7 less the
; remainder. Keeps X.
        SUBROUTINE
Pack
        clc
        adc #22
        ldy #$FF
        sec
.div
        iny
        sbc #15
        bcs .div                ; A = remainder - 15, Y = count
        eor #$FF
        sec
        sbc #7                  ; 7 - remainder
        asl
        asl
        asl
        asl
        sty tmp
        ora tmp
        rts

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
        include "switches.inc"
        include "rand.inc"

CodeEnd

; Nothing may read $FFE0 to $FFF9, where bankswitched cartridges keep their
; switches: gate 1. The Makefile stops the build if CodeEnd is past $FFE0.
        ECHO "ROM bytes free:", [$FFE0 - CodeEnd]d, "below $FFE0"
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
